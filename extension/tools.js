"use strict";
Object.assign(copy,{
  cloudGuide:["Send goal to OpenAI · GPT-6 Luna","Wyślij cel do OpenAI · GPT-6 Luna"],
  cloudNote:["Paid API. Sends your goal and control categories. Remove private data first.","Płatne API. Wyślesz cel i kategorie przycisków. Najpierw usuń prywatne dane."],
  cloudFail:["Check the OpenAI helper configuration, connection and billing.","Sprawdź konfigurację pomocnika OpenAI, połączenie i rozliczenia API."],
  cloudWorking:["Waiting for OpenAI…","Czekam na OpenAI…"],
  guideTitle:["Find a control","Wskaż przycisk"],
  goal:["What do you want to do? Omit personal data.","Co chcesz zrobić? Pomiń dane osobowe."],
  locate:["Ask local AI","Zapytaj lokalną AI"], diagnose:["Check errors","Sprawdź błędy"],
  guideTip:["Local Ollama receives your goal and control categories. It never clicks.","Lokalna Ollama otrzyma Twój cel i kategorie przycisków. Niczego nie kliknie."],
  found:["Highlighted for 8 seconds","Wskazano na 8 sekund"],
  ambiguous:["No unique match. Try a more specific goal.","Brak jednoznacznego dopasowania. Podaj dokładniejszy cel."],
  working:["Working locally…","Pracuję lokalnie…"],
  localFail:["Check the Linux helper and local model.","Sprawdź program pomocniczy dla Linuksa i lokalny model."],
  noErrors:["No recognised error in visible messages.","Brak rozpoznanego błędu w widocznych komunikatach."],
  denied:["Access denied. Check the site, account and permissions.","Brak dostępu. Sprawdź adres, konto i uprawnienia."],
  absent:["Page not found. Open the portal homepage and check the link.","Nie znaleziono strony. Sprawdź odnośnik od strony głównej portalu."],
  network:["Service unavailable. Check your connection and whether the last operation succeeded before retrying.",
    "Problem z usługą. Przed ponowieniem sprawdź połączenie i wynik poprzedniej operacji."],
  required:["Check required fields and their format.","Sprawdź wymagane pola i format danych."],
  conflict:["Check for an existing record or a newer version.","Sprawdź, czy wpis już istnieje lub jest nowsza wersja."],
  wait:["Request limit. Wait before trying again.","Limit zapytań. Odczekaj przed ponowieniem."],
  invalidField:["Review marked fields. Check the expected format.","Sprawdź oznaczone pola i wymagany format."],
  desk:["AI · PDF and voice","AI · PDF i głos"],
  article:["Read article","Wczytaj artykuł"], articleFail:["No readable article on this portal.","Nie znaleziono artykułu na tym portalu."],
  labTip:["Open a separate tab for review before processing.","Otwiera osobną kartę z podglądem przed analizą."],
  search:["Search","Szukaj"], help:["Help","Pomoc"],profile:["Profile","Profil"],downloads:["Downloads","Pobrane"],
  languageControl:["Language","Język"],notifications:["Notifications","Powiadomienia"],next:["Next","Dalej"],back:["Back","Wstecz"],edit:["Edit","Edytuj"],settingsControl:["Settings","Ustawienia"]
});
const guideNote=value=>{el("guideStatus").textContent=value;};
el("diagnose").onclick=async()=>{
  try {
    const {errors}=await pageRequest("errors");
    guideNote(errors.length?errors.map(t).join("\n"):t("noErrors"));
  } catch {guideNote(t("error"));}
};
el("locate").onclick=()=>locateControl(false);
el("cloudGuide").onclick=e=>e.isTrusted && locateControl(true);
async function locateControl(cloud){
  const text=el("goal").value.trim();
  if (!text || Drafts.sensitive(text)) return guideNote(t("blocked"));
  el("cloudGuide").disabled=el("locate").disabled=true;
  guideNote(t(cloud?"cloudWorking":"working"));
  try {
    const binding=await pageRequest("targets");
    const choices=binding.choices;
    if (!choices.length) return guideNote(t("ambiguous"));
    const {choice,error}=await browser.runtime.sendNativeMessage("pl.clover.portals_local",{op:cloud?"luna":"ai",task:"guide",text,choices});
    if (error) return guideNote(t(cloud?"cloudFail":"localFail"));
    if (!choices.includes(choice) || el("goal").value.trim()!==text ||
        !(await pageRequest("guide",{choice},binding)).ok) return guideNote(t("ambiguous"));
    guideNote(t("found")+" · "+t(["settings","language"].includes(choice)?choice+"Control":choice));
  } catch {guideNote(t("error")+" "+t(cloud?"cloudFail":"localFail"));}
  finally {el("cloudGuide").disabled=el("locate").disabled=false;}
};
async function openDesk(text,cut=false,task="summary") {
  const bg=await browser.runtime.getBackgroundPage();
  const key=crypto.randomUUID();
  bg.cloverDrafts.set(key,{text,cut,task,lang:el("target").value});
  bg.setTimeout(()=>bg.cloverDrafts.delete(key),30000);
  await browser.tabs.create({url:browser.runtime.getURL("desk.html")+"#"+key});
}
el("desk").onclick=()=>openDesk(el("source").value,false,el("source").value?el("intent").value:"summary");
el("article").onclick=async()=>{
  try {
    const {text,cut}=await pageRequest("article");
    if (!text) throw new Error();
    await openDesk(text,cut);
  } catch {el("labTip").textContent=t("articleFail");}
};
