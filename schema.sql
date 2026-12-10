PRAGMA foreign_keys = ON;
PRAGMA user_version = 1;

CREATE TABLE cases (
    ref TEXT PRIMARY KEY,
    id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version > 0),
    title TEXT NOT NULL,
    kind TEXT NOT NULL,
    tags TEXT NOT NULL,
    summary TEXT NOT NULL,
    deliverable TEXT NOT NULL,
    folder TEXT NOT NULL UNIQUE,
    digest TEXT NOT NULL,
    UNIQUE (id, version)
);

CREATE TABLE elements (
    ref TEXT PRIMARY KEY,
    id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version > 0),
    title TEXT NOT NULL,
    kind TEXT NOT NULL,
    tags TEXT NOT NULL,
    summary TEXT NOT NULL,
    reuse TEXT NOT NULL,
    stack TEXT NOT NULL,
    folder TEXT NOT NULL UNIQUE,
    digest TEXT NOT NULL,
    UNIQUE (id, version)
);

CREATE TABLE sources (
    case_ref TEXT REFERENCES cases(ref),
    element_ref TEXT REFERENCES elements(ref),
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    checked_on TEXT NOT NULL,
    note TEXT NOT NULL,
    CHECK ((case_ref IS NULL) <> (element_ref IS NULL))
);

CREATE TABLE case_elements (
    case_ref TEXT NOT NULL REFERENCES cases(ref),
    element_ref TEXT NOT NULL REFERENCES elements(ref),
    position INTEGER NOT NULL CHECK (position > 0),
    required INTEGER NOT NULL CHECK (required IN (0, 1)),
    PRIMARY KEY (case_ref, position),
    UNIQUE (case_ref, element_ref)
);

CREATE TABLE test_cases (
    case_ref TEXT REFERENCES cases(ref),
    element_ref TEXT REFERENCES elements(ref),
    position INTEGER NOT NULL CHECK (position > 0),
    scenario TEXT NOT NULL,
    expected TEXT NOT NULL,
    CHECK ((case_ref IS NULL) <> (element_ref IS NULL))
);

CREATE INDEX by_element ON case_elements(element_ref);
CREATE INDEX sources_by_case ON sources(case_ref);
CREATE INDEX sources_by_element ON sources(element_ref);
CREATE INDEX tests_by_case ON test_cases(case_ref);
CREATE INDEX tests_by_element ON test_cases(element_ref);
