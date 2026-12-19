/* Isolated tests: no network or data writes. Node's built-in VM. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const storage = new Map();
const context = vm.createContext({
  console, URL, Date, Number, Math,
  localStorage: {getItem: k => storage.get(k) ?? null, setItem: (k,v) => storage.set(k,v)},
  window: {}, navigator: {}, location: {hash:""},
  document: {
    body:{style:{}, dataset:{}}, documentElement:{style:{setProperty(){}}},
    head:{append(){}}, createElement:()=>({}), addEventListener(){}
  },
});
for (const f of ["base.js","extra.js","app5.js"])
  vm.runInContext(fs.readFileSync("docs/"+f,"utf8"), context, {filename:f});
const evaluate = src => vm.runInContext(src,context);
evaluate(`
  const current = new Date().toISOString();
  const testRow = {
    symbol:"TEST",name:"<script>test</script>",currency:"USD",price:10,date:current.slice(0,10),
    quote_time:current,latest_price:10,latest_price_date:current.slice(0,10),
    classification_verified:true,identity_version:2,qualified:true,score:61,rvol:4,
    sector:"Technology",industry:"Information Technology Services",rsi:56,
    comparison:{sufficient:true,n:100,companies:50,prob:{10:60,20:40,50:11,100:1,500:null,1000:null},
      short:{up:18,down:22},down:{10:50},by_time:{20:{5:{percent:3},10:{percent:5},20:{percent:15}}},
      timing:{20:23}},
    company_profile:{source:"Yahoo Finance",observed_at:Date.now()/1000,
      business_summary:"Offers outsourcing services. <img src=x onerror=alert(1)>",
      analyst_targets:{low:5,mean:15,high:22,count:3,currency:"USD"}}
  };
`);
assert.equal(evaluate('frequency51(testRow.comparison,20,90)'),40);
assert.equal(evaluate('frequency51(testRow.comparison,20,5)'),3);
assert.equal(evaluate('frequency51(testRow.comparison,10,10)'),18);
assert.equal(evaluate('frequency51(testRow.comparison,20,60)'),null);
assert.equal(evaluate('frequency51(testRow.comparison,500,90)'),null);
assert.equal(evaluate('frequency51({sufficient:false,prob:{20:100}},20,90)'),null);
assert.match(evaluate('probabilityRows51(testRow,10)'),/Ribasso del 10%.*22%/);
assert.match(evaluate('probabilityRows51(testRow,5)'),/Ribasso del 10%.*n\/d/);
assert.match(evaluate('analyst51(testRow,currentQuote51(testRow))'),/\+50%/);
assert.match(evaluate('analyst51(testRow,currentQuote51(testRow))'),/forecast51/);
assert.doesNotMatch(evaluate('analyst51({...testRow,stale:true},currentQuote51(testRow))'),/forecast51/);
assert.doesNotMatch(evaluate('analyst51({...testRow,currency:"EUR"},currentQuote51(testRow))'),/forecast51/);
assert.match(evaluate('analyst51({...testRow,company_profile:null},currentQuote51(testRow))'),/Non disponibili/);
assert.doesNotMatch(evaluate('analyst51({...testRow,company_profile:{...testRow.company_profile,observed_at:Date.now()/1000-31*86400}},currentQuote51(testRow))'),/forecast51/);
assert.match(evaluate('profile51(testRow)'),/servizi esternalizzati/);
assert.doesNotMatch(evaluate('profile51(testRow)'),/<img src=/);
assert.match(evaluate('detail(testRow)'),/Di cosa si occupa/);
assert.match(evaluate('detail(testRow)'),/Analisi tecnica avanzata/);
assert.doesNotMatch(evaluate('detail(testRow)'),/<script>test/);
assert.match(evaluate('detail(testRow)'),/&lt;script&gt;test/);
evaluate('data.intraday={TEST:{price:11,currency:"USD",closed:true,classification_verified:true,end:current}}');
assert.equal(evaluate('currentQuote51(testRow).value'),11);
evaluate('data.intraday.TEST.closed=false');
assert.equal(evaluate('currentQuote51(testRow).value'),10);
console.log("OK UI 5.1: frequenze, orizzonti, dati mancanti, consenso, quotazioni, escaping");
