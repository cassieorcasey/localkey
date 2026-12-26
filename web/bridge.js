// Resolve paths against the module, including under the Pages /localkey/ prefix.
const base = new URL("./", import.meta.url);
const runtime = "314.0.8";
let dispatch;

async function read(path) {
  const response = await fetch(new URL(path, base), {mode:"same-origin", redirect:"error"});
  if (!response.ok) throw Error("asset");
  return new Uint8Array(await response.arrayBuffer());
}

export async function verify(manifest, get = read, production = true) {
  if (manifest.version !== "1.1.0" || manifest.runtime !== runtime) throw Error("version");
  const files = new Map();
  for (const {path, size, sha256} of manifest.files) {
    if (typeof path !== "string" ||
        !/^(py\/localkey\/(data\/wordlists\/(LICENSES\/)?)?|runtime\/)[\w-]+(\.[\w-]+)+$/.test(path)
        || files.has(path)) throw Error("path");
    const bytes = await get(path);
    const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
    const hex = Array.from(hash, b => b.toString(16).padStart(2,"0")).join("");
    if (bytes.length !== size || hex !== sha256) throw Error("digest");
    files.set(path, bytes);
  }
  for (const path of ["py/localkey/chipper_init.py","py/localkey/constraints.py","py/localkey/data/wordlists/eff.txt",
    "py/localkey/data/wordlists/metadata.json","py/localkey/data/wordlists/LICENSES/EFF.txt",
    ...(production ? ["runtime/pyodide.mjs","runtime/pyodide.asm.mjs","runtime/pyodide.asm.wasm",
      "runtime/pyodide-lock.json","runtime/python_stdlib.zip","runtime/LICENSE.txt"] : [])]) {
    if (!files.has(path)) throw Error("missing");
  }
  return files;
}

export function install(py, files) {
  for (const [path,data] of files) {
    if (!path.startsWith("py/") || path === "py/localkey/__init__.py") continue;
    const name = "/" + path.replace("/chipper_init.py","/__init__.py");
    py.FS.mkdirTree(name.slice(0,name.lastIndexOf("/")));
    py.FS.writeFile(name,data);
  }
  py.runPython(`import sys
sys.path.insert(0, "/py")
import localkey
from localkey.browser import dispatch
from localkey.wordlists import load_words
if localkey.__version__ != "1.1.0" or len(load_words()) != 7776:
    raise ImportError()`);
  dispatch?.destroy();
  dispatch = py.globals.get("dispatch");
}

export async function start() {
  if (!globalThis.isSecureContext || !globalThis.crypto?.getRandomValues) throw Error("crypto");
  const manifest = JSON.parse(new TextDecoder().decode(await read("py/manifest.json")));
  const files = await verify(manifest);
  const {loadPyodide} = await import("./runtime/pyodide.mjs");
  const py = await loadPyodide({indexURL:new URL("runtime/",base).href,
    stdout:()=>{},stderr:()=>{}});
  if (py.version !== runtime) throw Error("version");
  install(py, files);
  py.runPython("import secrets\n_ = secrets.SystemRandom().getrandbits(32)\ndel _");
}

function call(options,issue) {
  let result;
  try {
    result = dispatch(JSON.stringify(options),issue);
    return result.toJs({dict_converter:Object.fromEntries,create_pyproxies:false});
  } catch {
    return {ok:false,kind:"ResourceError"};
  } finally {
    result?.destroy();
  }
}
export const plan = options => call(options,false);
export const generate = options => call(options,true);
