import {test,before} from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {loadPyodide} from "pyodide";
import {install,verify,generate,plan} from "../bridge.js";
before(async()=>{
  const get=path=>readFile(new URL("../"+path,import.meta.url));
  const files=await verify(JSON.parse(await get("py/manifest.json")),get);
  install(await loadPyodide(),files);
});
test("CPython parity and preview",()=>{
  for (const [options,bits] of [[{length:16},104.5925141352476],[{exclude_ambiguous:true},128.62721670282772]]) {
    const p=plan({mode:"random",...options});
    assert.ok(Math.abs(p.entropyBits-bits)<1e-10);
    assert.ok(!("value" in p));
  }
  const r=generate({mode:"random",target_bits:128,exclude_ambiguous:true});
  assert.ok(r.ok && r.entropyBits>=128 && !/[0Oo1lI|]/.test(r.value));
  const f=generate({mode:"phrase",target_bits:100});
  assert.ok(f.ok && f.value.split("-").length===8 && Math.abs(f.entropyBits-103.39850002884624)<1e-10);
});
test("refuse weak and invalid requests",()=>{
  for (const [length,kind] of [[8,"BelowMinimumEntropy"],[257,"InvalidPolicy"],[NaN,"InvalidPolicy"],[2,"UnsatisfiablePolicy"]]){
    const r=generate({mode:"random",length});
    assert.equal(r.kind,kind);
    assert.ok(!("value" in r));
  }
});
