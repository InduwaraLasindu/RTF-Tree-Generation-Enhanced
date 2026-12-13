const assert=require("node:assert/strict");const {randomTree}=require("../viewer/selection.js");
const c={profiles:[{id:"a",shape:"round",namespace:"minecraft"},{id:"b",shape:"conifer",namespace:"mod"},{id:"missing",shape:"missing"}],shapes:{round:[{index:0,tier:"bush"},{index:1,tier:"old_growth"}],conifer:[{index:0,tier:"large"},{index:1,tier:"rare"}]}};
assert.equal(randomTree(c,null,()=>0).profile.id,"a");assert.equal(randomTree(c,null,()=>.999).profile.id,"b");assert.equal(randomTree(c,null,()=>.999).variant.tier,"rare");
assert.notEqual(randomTree(c,{profile:"a",shape:"round",variant:0},()=>0).variant.index,0);
assert.equal(randomTree({profiles:[],shapes:{}},null),null);
console.log("Global random selection tests passed");
