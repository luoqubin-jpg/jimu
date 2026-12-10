from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import zipfile


SCRIPT = Path(__file__).resolve().parents[1] / 'catalog.py'


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / '中文案例库'
        self.root.mkdir()
        self.script = SCRIPT
        self.body = self.root / '素材.md'
        self.body.write_text('先给结论，再附出处。第一版。', encoding='utf-8')

    def command(self, *args, code=0, input_text=None):
        result = subprocess.run(
            [sys.executable, str(self.script), '--root', str(self.root), *map(str, args)],
            capture_output=True, encoding='utf-8', input=input_text,
            env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}, check=False,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def add_example(self):
        self.command('new-element', 'citation', '回答附出处', '--kind', '问答规则', '--tags', '导览', '客服', '--from', self.body)
        self.command('new-case', 'tour', '展厅问答', '--kind', '问答导览', '--use', 'citation')

    def test_keeps_case_snapshot_after_element_revision(self):
        self.add_example()
        self.body.write_text('新版本。', encoding='utf-8')
        self.command('revise', 'citation', '--from', self.body)
        self.assertIn('citation@2', self.command('search', '导览'))
        self.assertNotIn('citation@1', self.command('search', '导览'))
        self.assertIn('citation@1', self.command('search', '导览', '--all'))
        old = self.root / 'old.txt'
        self.command('export', 'tour', '--out', old)
        self.assertIn('第一版', old.read_text(encoding='utf-8'))
        self.assertNotIn('新版本', old.read_text(encoding='utf-8'))
        self.command('revise', 'tour', '--use', 'citation@2')
        new = self.root / 'new.txt'
        self.command('export', 'tour', '--out', new)
        self.assertIn('新版本', new.read_text(encoding='utf-8'))
        historic = self.root / 'historic.txt'
        self.command('export', 'tour@1', '--out', historic)
        self.assertEqual(old.read_text(encoding='utf-8'), historic.read_text(encoding='utf-8'))

    def test_invalid_reference_preserves_index_and_exports_do_not_overwrite(self):
        self.add_example()
        before = (self.root / 'catalog.sqlite').read_bytes()
        manifest = self.root / 'cases' / 'tour' / 'v1' / 'case.json'
        data = json.loads(manifest.read_text(encoding='utf-8'))
        data['use'][0]['ref'] = 'missing@1'
        manifest.write_text(json.dumps(data), encoding='utf-8')
        self.assertIn('missing@1', self.command('rebuild', code=1))
        self.assertEqual(before, (self.root / 'catalog.sqlite').read_bytes())
        self.assertIn('tour@1', self.command('search', '展厅'))
        out = self.root / 'already.txt'
        out.write_text('must survive', encoding='utf-8')
        self.command('export', 'citation', '--out', out, code=1)
        self.assertEqual('must survive', out.read_text(encoding='utf-8'))

    def test_failed_mutation_can_be_retried_after_unrelated_manifest_is_fixed(self):
        self.add_example()
        manifest = self.root / 'cases' / 'tour' / 'v1' / 'case.json'
        original = manifest.read_bytes()
        manifest.write_text('{', encoding='utf-8')
        self.command('new-element', 'another', '新增元素', '--kind', '其他', code=1)
        self.command('revise', 'citation', code=1)
        self.assertFalse((self.root / 'elements' / 'another').exists())
        self.assertFalse((self.root / 'elements' / 'citation' / 'v2').exists())
        manifest.write_bytes(original)
        self.command('new-element', 'another', '新增元素', '--kind', '其他')
        self.command('revise', 'citation')
        self.assertIn('citation@2', self.command('search', '导览'))

    def test_rebuild_rejects_changes_to_pinned_version(self):
        self.add_example()
        file = self.root / 'elements' / 'citation' / 'v1' / 'LOAD.md'
        original = file.read_bytes()
        file.write_text('历史内容意外改写。', encoding='utf-8')
        self.assertIn('citation@1', self.command('rebuild', code=1))
        file.write_bytes(original)
        self.command('check')

    def test_check_and_export_reject_altered_index_composition(self):
        self.add_example()
        self.command('new-element', 'other', '其它元素', '--kind', '其他')
        with closing(sqlite3.connect(self.root / 'catalog.sqlite')) as db, db:
            db.execute("UPDATE case_elements SET element_ref = 'other@1' WHERE case_ref = 'tour@1'")
        self.command('check', code=1)
        self.command('export', 'tour', '--out', self.root / 'unsafe.txt', code=1)
        self.assertFalse((self.root / 'unsafe.txt').exists())
        self.command('rebuild')
        self.command('check')

    def test_backup_rebuilds_in_a_different_directory(self):
        self.add_example()
        archive = self.root / 'backup.zip'
        self.command('backup', '--out', archive)
        restored = self.root / '还原'
        with zipfile.ZipFile(archive) as file:
            self.assertIsNone(file.testzip())
            file.extractall(restored)
        self.assertTrue((restored / 'catalog.sqlite').is_file())
        self.assertTrue((restored / 'tests' / 'test_catalog.py').is_file())
        with closing(sqlite3.connect(restored / 'catalog.sqlite')) as db:
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone(), ('ok',))
        self.root = restored
        self.script = restored / 'catalog.py'
        self.command('rebuild')
        self.assertIn('tour@1', self.command('search', '展厅'))
        self.command('check')

    def test_explicit_combination_preserves_order_and_keeps_checks_separate(self):
        self.add_example()
        self.body.write_text('场次选择。第二积木。', encoding='utf-8')
        self.command('new-element', 'slot', '场次选择', '--kind', '组件交互', '--from', self.body)
        out = self.root / 'bundle.txt'
        checks = self.root / 'checks.md'
        self.command('export', 'slot', 'citation', '--out', out, '--checks-out', checks)
        text = out.read_text(encoding='utf-8')
        self.assertLess(text.index('第二积木'), text.index('第一版'))
        self.assertNotIn('## 验收', text)
        self.assertIn('slot@1', checks.read_text(encoding='utf-8'))

    def test_check_detects_stale_files_and_menu_reads_real_index(self):
        self.add_example()
        self.command('new-element', 'draft', '待完善元素', '--kind', '其他')
        location = self.root / 'elements' / 'draft' / 'v1' / 'LOAD.md'
        location.write_text('changed', encoding='utf-8')
        self.command('check', code=1)
        self.command('rebuild')
        self.command('check')
        menu = self.command('menu', input_text='1\n导览\n0\n')
        self.assertIn('citation@1', menu)


if __name__ == '__main__':
    unittest.main()
