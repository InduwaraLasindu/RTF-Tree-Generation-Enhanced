"use strict";
// Pure functions, also exercised by Node tests. Pick a valid profile first, then
// a variant across ALL its growth stages, irrespective of the current UI filters.
function randomTree(catalog, current, rng=Math.random) {
  const profiles=catalog.profiles.filter(p=>catalog.shapes[p.shape]?.length);
  if(!profiles.length)return null;
  const count=profiles.reduce((sum,p)=>sum+catalog.shapes[p.shape].length,0);
  const choices=profiles.flatMap(p=>catalog.shapes[p.shape].map(r=>({profile:p,variant:r})));
  const pool=count>1?choices.filter(x=>x.profile.id!==current?.profile||x.variant.index!==current?.variant||x.profile.shape!==current?.shape):choices;
  return pool[Math.min(pool.length-1,Math.floor(rng()*pool.length))]||null;
}
function randomStyle(catalog,row,rng=Math.random){
 const policy=catalog.rarity_policy?.builder||{},styles=(catalog.decoration_styles||["natural"]).filter(s=>s!=="builder");
 if(policy.eligible_tiers?.includes(row.tier)&&rng()<(policy.random_viewer_probability||0))return "builder";
 return styles[Math.min(styles.length-1,Math.floor(rng()*styles.length))]||"natural";
}
if(typeof module!=="undefined")module.exports={randomTree,randomStyle};
