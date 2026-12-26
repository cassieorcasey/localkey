import {test} from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {verify} from "../bridge.js";
const get = path => readFile(new URL("../"+path,import.meta.url));
const manifest = JSON.parse(await get("py/manifest.json"));
test("verify core, wordlist and license", async()=>{
  const files=await verify(manifest,get,false);
  assert.equal(files.has("py/localkey/cli.py"),false);
  assert.equal(files.has("py/localkey/generators.py"),true);
  assert.equal(files.has("py/localkey/constraints.py"),true);
  await assert.rejects(verify({...manifest,files:manifest.files.filter(f=>!f.path.endsWith('/constraints.py'))},get,false),/missing/);
});
test("reject path traversal, duplicates, version mismatch and drift",async()=>{
  const first=manifest.files[0];
  for (const bad of [{version:"0.1.0"},{files:[]},{files:[first,first]},
    {files:[{...first,path:"py/localkey/../x.py"}]},{files:[{...first,size:0}]}])
    await assert.rejects(verify({...manifest,...bad},get,false));
  await assert.rejects(verify(manifest,async()=>new Uint8Array(1),false),/digest/);
});
