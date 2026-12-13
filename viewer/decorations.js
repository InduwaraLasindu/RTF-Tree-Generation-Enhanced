"use strict";
// Merge sparse decoration patches with base voxels. The fifth integer carries
// leaf distance, log axis, vine support face, or snow thickness depending on role.
function decorateModel(model,style,profile,biome="all"){
 const key=(x,y,z)=>x+","+y+","+z, map=new Map();
 for(let i=0;i<model.voxels.length;i+=5){const v=model.voxels.slice(i,i+5);map.set(key(...v),v);}
 const dry=/desert|badlands|savanna|dryland|tundra|snowy|frozen|alpine|ice_spikes/.test(biome);
 const patch=model.decorations?.[style]||[];
 const kinds={12:"fence",13:"trapdoor",14:"pane",15:"slab",16:"stairs",17:"button",18:"fence_gate"};
 for(let i=0;i<patch.length;i+=5){
  const v=patch.slice(i,i+5),role=v[3];
  if(style==="natural"&&dry&&[8,9,10].includes(role))continue;
  if(role===5&&!profile.wood||role===6&&!profile.stripped||role===7&&!profile.alternate_leaves?.length)continue;
  if(role>=12&&!profile.builder_materials?.[kinds[role]])continue;
  if(role===18){const d=[[1,0,0],[-1,0,0],[0,0,1],[0,0,-1]][v[4]];if(!profile.builder_materials?.fence)continue;}
  map.set(key(...v),v);
 }
 if(!profile.leaf)for(const [k,v] of map)if([3,7].includes(v[3]))map.delete(k);
 const counts={};for(const v of map.values())counts[v[3]]=(counts[v[3]]||0)+1;
 return {...model,voxels:[...map.values()].flat(),count:map.size,roleCounts:counts,style};
}
function resolveBlocks(model,p){
 const axis="xyz",dirs={0:"east",1:"west",4:"south",5:"north"};
 const out=[];
 for(let i=0;i<model.voxels.length;i+=5){const [x,y,z,r,d]=model.voxels.slice(i,i+5);let name,properties={};
  if(r<=2){name=p.log;properties.axis=axis[r];}
  else if(r===5||r===6){name=(r===5?p.wood:p.stripped)||p.log;properties.axis=axis[d];}
  else if(r===3||r===7){name=r===7?p.alternate_leaves?.[0]||p.leaf:p.leaf;properties={distance:String(d),persistent:"false",waterlogged:"false"};}
  else if(r===8){name="minecraft:vine";properties={east:"false",west:"false",south:"false",north:"false",up:"false"};properties[dirs[d]]="true";}
  else if(r===9)name="minecraft:moss_carpet";
  else if(r===10)name="minecraft:brown_mushroom";
  else if(r===11){name="minecraft:snow";properties.layers=String(d);}
  else if(r>=12){const dirs=["east","west","south","north"],k={12:"fence",13:"trapdoor",14:"pane",15:"slab",16:"stairs",17:"button",18:"fence_gate"}[r];name=p.builder_materials?.[k];if(r===12||r===14){properties=Object.fromEntries(dirs.map((n,i)=>[n,String(Boolean(d&(1<<i)))]));properties.waterlogged="false";}else if(r===13)properties={facing:dirs[d^1],half:"bottom",open:"true",powered:"false",waterlogged:"false"};else if(r===15)properties={type:d?"top":"bottom",waterlogged:"false"};else if(r===16)properties={facing:dirs[d],half:"bottom",shape:"straight",waterlogged:"false"};else if(r===17)properties={face:"wall",facing:dirs[d^1],powered:"false"};else if(r===18)properties={facing:dirs[d],in_wall:"false",open:"false",powered:"false"};}
  if(name)out.push({pos:[x,y,z],Name:name,Properties:properties});
 }
 return out;
}
if(typeof module!=="undefined")module.exports={decorateModel,resolveBlocks};
