import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {loadPyodide} from "pyodide";
import {mount} from "./dist/engine.mjs";

const py=await loadPyodide();
const run=mount(py,JSON.parse(readFileSync("dist/sources.json","utf8")));
const example=JSON.parse(run('{"plan":1}'));
assert.deepEqual(example.values,{A:"192",B:"792",One:"1056",R:"1107"});
assert.deepEqual(example.cuts,[2,4,6]);
assert.equal(example.premium,"315");
assert.deepEqual(example.plans.map(x=>[x.n,x.J,x.D]),[[8,2,55],[8,3,53]]);
assert.equal(JSON.parse(run('{"project":{"C":48,"T":48,"f":0,"locked":true}}')).premium,"0");
console.log("PASS · Python in WebAssembly | sections 7.1 and 7.2");
if(process.argv[2]){
  for(const f of ["settings.csv","patterns.csv"]){
    py.FS.writeFile("/tmp/"+f,readFileSync(join(process.argv[2],f)));
  }
  py.runPython(`
import csv
from collections import defaultdict
from fractions import Fraction
from recursive_ai import Project, solve, schedule
def read(name):
    with open("/tmp/"+name+".csv") as stream:
        for row in list(csv.reader(stream))[1:]:
            yield tuple(map(int,row))
patterns=defaultdict(list)
for pid,*rest in read("patterns"):
    patterns[pid].append(tuple(rest))
totals=[0,0,0]
for pid,C,H,q,f,d,locked,e,a,b,*values in read("settings"):
    p=Project(C,C+H,Fraction(a,b),Fraction(e,2),q,f,d,bool(locked))
    r=solve(p)
    assert [b*x.value for x in (r.A,r.B,r.One,r.R)]==values, pid
    found=[]
    for t in r.R.plans:
        for i,cuts in enumerate(t.patterns()):
            schedule(p,t,i)
            found.append((t.n,t.J,t.D,t.S,t.Z,sum(1<<m for m in cuts)))
    assert sorted(found)==patterns.pop(pid), pid
    totals[0]+=1
    totals[1]+=len(found)
    totals[2]+=len(r.R.plans)
assert totals==[7290,9028,7849] and not patterns
print("PASS · WASM full reference comparison", totals)
`);
}
run.destroy();
