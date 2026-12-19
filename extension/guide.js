"use strict";
(() => {
  const targets={
    settings:/^(settings|ustawienia|preferences|preferencje|konfiguracja)$/,
    search:/^(search|szukaj|wyszukaj|wyszukiwanie)$/,
    help:/^(help|pomoc|support|wsparcie)$/,
    profile:/^(profile|profil|my profile|mój profil)$/,
    downloads:/^(downloads|pobrane|pobieranie)$/,
    language:/^(language|languages|język|języki)$/,
    notifications:/^(notifications|powiadomienia)$/,
    back:/^(back|wstecz|wróć)$/,
    next:/^(next|dalej|następna|następny)$/,
    edit:/^(edit|edytuj|zmień)$/
  };
  const visible=n=>!n.closest("[hidden],[inert],[aria-hidden=true]") &&
    n.checkVisibility({opacityProperty:true,visibilityProperty:true}) && n.getClientRects().length;
  function choices(){
    const found=new Map();
    for (const n of document.querySelectorAll('button,a[href],[role="menuitem"],[role="tab"],[role="button"]')) {
      if (!visible(n) || n.closest('form,article,[contenteditable],dialog,[role=dialog]') ||
          n.matches(':disabled,[aria-disabled=true]') || n.form) continue;
      if (n.hasAttribute("href")) {
        try {
          const u=new URL(n.getAttribute("href"),document.baseURI);
          if (u.origin!==location.origin || u.protocol!==location.protocol) continue;
        } catch {continue;}
      }
      const label=(n.getAttribute("aria-label")||n.innerText||"").toLowerCase().trim();
      for (const [k,re] of Object.entries(targets))
        if (re.test(label)) found.set(k,found.has(k)?null:n);
    }
    return new Map([...found].filter(([,n])=>n));
  }
  function errors(){
    const errors=new Set();
    const tests={
      denied:/\b(401|403)\b|access denied|brak (dostępu|uprawnień)|forbidden|unauthorized/i,
      absent:/\b404\b|not found|nie znaleziono/i,
      network:/\b(500|502|503|504)\b|timed? out|timeout|connection failed|problem z połączeniem/i,
      required:/wymagan|required|obowiązkow|uzupełnij/i,
      conflict:/\b409\b|conflict|konflikt|już istnieje|already exists/i,
      wait:/\b429\b|too many requests|zbyt wiele/i
    };
    for (const n of document.querySelectorAll('[role=alert],[aria-invalid=true],.error,.alert-danger,.invalid-feedback,h1')) {
      if (!visible(n) || n.closest("input,textarea,select,[contenteditable]")) continue;
      const text=n.innerText?.slice(0,800)||"";
      for (const [key,re] of Object.entries(tests)) if (re.test(text)) errors.add(key);
    }
    if (Array.from(document.querySelectorAll('[aria-invalid=true],input:user-invalid')).some(visible)) errors.add("invalidField");
    return {errors:[...errors]};
  }
  function article(){
    const root=document.querySelector("article")||document.querySelector("main,[role=main]");
    if (!root || document.designMode==="on") return {text:""};
    const blocked='form,textarea,select,input,[contenteditable],[role=textbox],dialog,[role=dialog],nav,aside,[hidden],[aria-hidden=true]';
    let text="";
    for (const p of root.querySelectorAll("h1,h2,h3,p,li")) {
      if (p.closest(blocked) || p.querySelector(blocked) || p.querySelector("p,li") || !visible(p)) continue;
      text+=p.innerText.trim()+"\n";
      if (text.length>8000) break;
    }
    return {text:text.trim().slice(0,8000),cut:text.length>8000};
  }
  globalThis.cloverGuide=msg=>{
    if (msg.op==="errors") return errors();
    if (msg.op==="article") return article();
    const items=choices();
    if (msg.op==="targets") return {choices:[...items.keys()]};
    const n=items.get(msg.choice);
    if (!n) return {ok:false};
    n.scrollIntoView({block:"center",behavior:"instant"});
    const frame={outline:"4px solid #ef8700",outlineOffset:"3px"};
    n.animate([frame,frame],{duration:8000});
    return {ok:true};
  };
})();
