const assert=require("node:assert/strict");const {randomTree,randomStyle}=require("../viewer/selection.js");
const c={profiles:[{id:"a",shape:"round",namespace:"minecraft"},{id:"b",shape:"conifer",namespace:"mod"},{id:"missing",shape:"missing"}],shapes:{round:[{index:0,tier:"bush"},{index:1,tier:"old_growth"}],conifer:[{index:0,tier:"large"},{index:1,tier:"rare"}]}};
assert.equal(randomTree(c,null,()=>0).profile.id,"a");assert.equal(randomTree(c,null,()=>.999).profile.id,"b");assert.equal(randomTree(c,null,()=>.999).variant.tier,"rare");
assert.notEqual(randomTree(c,{profile:"a",shape:"round",variant:0},()=>0).variant.index,0);
assert.equal(randomTree({profiles:[],shapes:{}},null),null);
console.log("Global random selection tests passed");

const policy={decoration_styles:["natural","builder"],rarity_policy:{builder:{eligible_tiers:["large"],random_viewer_probability:.04}}};assert.equal(randomStyle(policy,{tier:"large"},()=>.02),"builder");assert.equal(randomStyle(policy,{tier:"large"},()=>.05),"natural");assert.equal(randomStyle(policy,{tier:"bush"},()=>0),"natural");
