import {loadPyodide} from "./runtime/pyodide.mjs";
import {mount} from "./engine.mjs";

const init=Promise.all([loadPyodide({indexURL:new URL("./runtime/",import.meta.url).href}),
  fetch("./sources.json").then(r=>r.json())]).then(([py,source])=>mount(py,source));

self.onmessage=async ({data:{id,project}})=>{
  try{
    const run=await init;
    self.postMessage({id,result:JSON.parse(run(JSON.stringify(project)))});
  }catch(error){
    self.postMessage({id,result:{error:"Cannot calculate. Check the inputs and reload if the Python runtime failed to load."}});
  }
};
