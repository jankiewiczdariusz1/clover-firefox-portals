"use strict";
Object.assign(copy,{
  sites:["Portals","Portale"], language:["Language & AI","Język i AI"], options:["Options","Opcje"],
  detect:["Detect page language","Rozpoznaj język strony"],
  detected:["On demand, on ordinary HTTPS pages.","Na żądanie, na zwykłych stronach HTTPS."],
  unknown:["Unable to identify a language.","Nie udało się ustalić języka."],
  native:["Translate a page in Firefox","Tłumaczenie strony w Firefoksie"],
  pageHelp:["Open the translation icon in the address bar or the Firefox menu → Translate page. Choose the languages, then Translate. Use Show original to return.",
    "Kliknij ikonę tłumaczenia na pasku adresu lub wybierz menu Firefoksa → Tłumacz stronę. Ustaw języki i kliknij Tłumacz. Aby wrócić, wybierz Pokaż oryginał."],
  selectionHelp:["For a passage, select it and right-click → Translate selection. Firefox manages available languages and language packs.",
    "Dla fragmentu użyj prawego przycisku myszy → Przetłumacz zaznaczenie. Dostępne języki i pakiety zależą od Firefoksa."],
  assistant:["Draft a prompt for AI","Przygotuj polecenie dla AI"],
  intent:["Task","Zadanie"], target:["Reply language","Język odpowiedzi"],
  source:["Text · up to 3,000 characters","Tekst · do 3000 znaków"],
  pick:["Use selection","Wczytaj zaznaczenie"], make:["Preview","Podgląd"],
  draft:["Review before copying","Sprawdź przed skopiowaniem"], copy:["Copy prompt","Kopiuj polecenie"],
  clear:["Clear","Wyczyść"], privacy:["Local draft. Remove private data. Nothing is sent to AI.","Lokalny szkic. Usuń dane prywatne. Nic nie jest wysyłane do AI."],
  blocked:["Remove sensitive information and enter a short passage.","Usuń poufne dane i podaj krótki fragment tekstu."],
  noText:["Select up to 3,000 characters outside forms on a saved portal or paste text here.",
    "Zaznacz do 3000 znaków poza formularzem na zapisanym portalu lub wklej tekst ręcznie."],
  copied:["Copied. Paste only into a service you trust.","Skopiowano. Wklej tylko w zaufanej usłudze."],
  manual:["Copy the selected draft manually.","Skopiuj zaznaczone polecenie ręcznie."]
});
for (const node of document.querySelectorAll("[data-i]")) node.textContent=t(node.dataset.i);
for (const button of document.querySelectorAll("[data-view]")) {
  button.onclick = () => {
    for (const item of document.querySelectorAll("[data-view]")) {
      const current = item === button;
      item.setAttribute("aria-pressed", String(current));
      el(item.dataset.view).hidden = !current;
    }
    window.scrollTo(0,0);
  };
}
for (const [mode,labels] of Object.entries(Drafts.modes))
  el("intent").add(new Option(labels[pl ? 1 : 0],mode));
for (const code of Drafts.languages)
  el("target").add(new Option(Drafts.language(code,pl),code));
el("target").value=pl?"pl":"en";
browser.storage.local.get("target").then(({target})=>{
  if (Drafts.languages.includes(target)) el("target").value=target;
});
function resetDraft() {
  el("review").hidden=true;
  el("draft").value="";
  el("feedback").textContent=t("privacy");
}
for (const id of ["source","target","intent"]) el(id).oninput=resetDraft;
el("target").onchange=()=>browser.storage.local.set({target:el("target").value});
async function active(){
  const [tab]=await browser.tabs.query({currentWindow:true,active:true});
  if (!tab || tab.incognito || !tab.url?.startsWith("https://")) throw new Error();
  return tab;
}
el("detect").onclick=async()=>{
  try {
    const tab=await active();
    const code=await browser.tabs.detectLanguage(tab.id);
    const after=await active();
    if (code==="und" || !code || tab.id!==after.id || tab.url!==after.url) throw new Error();
    el("detected").textContent=Drafts.language(code,pl)+" ("+code+")";
  } catch {el("detected").textContent=t("unknown");}
};
el("pick").onclick=async()=>{
  resetDraft();
  try {
    const tab=await active();
    if (!Portals.match(tab.url,config)) throw new Error();
    await browser.tabs.executeScript(tab.id,{file:"catalog.js",frameId:0});
    const [value]=await browser.tabs.executeScript(tab.id,{file:"excerpt.js",frameId:0});
    const after=await active();
    if (!value || tab.id!==after.id || tab.url!==after.url) throw new Error();
    if (Drafts.sensitive(value)) {el("feedback").textContent=t("blocked");return;}
    el("source").value=value;
  } catch { el("feedback").textContent=t("noText"); }
};
el("make").onclick=()=>{
  resetDraft();
  const draft=Drafts.compose(el("source").value,el("intent").value,el("target").value,pl);
  if (!draft) {el("feedback").textContent=t("blocked");return;}
  el("draft").value=draft;
  el("review").hidden=false;
  el("review").scrollIntoView({block:"nearest"});
};
el("clear").onclick=()=>{el("source").value="";resetDraft();};
el("copy").onclick=async()=>{
  const text=el("draft").value;
  if (!text.trim() || Drafts.sensitive(text)) {el("feedback").textContent=t("blocked");return;}
  try {
    await navigator.clipboard.writeText(text);
    el("feedback").textContent=t("copied");
  } catch { el("draft").select(); el("feedback").textContent=t("manual"); }
};
