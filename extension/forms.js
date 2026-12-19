"use strict";
Object.assign(copy,{
  contact:["Paste contact details","Wklej dane kontaktowe"],
  card:["One per line, e.g. First name: Ada or City: Warsaw","Po jednej parze w wierszu, np. Imię: Anna albo Miasto: Warszawa"],
  propose:["Match to preview","Dopasuj do podglądu"],
  forms:["Forms","Formularze"], preview:["Suggest fields","Zaproponuj pola"],
  formTip:["On a saved HTTPS portal, review detected fields. Enter only contact details you want to share.",
    "Na zapisanym portalu HTTPS sprawdź rozpoznane pola. Wpisz tylko dane, które chcesz udostępnić."],
  risk:["Fill shares selected contact details with this site. It can save edits immediately. Undo only clears unchanged entries in this document.",
    "Wpisanie przekazuje stronie zaznaczone dane kontaktowe. Może je od razu zapisać. Cofnij czyści tylko niezmienione wpisy w tym dokumencie."],
  apply:["Fill selected","Wpisz zaznaczone"], undo:["Undo","Cofnij"],
  selectRows:["Tick the fields to fill.","Zaznacz pola do wpisania."],
  stale:["Check the page and preview again.","Sprawdź stronę i ponów podgląd."],
  none:["No eligible empty contact fields.","Brak odpowiednich pustych pól kontaktowych."],
  changed:["Filled","Wpisano"], undone:["Cleared","Wyczyszczono"],
  "given-name":["First name","Imię"],"family-name":["Last name","Nazwisko"],name:["Full name","Imię i nazwisko"],
  organization:["Company","Firma"],email:["Email","E-mail"], tel:["Phone","Telefon"],
  "address-line1":["Street address","Ulica i numer"],"address-level2":["City","Miejscowość"],
  "postal-code":["Postal code","Kod pocztowy"], "country-name":["Country","Kraj"]
});
async function pageRequest(op,data={},binding=null) {
  const tab=await active();
  const saved=(await browser.storage.local.get("config")).config;
  if (!Portals.match(tab.url,saved) || (binding && (binding.id!==tab.id || binding.url!==tab.url))) throw new Error();
  await browser.tabs.executeScript(tab.id,{file:"fields.js",frameId:0});
  if (["guide","errors","article","targets"].includes(op))
    await browser.tabs.executeScript(tab.id,{file:"guide.js",frameId:0});
  const current=await active();
  if (current.id!==tab.id || current.url!==tab.url) throw new Error();
  const response=await browser.tabs.sendMessage(tab.id,{scope:"fields",op,url:tab.url,...data},{frameId:0});
  if (!response) throw new Error();
  return {...response,id:tab.id,url:tab.url};
}
let preview;
const formNote=text=>{el("formStatus").textContent=text;};
function resetFields(){
  preview=null;
  el("card").value="";
  el("contact").hidden=true;
  el("contact").open=false;
  el("rows").replaceChildren();
  el("apply").hidden=true;
}
el("preview").onclick=async()=>{
  resetFields();
  try {
    preview=await pageRequest("preview");
    const rows=el("rows");
    if (!preview.fields.length) return formNote(t("none"));
    formNote(new URL(preview.url).host+" · "+t("selectRows"));
    preview.fields.forEach(({kind,label},index)=>{
      const row=document.createElement("div"), check=document.createElement("input"), input=document.createElement("input");
      const title=document.createElement("label");
      check.type="checkbox";
      title.append(check, t(kind)+(label && label!==t(kind)?" · "+label:""));
      input.type=["email","tel"].includes(kind)?kind:"text";
      input.autocomplete="off";
      input.spellcheck=false;
      input.maxLength=150;
      input.setAttribute("aria-label",t(kind)+" "+(index+1));
      input.oninput=()=>{
        // Suggest values only within this preview. The checkboxes remain manual.
        const first=k=>Array.from(rows.children).find((_,i)=>preview.fields[i].kind===k)?.lastChild.value.trim();
        input.dataset.manual="1";
        Array.from(rows.children).forEach((other,i)=>{
          const field=other.lastChild,key=preview.fields[i].kind;
          if (!field.dataset.manual && key===kind) field.value=input.value;
          if (!field.dataset.manual && key==="name" && ["given-name","family-name"].includes(kind))
            field.value=[first("given-name"),first("family-name")].filter(Boolean).join(" ");
        });
      };
      row.append(title,input);
      rows.append(row);
    });
    el("apply").hidden=false;
    el("contact").hidden=false;
  } catch {resetFields();formNote(t("error"));}
};
el("apply").onclick=async()=>{
  const rows=[];
  Array.from(el("rows").children).forEach((row,index)=>{
    const value=row.lastChild.value.trim();
    if (row.querySelector("input").checked && value) rows.push({index,value});
  });
  if (!rows.length) return formNote(t("selectRows"));
  const binding=preview;
  resetFields();
  try {
    const {count}=await pageRequest("apply",{token:binding.token,rows},binding);
    formNote(t("changed")+" "+count+" / "+rows.length+(count!==rows.length?" · "+t("stale"):""));
  } catch {formNote(t("stale"));}
};
el("undo").onclick=async()=>{
  resetFields();
  try {formNote(t("undone")+" "+(await pageRequest("undo")).count);}
  catch {formNote(t("error"));}
};

el("propose").onclick=()=>{
  const text=el("card").value;
  if (!preview || Drafts.sensitive(text)) return formNote(t("blocked"));
  const clean=s=>s.trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[- ]/g,"");
  const aliases={miasto:"address-level2",ulica:"address-line1",numertelefonu:"tel",nazwafirmy:"organization",
    nazwisko:"family-name",adresemail:"email",zip:"postal-code",adres:"address-line1",telefon:"tel"};
  for (const {kind} of preview.fields)
    for (const label of copy[kind]) aliases[clean(label)]=kind;
  const values=new Map();
  for (const line of text.split(/\r?\n/)){
    const pair=line.match(/^([^:=]{1,45})[:=](.{1,150})$/);
    if (!pair) continue;
    const k=aliases[clean(pair[1])];
    if (k) values.set(k,values.has(k)?"":pair[2].trim());
  }
  if (!values.has("name") && values.get("given-name") && values.get("family-name"))
    values.set("name",values.get("given-name")+" "+values.get("family-name"));
  let count=0;
  preview.fields.forEach(({kind},i)=>{
    const field=el("rows").children[i].lastChild;
    const value=values.get(kind);
    if (!field.value && value && value.length<=150) {field.value=value;count++;}
  });
  el("card").value="";
  el("contact").open=false;
  formNote(new URL(preview.url).host+" · "+count+" · "+t("selectRows"));
};
