// The worker and the command-line WASM test mount exactly the same Python files.
export function mount(py, sources){
  const root="/home/pyodide/project";
  py.FS.mkdirTree(root+"/src/recursive_ai");
  for(const [name,source] of Object.entries(sources))
    py.FS.writeFile(root+"/"+name,source);
  py.runPython("import sys, json\nsys.path.insert(0, '/home/pyodide/project')\nfrom app import present");
  return py.runPython("lambda raw: json.dumps(present(json.loads(raw)))");
}
