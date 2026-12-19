"use strict";
const pl = browser.i18n.getUILanguage().startsWith("pl");
const copy = {
  scan:["Check tab and show settings","Sprawdź kartę i wskaż ustawienia"],
  hint:["Checks one supported tab. You make every click.","Sprawdza jedną obsługiwaną kartę. Ty decydujesz, co kliknąć."],
  links:["Open a portal","Otwórz portal"],
  add:["My HTTPS portals","Moje portale HTTPS"],
  type:["Shortcut","Skrót"], url:["HTTPS origin, optional port","Adres HTTPS, opcjonalnie port"],
  save:["Save","Zapisz"], remove:["Remove shortcut","Usuń skrót"],
  trust:["Only add a trusted address without a path. Stop if Firefox warns about a certificate.","Dodaj zaufany adres bez ścieżki. Przerwij, jeśli Firefox ostrzega o certyfikacie."],
  local:["Linux and Codex","Linux i Codex"],
  notice:["Optional. Programs running as you can open a shortcut and read the last check for up to two minutes. Install the local host first.","Opcjonalnie. Programy na Twoim koncie mogą otworzyć skrót i odczytać wynik przez maksymalnie dwie minuty. Najpierw zainstaluj lokalny host."],
  enable:["Enable local bridge","Włącz połączenie lokalne"],
  connected:["Connected","Połączono"], off:["Off","Wyłączone"], waiting:["Waiting for the local host","Oczekiwanie na lokalny host"],
  saved:["Saved locally.","Zapisano lokalnie."], removed:["Removed.","Usunięto."],
  invalid:["Check HTTPS, port and duplicate addresses.","Sprawdź HTTPS, port i powtarzające się adresy."],
  error:["Open a supported HTTPS page or add its address. Reload tabs opened before installation.","Otwórz obsługiwaną stronę HTTPS lub dodaj jej adres. Odśwież karty otwarte przed instalacją."],
  login:["Sign-in or password field. Check the context.","Pole logowania lub hasła. Sprawdź, czego dotyczy."],
  verification:["Verification field. Keep your code private.","Pole weryfikacji. Zachowaj kod dla siebie."],
  page:["Page detected.","Wykryto stronę."], navigation:["Navigation detected.","Widoczne menu."],
  dialog:["Review the open dialog.","Sprawdź otwarte okno dialogowe."],
  settings:["Settings page detected.","Wykryto stronę ustawień."],
  highlighted:["Settings highlighted for 5 seconds.","Wskazano ustawienia na 5 sekund."],
  missing:["No unambiguous settings link.","Brak jednoznacznego odnośnika do ustawień."]
};
const t = key => copy[key][pl ? 1 : 0];
const el = id => document.getElementById(id);
const send = (action, options={}) => browser.runtime.sendMessage({action,...options});
document.documentElement.lang = pl ? "pl" : "en";
for (const node of document.querySelectorAll("[data-i]")) node.textContent=t(node.dataset.i);
const config = {};
function render() {
  const box = el("shortcuts");
  box.replaceChildren();
  for (const [key,url] of Object.entries(Portals.catalog(config))) {
    const link=document.createElement("button");
    link.textContent=Portals.labels[key];
    link.title=url;
    link.addEventListener("click", async () => {
      if ((await send("open",{key})).ok) window.close();
      else el("result").textContent=t("error");
    });
    box.append(link);
  }
  el("origin").value=config[el("key").value] || "";
}
function connection({enabled,connected}) {
  el("bridge").checked=enabled;
  el("online").textContent=t(!enabled?"off":connected?"connected":"waiting");
}
async function start() {
  Object.assign(config, (await browser.storage.local.get("config")).config);
  for (const key of Portals.local) el("key").add(new Option(Portals.labels[key],key));
  render();
  connection(await send("connection"));
}
el("key").onchange=()=>{el("saved").textContent="";render();};
async function save(remove) {
  const key=el("key").value;
  const url=Portals.origin(el("origin").value.trim());
  if (!Portals.local.includes(key)) return;
  if (!remove && (!url || Object.entries(Portals.catalog(config)).some(([k,u])=>k!==key && u===url))) {
    el("saved").textContent=t("invalid");
    return;
  }
  if (remove) delete config[key];
  else config[key]=url;
  await browser.storage.local.set({config});
  await send("forget");
  render();
  el("saved").textContent=t(remove?"removed":"saved");
}
document.querySelector("form").onsubmit=e=>{e.preventDefault();save(false);};
el("remove").onclick=()=>save(true);
el("bridge").onchange=async e=>{
  connection(await send("toggle",{on:e.target.checked}));

};
el("scan").onclick=async()=>{
  try {
    const r=await send("scan");
    if (!r.ok) throw new Error();
    let msg=Portals.labels[r.portal]+" · "+t(r.state);
    if (["page","navigation"].includes(r.state)) msg+=" "+t(r.highlighted?"highlighted":"missing");
    el("result").textContent=msg;
  } catch {el("result").textContent=t("error");}
};
setInterval(async()=>{
  if (el("bridge").checked) connection(await send("connection"));
}, 1500);
start().catch(()=>{el("result").textContent=t("error");});
