export function writeOnce(render) {
  let pending=false;
  return async function run(task) {
    if(pending) return {phase:"busy"};
    pending=true;
    try {
      render({phase:"busy"});
      let state;
      try { state={phase:"done",value:await task()}; }
      catch(error) { state={phase:"error",error}; }
      render(state);
      return state;
    } finally { pending=false; }
  };
}
export function latestRead(render) {
  let revision=0;
  return async function read(task) {
    const id=++revision;
    render({phase:"busy"});
    let state;
    try { state={phase:"done",value:await task()}; }
    catch(error) { state={phase:"error",error}; }
    if(id!==revision) return {phase:"stale"};
    render(state);
    return state;
  };
}
