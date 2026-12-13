const assert=require("node:assert/strict"),{decorateModel,resolveBlocks}=require("../viewer/decorations.js");
const model={voxels:[0,0,0,1,0,0,1,0,1,0,0,2,0,3,1],decorations:{natural:[0,1,0,5,1,1,1,0,8,1,0,2,0,7,1]}};
const p={log:"minecraft:oak_log",wood:"minecraft:oak_wood",leaf:"minecraft:oak_leaves",alternate_leaves:["minecraft:flowering_azalea_leaves"]};
const d=decorateModel(model,"natural",p);assert.equal(d.count,4);const blocks=resolveBlocks(d,p);assert.equal(blocks.find(b=>b.Name==="minecraft:vine").Properties.west,"true");assert.ok(blocks.some(b=>b.Name===p.wood));assert.ok(blocks.some(b=>b.Name===p.alternate_leaves[0]));assert.equal(decorateModel(model,"natural",p,"minecraft:savanna").count,3);
assert.equal(decorateModel(model,"natural",{log:p.log,leaf:null}).count,3);
console.log("Decoration resolution tests passed");
