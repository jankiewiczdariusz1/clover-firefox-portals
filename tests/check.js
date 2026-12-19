"use strict";
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const read = f => fs.readFileSync("extension/" + f, "utf8");
const manifest=JSON.parse(read("manifest.json"));
assert.deepEqual(manifest.permissions,["activeTab","storage","nativeMessaging"]);
assert.equal(manifest.content_scripts,undefined);
assert.equal(manifest.incognito,"not_allowed");
const ctx=vm.createContext({URL});
vm.runInContext(read("catalog.js"),ctx);
const api=ctx.Portals;
assert.equal(api.origin("HTTPS://Portal.Example.org:443/"),"https://portal.example.org");
assert.equal(api.origin("https://portal.example.org:8006"),"https://portal.example.org:8006");
for(const invalid of ["http://a.test","https://u:p@a.test","https://a.test/path",
  "https://a.test/?x","https://a.test#key","https://a.test:0","https://a.test:99999",
  "javascript:alert(1)","https://127.1","https://a.test\\@example.org","https://a.test.","",null])
  assert.equal(api.origin(invalid),null,invalid);
const config={router:"https://router.example.org",proxmox:"https://portal.example.org:8006",
              github:"https://other.invalid",custom:"https://github.com"};
assert.equal(api.match("https://github.com/owner/project",config),"github");
assert.equal(api.match("https://portal.example.org:8006/",config),"proxmox");
assert.equal(api.match("https://router.example.org/login",config),"router");
for(const url of ["https://portal.example.org","https://github.com.evil.invalid/",
                  "https://github.com:8000","https://a@github.com","http://github.com",
                  "about:blank","https://other.invalid"])
  assert.equal(api.match(url,config),null);
for(const [key,site] of Object.entries(api.builtins)) assert.equal(api.match(site),key);
function ui(label="Settings",href="/settings"){
  return {
    textContent:label,
    get value(){throw Error("Read form content");},
    getClientRects:()=>[1], closest:()=>false, getAttribute:k=>k==="href"?href:null,
    hasAttribute:k=>k==="href",scrollIntoView(){}, animate(){this.found=true;},
    click(){throw Error("Unexpected click");}
  };
}
async function probe({origin="https://github.com",path="/a/b",signals=[],buttons=[ui()],top=true}={}){
  const window={};
  if(top) window.top=window;
  const frame={window,URL,location:new URL(origin+path),browser:{storage:{local:{get:async()=>({config})}}},
    document:{baseURI:origin,querySelectorAll:s=>s.startsWith("nav a,")?buttons:
      signals.some(w=>s.includes(w))?[ui()]:[]},
    getComputedStyle:()=>({visibility:"visible"})};
  vm.createContext(frame);
  vm.runInContext(read("catalog.js"),frame);
  return vm.runInContext(read("probe.js"),frame);
}
async function run(){
  assert.equal(await probe({top:false}),null);
  assert.equal(await probe({origin:"https://example.org"}),null);
  for (const [signal,state] of [["one-time-code","verification"],["password","login"],["dialog","dialog"]]){
    const result=await probe({signals:[signal]});
    assert.equal(result.state,state);
    assert.equal(result.highlighted,false);
  }
  assert.equal((await probe({signals:["dialog","password"]})).state,"dialog");
  assert.equal((await probe({path:"/a/b/settings"})).state,"settings");
  assert.equal((await probe({signals:["nav"],buttons:[ui("Ustawienia")]})).highlighted,true);
  for (const buttons of [[ui(),ui()],[ui("Delete")],[ui("Settings","https://bad.invalid")],[]])
    assert.equal((await probe({buttons})).highlighted,false);
  const event={addListener(){}};
  const calls=[];
  const browser={runtime:{id:"example",onMessage:event,getURL:path=>path},
    tabs:{onUpdated:event,onRemoved:event,onActivated:event,query:async()=>[{id:1,url:"https://github.com/"}],
      create:async d=>calls.push(d.url)},
    windows:{onFocusChanged:event,getCurrent:async()=>({incognito:false})},
    storage:{local:{get:async()=>({config})}}};
  const bg=vm.createContext({browser,URL,clearTimeout,setTimeout});
  vm.runInContext(read("catalog.js"),bg);
  vm.runInContext(read("background.js"),bg);
  await new Promise(resolve=>setImmediate(resolve));
  for (const key of ["__proto__","constructor","https://example.org","grafana"]) {
    assert.equal((await bg.openPortal(key)).ok,false);
  }
  assert.equal((await bg.openPortal("github")).ok,true);
  assert.deepEqual(calls,["https://github.com/"]);
  assert.equal((await bg.status()).state,"idle");
  vm.runInContext('recent={id:1,until:Date.now()+10000,summary:{state:"page"}}',bg);
  assert.equal((await bg.status()).state,"page");
  bg.forget(1);
  assert.equal((await bg.status()).state,"idle");
  vm.runInContext('recent={id:1,until:Date.now()-1,summary:{state:"page"}}',bg);
  assert.equal((await bg.status()).state,"idle");
  console.log("OK · origins, scope, classification, highlight, expiry and shortcuts");
}
run().catch(e=>{console.error(e);process.exitCode=1;});
vm.runInContext(read("prompts.js"),ctx);
const ai=ctx.Drafts;
assert.equal(ai.languages.length,16);
assert.equal(Object.keys(ai.modes).length,5);
for(const pl of [false,true]) for(const key of Object.keys(ai.modes)) for(const lang of ai.languages){
  const passage='Example "quoted" passage.';
  const draft=ai.compose(passage,key,lang,pl);
  assert.ok(draft.includes(ai.language(lang,pl)) && draft.endsWith(JSON.stringify(passage)));
}
for(const blocked of ["","123456","password: sample-only","AB".repeat(1501),"otp=demo"])
  assert.equal(ai.compose(blocked,"translate","pl",true),null);
assert.equal(ai.compose("example","none","pl",false),null);
assert.equal(ai.compose("example","translate","xx",false),null);
console.log("OK · five prompt modes, sixteen languages, invalid and sensitive input");
