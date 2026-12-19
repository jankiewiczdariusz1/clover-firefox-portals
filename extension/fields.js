"use strict";
// One isolated instance per document. No page messages, storage or network.
(() => {
  if (globalThis.cloverFields) return;
  globalThis.cloverFields=true;
  const types = {
    "given-name":/^(imie|first name|firstname|given name)$/,
    "family-name":/^(nazwisko|last name|lastname|family name|surname)$/,
    name:/^(imie i nazwisko|full name|name)$/,
    organization:/^(firma|nazwa firmy|company|organization|organisation)$/,
    email:/^(email|e mail|adres e ?mail)$/,
    tel:/^(telefon|numer telefonu|telefon komorkowy|tel|phone|phone number|mobile)$/,
    "address-line1":/^(ulica|ulica i numer|adres|address|street|address line 1|street address)$/,
    "address-level2":/^(miasto|miejscowosc|city|town)$/,
    "postal-code":/^(kod pocztowy|postal code|postcode|zip|zip code)$/,
    "country-name":/^(kraj|country)$/
  };
  function normalize(s) {
    return s.toLowerCase().replaceAll("ł","l").normalize("NFD").replace(/[\u0300-\u036f]/g,"")
      .replace(/[^a-z0-9]+/g," ").replace(/\b(required|wymagane|opcjonalne|optional)\b/g,"").trim();
  }
  const risky=/cardholder|kredyt|płatn|platn|kod potwierdzenia|verification|passcode|kod dostepu|kod sms|2fa|mfa|password|passwd|haslo|login|username|user name|pesel|nip\b|regon|passport|dowod|dokument|identity|national id|bank|account|konto|iban|swift|card|kart|credit|debit|cvc|cvv|cc |pin\b|otp|one time|token|secret|auth|weryfik|security|captcha|tax|birth|urodzen|signature|podpis|consent|zgod/;
  function visible(n) {
    if (!n.checkVisibility({opacityProperty:true,visibilityProperty:true}) ||
        n.closest('[hidden],[inert],[aria-hidden=true]')) return false;
    const rect=n.getBoundingClientRect();
    for (let p=n; p; p=p.parentElement) {
      const style=getComputedStyle(p);
      if (style.clipPath!=="none" || style.clip!=="auto" || parseFloat(style.opacity)<0.15) return false;
      if (p!==n && [style.overflowX,style.overflowY].some(x=>x==="hidden"||x==="clip")) {
        const bounds=p.getBoundingClientRect();
        if (rect.right<=bounds.left || rect.left>=bounds.right || rect.bottom<=bounds.top || rect.top>=bounds.bottom) return false;
      }
    }
    return rect.width>=20 && rect.height>=10 && rect.right>0 && rect.left<innerWidth &&
      rect.bottom+scrollY>0 && getComputedStyle(n).pointerEvents!=="none";
  }
  function identify(n) {
    if (!n.isConnected || !["text","email","tel"].includes(n.type) || n.matches(":disabled,:read-only") ||
        n.getAttribute("aria-disabled")==="true" || !visible(n)) return;
    const form=n.form;
    if (!form || form.autocomplete==="off" || form.method==="dialog") return;
    let action;
    try { action=new URL(form.action); } catch {return;}
    if (action.origin!==location.origin || action.protocol!=="https:" || action.username || action.password ||
        /login|signin|sign-in|oauth|payment/.test(action.pathname.toLowerCase()) ||
        Array.from(form.elements).some(e=>e.type==="password" || /^(current-password|new-password|one-time-code|cc-)/i.test(e.autocomplete||"") || e.hasAttribute("formaction"))) return;
    const label=Array.from(n.labels||[],l=>l.textContent).join(" ");
    const aria=(n.getAttribute("aria-labelledby")||"").split(/\s+/).map(id=>document.getElementById(id)?.textContent||"").join(" ");
    const hints=[label,aria,n.getAttribute("aria-label")||"",n.placeholder,n.name,n.id];
    const ac=n.getAttribute("autocomplete")?.trim().toLowerCase()||"";
    if (risky.test(normalize([...hints,ac].join(" "))) || /[\u202a-\u202e\u2066-\u2069]/.test(hints.join(""))) return;
    const keys=new Set();
    if (ac && ac!=="on") {
      const key=ac==="street-address"?"address-line1":ac;
      if (!Object.hasOwn(types,key)) return;
      keys.add(key);
    }
    if (n.type!=="text") keys.add(n.type);
    for (const hint of hints)
      for (const [k,re] of Object.entries(types)) if (re.test(normalize(hint))) keys.add(k);
    if (keys.size!==1) return;
    return {n,form,kind:[...keys][0],signature:JSON.stringify([action.href,form.method,hints,ac,n.type]),
      label:(label||aria||hints[2]).trim().slice(0,55)};
  }
  let pending,history=[];
  const valid=(item)=>{
    const current=identify(item.n);
    return current && item.signature===current.signature && item.form===current.form && item.kind===current.kind;
  };
  function write(n,value) {
    n.value=value;
    n.dispatchEvent(new Event("input",{bubbles:true}));
    n.dispatchEvent(new Event("change",{bubbles:true}));
  }
  function handle(msg) {
    if (document.visibilityState!=="visible" || location.href!==msg.url || window!==window.top) return;
    if (msg.op==="preview") {
      const items=Array.from(document.querySelectorAll("input")).slice(0,250)
        .map(identify).filter(item=>item && !item.n.value).slice(0,30);
      const token=crypto.randomUUID();
      pending={token,items,url:location.href,until:Date.now()+120000};
      return {token,fields:items.map(({kind,label})=>({kind,label}))};
    }
    if (msg.op==="apply") {
      const preview=pending;
      pending=null;
      if (!preview || preview.url!==location.href || preview.token!==msg.token || Date.now()>preview.until) return;
      let count=0;
      for (const {index,value} of msg.rows) {
        const item=preview.items[index];
        if (!item || msg.url!==location.href || !valid(item) || item.n.value || !value.trim() ||
            value.length>150 || /[\r\n]/.test(value)) continue;
        const test=item.n.cloneNode(false);
        test.value=value;
        if (!test.validity.valid || (test.maxLength>=0 && value.length>test.maxLength) ||
            value.length<test.minLength || test.value!==value) continue;
        write(item.n,value);
        if (item.n.value===value) {
          count++;
          history.push({...item,value,url:msg.url});
        }
      }
      history=history.slice(-60);
      return {count};
    }
    if (msg.op==="undo") {
      let count=0;
      const previous=history;
      history=[];
      for (const item of previous) {
        if (item.url===location.href && valid(item) && item.n.value===item.value) {
          write(item.n,"");
          count++;
        }
      }
      return {count};
    }
    return globalThis.cloverGuide?.(msg);
  }
  browser.runtime.onMessage.addListener((msg,sender)=>{
    if (sender.id===browser.runtime.id && sender.url===browser.runtime.getURL("popup.html") &&
        msg?.scope==="fields") return Promise.resolve(handle(msg));
  });
  window.addEventListener("pagehide",()=>{pending=null;history=[];});
})();
