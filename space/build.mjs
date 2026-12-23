// Build a self-contained static Space. No remote scripts at runtime.
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const out="dist";
mkdirSync(join(out,"runtime"), {recursive:true});
for (const name of ["pyodide.mjs","pyodide.asm.mjs","pyodide.asm.wasm","python_stdlib.zip","pyodide-lock.json"]) {
  copyFileSync(join("node_modules","pyodide",name),join(out,"runtime",name));
}
for (const f of ["index.html","style.css","app.js","icon.svg","model.md"])
  copyFileSync(join("web",f),join(out,f));
for (const f of ["transport.js","worker.mjs","engine.mjs","README.md","THIRD_PARTY.md"])
  copyFileSync(f,join(out,f));
mkdirSync(join(out,"notices"),{recursive:true});
for (const component of ["python","pyodide","emscripten"])
  copyFileSync("notices/"+component+".txt",join(out,"notices",component+".txt"));
const files = ["app.py", ...["__init__","solver","calendar","model"].map(n=>"src/recursive_ai/"+n+".py")];
const sources = Object.fromEntries(files.map(f=>[f,readFileSync(f,"utf8")]));
writeFileSync(join(out,"sources.json"), JSON.stringify(sources));
const html=readFileSync(join(out,"index.html"),"utf8")
  .replace("Solving…","Loading Python…")
  .replace("</footer>",'<a href="THIRD_PARTY.md" target="_blank" rel="noopener">Runtime licenses ↗</a></footer>');
writeFileSync(join(out,"index.html"),html);
