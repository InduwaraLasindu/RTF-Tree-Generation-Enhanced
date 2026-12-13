"use strict";
const $=id=>document.getElementById(id),canvas=$("view");
let catalog,model,renderer,angle=.72,elevation=.28,request=0,materialRequest=0,drag=null,frame=0,textureCount=0;
function options(el,items){el.replaceChildren(...items.map(([v,t])=>{const o=document.createElement("option");o.value=v;o.textContent=t;return o;}));}
function profile(){return catalog?.profiles.find(p=>p.id===$("profile").value);}
function mods(){options($("mod"),[...new Set(catalog.profiles.filter(p=>catalog.shapes[p.shape]?.length).map(p=>p.namespace))].map(x=>[x,x]));biomes();}
function biomes(){const list=catalog.profiles.filter(p=>p.namespace===$("mod").value);options($("biome"),[["all","All profiles"],...[...new Set(list.flatMap(p=>p.biomes||[]))].sort().map(b=>[b,b])]);profiles();}
function profiles(){
 options($("profile"),catalog.profiles.filter(p=>p.namespace===$("mod").value&&catalog.shapes[p.shape]?.length&&($("biome").value==="all"||(p.biomes||[]).includes($("biome").value))).map(p=>[p.id,p.log+" / "+(p.leaf||"unresolved")]));
 const p=profile();if(p)$("shape").value=p.shape;tiers();
}
function tiers(){let rows=catalog.shapes[$("shape").value]||[];options($("tier"),[["all","All growth stages"],...[...new Set(rows.map(r=>r.tier))].map(t=>[t,t.replaceAll("_"," ")])]);variants();}
function variants(){let rows=(catalog.shapes[$("shape").value]||[]).filter(r=>$("tier").value==="all"||r.tier===$("tier").value);options($("variant"),rows.map(r=>[r.index,String(r.index+1).padStart(3,"0")+" · "+r.tier.replaceAll("_"," ")]));load();}
async function materials(){
 const id=++materialRequest,p=profile();if(!p||!renderer)return;
 try{const sources=await renderer.materials(p,()=>id===materialRequest);if(!sources||id!==materialRequest)return;
 const relevant=p.leaf?sources.slice(0,3):sources.slice(0,2);
 $("textureStatus").textContent=(textureCount?textureCount+" texture files imported. ":"")+relevant.filter(Boolean).length+"/"+relevant.length+" current material faces use imported source artwork; remaining faces use original preview textures.";draw();
 }catch(e){$("textureStatus").textContent="Texture error: "+e.message;}
}
async function load(){
 let id=++request,row=(catalog.shapes[$("shape").value]||[]).find(r=>r.index===Number($("variant").value));if(!row||!profile())return;
 $("status").textContent="Loading tree…";
 try{const res=await fetch(row.path);if(!res.ok)throw Error(res.status);const data=await res.json();if(id!==request)return;model=data;const p=profile();
 $("status").textContent=p.status;$("evidence").textContent=p.features?.length?p.features.length+" observed source feature(s); "+p.biomes.length+" source biome(s). Not a replacement approval.":"No original feature-provider evidence in this build.";
 $("stats").textContent=row.dimensions.join(" × ")+" blocks · "+row.blocks.toLocaleString()+" voxels · "+row.tier.replaceAll("_"," ");
 rebuild();await materials();
 }catch(e){if(id===request)$("status").textContent="Unable to load variant: "+e.message;}
}
function rebuild(){if(!model||!renderer)return;renderer.mesh(model,$("leaves").checked&&profile()?.leaf!==null,$("snow").checked);draw();}
function draw(){if(frame)return;frame=requestAnimationFrame(()=>{frame=0;renderer?.draw(angle,elevation,Number($("zoom").value));});}
function cycle(delta){let s=$("variant");if(!s.options.length)return;s.selectedIndex=(s.selectedIndex+delta+s.options.length)%s.options.length;load();}
function chooseRandom(){
 const pick=randomTree(catalog,{profile:$("profile").value,shape:$("shape").value,variant:Number($("variant").value)});
 if(!pick)return;const p=pick.profile;
 $("mod").value=p.namespace;
 // Rebuild filters without intermediate fetches; reset biome and size to ALL.
 const list=catalog.profiles.filter(q=>q.namespace===p.namespace&&catalog.shapes[q.shape]?.length);
 options($("biome"),[["all","All profiles"],...[...new Set(list.flatMap(q=>q.biomes||[]))].sort().map(b=>[b,b])]);
 options($("profile"),list.map(q=>[q.id,q.log+" / "+(q.leaf||"unresolved")]));$("profile").value=p.id;$("shape").value=p.shape;
 const rows=catalog.shapes[p.shape];
 options($("tier"),[["all","All growth stages"],...[...new Set(rows.map(r=>r.tier))].map(t=>[t,t.replaceAll("_"," ")])]);
 options($("variant"),rows.map(r=>[r.index,String(r.index+1).padStart(3,"0")+" · "+r.tier.replaceAll("_"," ")]));$("variant").value=String(pick.variant.index);
 load();
}
$("mod").onchange=biomes;$("biome").onchange=profiles;$("profile").onchange=()=>{$("shape").value=profile().shape;tiers();};$("shape").onchange=tiers;$("tier").onchange=variants;$("variant").onchange=load;
$("prev").onclick=()=>cycle(-1);$("next").onclick=()=>cycle(1);$("random").onclick=chooseRandom;
for(const id of ["leaves","snow"])$(id).oninput=rebuild;$("zoom").oninput=draw;
$("textureDir").onchange=e=>{textureCount+=BlockTextures.addFiles(e.target.files);e.target.value="";materials();};
$("textureZip").onchange=async e=>{const fs=[...e.target.files];e.target.disabled=true;$("textureStatus").textContent="Reading local archives…";const errors=[];for(const f of fs){try{textureCount+=await BlockTextures.addArchive(f);}catch(err){errors.push(f.name+": "+err.message);}}e.target.value="";e.target.disabled=false;await materials();if(errors.length)$("textureStatus").textContent+=" Import errors: "+errors.join("; ");};
$("textureReset").onclick=()=>{BlockTextures.reset();textureCount=0;materials();};
$("fullscreen").onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await canvas.parentElement.requestFullscreen();}catch(e){$("status").textContent="Fullscreen unavailable: "+e.message;}};
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);};canvas.onpointermove=e=>{if(!drag)return;angle+=(e.clientX-drag[0])*.012;elevation=Math.max(-.45,Math.min(1.4,elevation+(e.clientY-drag[1])*.008));drag=[e.clientX,e.clientY];draw();};canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.onwheel=e=>{e.preventDefault();$("zoom").value=Math.max(.55,Math.min(5,Number($("zoom").value)*Math.exp(-e.deltaY*.001)));draw();};
canvas.onkeydown=e=>{if(["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"].includes(e.key)){e.preventDefault();angle+=(e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0)*.15;elevation=Math.max(-.45,Math.min(1.4,elevation+(e.key==="ArrowDown"?1:e.key==="ArrowUp"?-1:0)*.1));draw();}};
new ResizeObserver(draw).observe(canvas);
(async()=>{try{renderer=new VoxelRenderer(canvas);let res=await fetch("catalog.json");if(!res.ok)throw Error(res.status);catalog=await res.json();$("unpaired").textContent=(catalog.unpaired_leaves||[]).join(", ")||"None recorded";options($("shape"),Object.keys(catalog.shapes).map(x=>[x,x]));mods();$("random").disabled=false;}catch(e){$("status").textContent="Catalogue unavailable: "+e.message;}})();
