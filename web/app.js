import {start,plan,generate} from "./bridge.js";
import {pickLanguage,STRINGS} from "./i18n.js";

const $ = id => document.getElementById(id);
const val = id => $(id).value;
const number = id => $(id).valueAsNumber;
const checked = id => $(id).checked;
const selection = id => [...$(id).querySelectorAll("input:checked")].map(el=>el.value);
const phrase = () => val("mode") === "phrase";
const adaptive = () => val("method") === "target";
const unit = () => phrase() ? "words" : "chars";
let ready = false, revision = 0, failed = false;
$("lang").value = pickLanguage(navigator.language);
const t = key => STRINGS[val("lang")][key];

function options() {
  const opt = {mode:val("mode"),strict:checked("strict")};
  const key = phrase() ? "words" : "length";
  opt[adaptive() ? "target_bits" : key] = number("amount");
  opt["min_"+key] = number("min");
  opt["max_"+key] = number("max");
  if (phrase()) {
    opt.wordlist_id = val("list");
    opt.separator = val("separator");
    opt.capitalization = val("cap");
    if (val("limit") || $("limit").validity.badInput) opt.output_max_chars = number("limit");
  } else {
    if (val("alphabet")) opt.alphabet = val("alphabet");
    else opt.enabled_classes = selection("classes");
    if (val("require") !== "default") opt.required_classes = selection("required").filter(()=>val("require")==="subset");
    opt.exclude_ambiguous = checked("ambiguous");
    opt.forbidden_characters = val("forbid");
  }
  return opt;
}

function clear() {
  revision++;
  $("secret").hidden = true;
  $("secret").textContent = "";
  $("copy").disabled = true;
}

function preview(event) {
  clear();
  const changed = event?.target.id;
  if (changed === "mode") {
    $("method").value = phrase() ? "target" : "fixed";
    $("min").value = 1;
    $("max").value = phrase() ? 32 : 256;
  }
  if (changed === "mode" || changed === "method")
    $("amount").value = adaptive() ? (phrase()?80:128) : (phrase()?7:20);
  $("amount").step = adaptive() ? "any" : "1";
  $("amountLabel").textContent = t(adaptive()?"target":unit());
  $("phrase").hidden = !phrase();
  $("random").hidden = phrase();
  $("required").hidden = val("require") !== "subset";
  $("classes").disabled = Boolean(val("alphabet"));
  $("generate").disabled = true;
  $("report").replaceChildren();
  $("bits").textContent = "—";
  if (!ready) {
    $("status").textContent = t(failed?"ResourceError":"loading");
    return;
  }
  const r = plan(options());
  $("status").textContent = t(r.kind);
  $("generate").disabled = !r.ok;
  const add = (key,value) => {
    const term = document.createElement("dt"), detail = document.createElement("dd");
    term.textContent = t(key);
    detail.textContent = value;
    $("report").append(term,detail);
  };
  if (r.maximum != null) add("maximum",r.maximum.toFixed(2));
  if (r.entropyBits == null) return;
  $("bits").textContent = r.entropyBits.toFixed(2)+" bit · "+t(r.strength);
  add(unit(),r.length);
  add("size",r.size);
  if (r.target != null) add("target",r.target);
  for (const key of ["minimum","baseline","penalty","extra"]) add(key,r[key].toFixed(2));
}

function translate() {
  document.documentElement.lang = val("lang");
  for (const el of document.querySelectorAll("[data-t]")) el.textContent = t(el.dataset.t);
  preview();
}
$("lang").addEventListener("change",translate);
$("settings").addEventListener("input",preview);
$("generate").addEventListener("click",()=>{
  clear();
  const result = generate(options());
  $("status").textContent = t(result.kind);
  if (!result.ok) return;
  $("secret").textContent = result.value;
  $("secret").hidden = false;
  $("copy").disabled = false;
});
$("copy").addEventListener("click",async ()=>{
  if ($("copy").disabled) return;
  const pending = revision;
  try {
    await navigator.clipboard.writeText($("secret").textContent);
    if (revision===pending) $("status").textContent=t("copied");
  } catch {
    if (revision===pending) $("status").textContent=t("failed");
  }
});
window.addEventListener("pagehide",clear);
translate();
try { await start(); ready=true; } catch { failed=true; }
preview();
