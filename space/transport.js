// The UI debounces edits. Discard old replies while Python starts or solves.
const worker=new Worker("worker.mjs",{type:"module"});
let current, serial=0, failed=false;
worker.onmessage=({data})=>{if(current && current.id===data.id)current.resolve(data.result)};
worker.onerror=()=>{failed=true;current?.reject(new Error("Worker unavailable"))};
function calculate(data,signal){
  if(failed)return Promise.reject(new Error("Worker unavailable"));
  return new Promise((resolve,reject)=>{
    current={id:++serial,resolve,reject};
    signal.addEventListener("abort",()=>reject(new DOMException("Aborted","AbortError")),{once:true});
    worker.postMessage({id:serial,project:data});
  });
}
