"use strict";
const pl=browser.i18n.getUILanguage().startsWith("pl");
document.documentElement.lang=pl?"pl":"en";
const $=id=>document.getElementById(id);
const tr=(en,polish)=>pl?polish:en;
const labels={
  title:["Text and documents","Tekst i dokumenty"],
  cloudNote:["Paid cloud API. This button sends the displayed text, task and reply language to OpenAI. Remove confidential data first.",
    "Płatne API w chmurze. Poniższy przycisk wyśle do OpenAI tekst z podglądu, zadanie i język odpowiedzi. Najpierw usuń poufne dane."],
  luna:["Send to OpenAI · GPT-6 Luna","Wyślij do OpenAI · GPT-6 Luna"],
  privacy:["Review and remove secrets. The local Linux helper receives the selected PDF. Run locally uses Ollama on this device. Check the answer against the original.",
    "Sprawdź tekst i usuń sekrety. Wybrany PDF otrzyma lokalny program w Linuksie. Przycisk „Uruchom lokalnie” korzysta z Ollamy na tym komputerze. Porównaj odpowiedź z oryginałem."],
  pdf:["Open PDF · 8 MiB","Otwórz PDF · 8 MiB"],clear:["Clear","Wyczyść"],
  inputLabel:["Preview · up to 8,000 characters","Podgląd · do 8000 znaków"],answer:["Model answer","Odpowiedź modelu"],
  mode:["Task","Zadanie"],language:["Reply language","Język odpowiedzi"],run:["Run locally","Uruchom lokalnie"]
};
for (const [id,label] of Object.entries(labels)) $(id).textContent=tr(...label);
for (const [key,label] of Object.entries(Drafts.modes)) $("task").add(new Option(tr(...label),key));
for (const code of Drafts.languages) $("lang").add(new Option(Drafts.language(code,pl),code));
$("lang").value=pl?"pl":"en";
$("task").value="summary";
const notice=msg=>{$("notice").textContent=msg;};
const status=msg=>{$("status").textContent=msg;};
const unavailable=tr("Check the installed Linux helper and dependencies.","Sprawdź instalację programu pomocniczego i zależności w Linuksie.");
const cutNote=tr("Only the beginning is shown. Analysis covers the preview only.","Widać tylko początek. Analiza obejmie wyłącznie tekst z podglądu.");
let revision=0;
function reset(){
  revision++;
  $("out").value="";
  status("");
}
function populate(text,cut){
  reset();
  $("source").value=text;
  notice(cut?cutNote:"");
}
$("source").oninput=$("task").onchange=$("lang").onchange=reset;
$("clear").onclick=()=>populate("",false);
window.addEventListener("pagehide",()=>populate("",false));
async function start(){
  const key=location.hash.slice(1);
  history.replaceState(null,"",location.pathname);
  const bg=await browser.runtime.getBackgroundPage();
  const draft=bg.cloverDrafts.get(key);
  bg.cloverDrafts.delete(key);
  if (!draft || revision) return;
  $("lang").value=draft.lang;
  $("task").value=draft.task;
  populate(draft.text,draft.cut);
}
start();
const native=msg=>browser.runtime.sendNativeMessage("pl.clover.portals_local",msg);
$("pdf").onclick=()=> $("file").click();
$("file").onchange=async()=>{
  const file=$("file").files[0];
  $("file").value="";
  if (!file) return;
  if (file.size>8*1024*1024) return notice(tr("PDF exceeds 8 MiB.","PDF przekracza 8 MiB."));
  if ($("source").value && !confirm(tr("Replace the preview?","Zastąpić bieżący podgląd?"))) return;
  const stamp=++revision;
  notice(tr("Reading PDF…","Odczytuję PDF…"));
  try {
    const reader=new FileReader();
    const data=await new Promise((resolve,reject)=>{
      reader.onload=()=>resolve(reader.result.split(",")[1]);
      reader.onerror=reject;
      reader.readAsDataURL(file);
    });
    if (stamp!==revision) return;
    const r=await native({op:"pdf",data});
    if (stamp!==revision) return;
    if (r.error==="empty") return notice(tr("No text. Scans require OCR.","Brak tekstu. Skany wymagają OCR."));
    if (!r.text) throw new Error();
    populate(r.text,r.cut);
    $("task").value="summary";
  } catch {if (stamp===revision) notice(tr("Cannot read PDF. ","Nie można odczytać PDF. ")+unavailable);}
};
$("voice").onclick=async()=>{
  $("source").focus();
  try {
    const result=await native({op:"voice"});
    if (!result.ready) throw new Error();
    notice(result.idle?tr("Keep the cursor in the preview. Press Ctrl+Alt+D to start and again to finish. Esc cancels.",
      "Zostaw kursor w podglądzie. Ctrl+Alt+D zaczyna i kończy dyktowanie. Esc anuluje."):
      tr("Clover Voice is busy.","Clover Voice jest zajęty."));
  } catch {notice(tr("Launch Clover Voice and check the desktop helper.","Uruchom Clover Voice i sprawdź program pomocniczy."));}
};
$("run").onclick=()=>analyze(false);
$("luna").onclick=e=>e.isTrusted && analyze(true);
async function analyze(cloud){
  const text=$("source").value.trim();
  if (!text || Drafts.sensitive(text)) return status(tr("Enter text without secrets.","Wpisz tekst bez danych poufnych."));
  const stamp=++revision;
  $("out").value="";
  $("luna").disabled=$("run").disabled=true;
  status(cloud?tr("Waiting for OpenAI…","Czekam na OpenAI…"):tr("Working locally…","Pracuję lokalnie…"));
  try {
    const r=await native({op:cloud?"luna":"ai",text,task:$("task").value,lang:$("lang").value});
    if (stamp!==revision) return;
    if (cloud && r.error==="quota") return status(tr("OpenAI limit. Check billing or try later.","Limit OpenAI. Sprawdź rozliczenia lub spróbuj później."));
    if (cloud && r.error==="sensitive") return status(tr("Remove sensitive text first.","Najpierw usuń dane poufne."));
    if (!r.text) throw new Error();
    $("out").value=r.text;
    status((cloud?"OpenAI · GPT-6 Luna · ":"Ollama · ")+(r.cut?tr("Partial answer.","Odpowiedź skrócona."):tr("Verify facts and numbers.","Sprawdź fakty i liczby.")));
  } catch {if (stamp===revision) status(cloud?tr("Check the OpenAI helper, access key and connection.","Sprawdź pomocnika OpenAI, klucz i połączenie."):unavailable+" Ollama · qwen2.5:7b-instruct");}
  finally {$("luna").disabled=$("run").disabled=false;}
};
