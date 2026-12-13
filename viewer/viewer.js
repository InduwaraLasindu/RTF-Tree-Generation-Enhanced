"use strict";
const $=id=>document.getElementById(id),canvas=$("view");
let catalog,model,renderer,angle=.72,elevation=.28,request=0,materialRequest=0,drag=null,frame=0,textureCount=0,activeTree=null,decorated=null,spinFrame=0,lastSpin=0;
let saved=[];try{const s=JSON.parse(localStorage.getItem("rtf.saved.v1")||"[]");if(Array.isArray(s))saved=s.filter(x=>x&&typeof x.profile==="string"&&typeof x.shape==="string"&&Number.isInteger(x.variant)).slice(0,100);}catch{}
function human(v){return String(v).split(":").pop().replaceAll("_"," ").replace(/\b\w/g,c=>c.toUpperCase());}
function message(v){$("notice").textContent=v;}
function same(a,b){return !!a&&!!b&&a.profile===b.profile&&a.shape===b.shape&&a.variant===b.variant&&(a.style||"natural")===(b.style||"natural")&&(a.biome||"all")===(b.biome||"all");}
function treeRef(){return {profile:$("profile").value,shape:$("shape").value,variant:Number($("variant").value),style:$("decorStyle").value,biome:$("biome").value};}
function linkFor(t){const u=new URL(location.href);u.hash=new URLSearchParams({profile:t.profile,shape:t.shape,variant:String(t.variant),style:t.style||"natural",biome:t.biome||"all"}).toString();return u.href;}
function download(blob,name){const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function fileStem(t){return (t.profile+"_"+t.shape+"_"+t.variant+"_"+(t.style||"natural")).replace(/[^a-zA-Z0-9_-]+/g,"_");}
function refreshSaved(){ $("savedCount").textContent=saved.length;$("savedList").replaceChildren(...saved.map(t=>{const b=document.createElement("button");b.textContent=t.title||t.profile+" · "+t.variant;b.onclick=()=>openTree(t);return b;}));let found=saved.some(t=>same(t,activeTree));$("saveTree").textContent=found?"★ Saved":"☆ Save";$("saveTree").setAttribute("aria-pressed",String(found));}
function enableTreeActions(on){for(const id of ["saveTree","shareTree","capture","exportTree","copyId"])$(id).disabled=!on;}
function showMeta(p,row,data){const name=human(p.log).replace(/ Log$| Wood$/,"");$("treeName").textContent=name+" · "+human(row.tier)+" "+String(row.index+1).padStart(3,"0");$("treeNamespace").textContent=p.namespace.replaceAll("_"," ").toUpperCase()+" / "+human($("shape").value).toUpperCase();$("materialInfo").replaceChildren(...[["Log",p.log],["Leaves",p.leaf||"Unresolved"],["Bark",p.wood||"Base log"],["Stripped log",p.stripped||"Unavailable"],["Alternate leaves",(p.alternate_leaves||[]).join(", ")||"None observed"],["Shape",$("shape").value],["Variant",String(row.index)],["Blocks",String(row.blocks)],["Source features",(p.features||[]).join(", ")||"None recorded"],["Biomes",(p.biomes||[]).join(", ")||"None recorded"],["Signature",row.signature||"Not recorded"]].flatMap(([k,v])=>{const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=k;dd.textContent=v;return [dt,dd];}));activeTree={...treeRef(),title:$("treeName").textContent};history.replaceState(null,"",linkFor(activeTree));enableTreeActions(true);refreshSaved();}
function emptySelection(){model=null;activeTree=null;request++;materialRequest++;renderer?.mesh({voxels:[]},false,false);draw();enableTreeActions(false);$("treeName").textContent="No matching trees";$("status").textContent="Change your search or filters.";for(const id of ["stats","evidence"])$(id).textContent="—";$("materialInfo").replaceChildren();refreshSaved();}
function options(el,items){el.replaceChildren(...items.map(([v,t])=>{const o=document.createElement("option");o.value=v;o.textContent=t;return o;}));}
function profile(){return catalog?.profiles.find(p=>p.id===$("profile").value);}
function mods(){options($("mod"),[...new Set(catalog.profiles.filter(p=>catalog.shapes[p.shape]?.length).map(p=>p.namespace))].map(x=>[x,x]));biomes();}
function biomes(){const list=catalog.profiles.filter(p=>p.namespace===$("mod").value);options($("biome"),[["all","All profiles"],...[...new Set(list.flatMap(p=>p.biomes||[]))].sort().map(b=>[b,b])]);profiles();}
function profiles(){
 const q=$("search").value.trim().toLowerCase(),old=$("profile").value;
 const list=catalog.profiles.filter(p=>p.namespace===$("mod").value&&catalog.shapes[p.shape]?.length&&($("biome").value==="all"||(p.biomes||[]).includes($("biome").value))&&(!q||[p.id,p.log,p.leaf||"",human(p.log),human(p.leaf||"")].join(" ").toLowerCase().includes(q)));
 options($("profile"),list.map(p=>[p.id,p.log+" / "+(p.leaf||"unresolved")]));
 $("matchCount").textContent=list.length+" profiles";if(list.some(p=>p.id===old))$("profile").value=old;
 const p=profile();if(!p){options($("tier"),[]);options($("variant"),[]);emptySelection();return;}$("shape").value=p.shape;tiers();
}
function tiers(){let rows=catalog.shapes[$("shape").value]||[];options($("tier"),[["all","All growth stages"],...[...new Set(rows.map(r=>r.tier))].map(t=>[t,t.replaceAll("_"," ")])]);variants();}
function variants(){let rows=(catalog.shapes[$("shape").value]||[]).filter(r=>$("tier").value==="all"||r.tier===$("tier").value);options($("variant"),rows.map(r=>[r.index,String(r.index+1).padStart(3,"0")+" · "+r.tier.replaceAll("_"," ")]));load();}
async function materials(){
 const id=++materialRequest,p=profile();if(!p||!renderer)return;
 try{const sources=await renderer.materials(p,()=>id===materialRequest);if(!sources||id!==materialRequest)return;
 const relevant=sources;
 $("textureStatus").textContent=(textureCount?textureCount+" texture files imported. ":"")+relevant.filter(Boolean).length+"/"+relevant.length+" current material faces use imported source artwork; remaining faces use original preview textures.";draw();
 }catch(e){$("textureStatus").textContent="Texture error: "+e.message;}
}
async function load(){
 let id=++request,row=(catalog.shapes[$("shape").value]||[]).find(r=>r.index===Number($("variant").value));if(!row||!profile())return;
 $("status").textContent="Loading tree…";enableTreeActions(false);materialRequest++;
 try{const res=await fetch(row.path);if(!res.ok)throw Error(res.status);const data=await res.json();if(id!==request)return;model=data;const p=profile();
 $("status").textContent=p.status;$("evidence").textContent=p.features?.length?p.features.length+" observed source feature(s); "+p.biomes.length+" source biome(s). Not a replacement approval.":"No original feature-provider evidence in this build.";
 $("stats").textContent=row.dimensions.join(" × ")+" blocks · "+row.blocks.toLocaleString()+" voxels · "+row.tier.replaceAll("_"," ");
 showMeta(p,row,data);rebuild();await materials();
 }catch(e){if(id===request){$("status").textContent="Unable to load variant: "+e.message;enableTreeActions(false);}}
}
function rebuild(){if(!model||!renderer||!profile())return;const p=profile();decorated=decorateModel(model,$("decorStyle").value,p,$("biome").value);renderer.mesh(decorated,$("leaves").checked&&p.leaf!==null,$("snow").checked,$("vines").checked);
 const c=decorated.roleCounts||{};$("accentInfo").textContent=decorated.style+": "+(c[5]||0)+" bark · "+(c[6]||0)+" stripped · "+(c[7]||0)+" alternate foliage · "+(c[8]||0)+" vines · "+(c[9]||0)+" moss · "+(c[10]||0)+" mushrooms · "+(c[11]||0)+" snow layers.";
 $("builderInfo").textContent=decorated.style==="builder"?((c[12]||0)+" fences · "+(c[13]||0)+" trapdoors · "+(c[14]||0)+" panes · "+(c[15]||0)+" slabs · "+(c[16]||0)+" stairs · "+(c[17]||0)+" knots · "+(c[18]||0)+" gates. Max 24 detail blocks; unavailable mod materials omitted."):"Builder showcase can be selected manually; uncommon in Random Tree.";
 if(activeTree){activeTree={...activeTree,style:$("decorStyle").value,biome:$("biome").value};history.replaceState(null,"",linkFor(activeTree));refreshSaved();}draw();}
function draw(){if(frame)return;frame=requestAnimationFrame(()=>{frame=0;renderer?.draw(angle,elevation,Number($("zoom").value));});}
function cycle(delta){let s=$("variant");if(!s.options.length)return;s.selectedIndex=(s.selectedIndex+delta+s.options.length)%s.options.length;load();}
function openTree(t){
 const p=catalog.profiles.find(v=>v.id===t.profile),rows=catalog.shapes[t.shape];
 if(!p||!rows?.some(r=>r.index===t.variant)){message("This saved tree is not available in the current catalogue.");return false;}
 $("search").value="";$("mod").value=p.namespace;
 const list=catalog.profiles.filter(q=>q.namespace===p.namespace&&catalog.shapes[q.shape]?.length);
 options($("biome"),[["all","All profiles"],...[...new Set(list.flatMap(q=>q.biomes||[]))].sort().map(b=>[b,b])]);
 options($("profile"),list.map(q=>[q.id,q.log+" / "+(q.leaf||"unresolved")]));$("profile").value=p.id;$("matchCount").textContent=list.length+" profiles";$("shape").value=t.shape;
 options($("tier"),[["all","All growth stages"],...[...new Set(rows.map(r=>r.tier))].map(v=>[v,v.replaceAll("_"," ")])]);
 options($("variant"),rows.map(r=>[r.index,String(r.index+1).padStart(3,"0")+" · "+r.tier.replaceAll("_"," ")]));$("variant").value=String(t.variant);$("decorStyle").value=catalog.decoration_styles?.includes(t.style)?t.style:"natural";if(t.biome&&[...$("biome").options].some(o=>o.value===t.biome))$("biome").value=t.biome;load();return true;
}
function chooseRandom(){if(!catalog)return;const pick=randomTree(catalog,treeRef());if(pick){openTree({profile:pick.profile.id,shape:pick.profile.shape,variant:pick.variant.index,style:randomStyle(catalog,pick.variant)});}}
function restoreHash(){const q=new URLSearchParams(location.hash.slice(1)),t={profile:q.get("profile"),shape:q.get("shape"),variant:Number(q.get("variant")),style:q.get("style")||"natural",biome:q.get("biome")||"all"};return t.profile&&t.shape&&q.has("variant")&&Number.isInteger(t.variant)&&openTree(t);}
function resetCamera(){angle=.72;elevation=.28;$("zoom").value=1;draw();}
function spinTick(t){if(!$("spin").checked){spinFrame=0;lastSpin=0;return;}if(lastSpin)angle+=Math.min(t-lastSpin,80)*.0004;lastSpin=t;draw();spinFrame=requestAnimationFrame(spinTick);}
$("mod").onchange=biomes;$("biome").onchange=profiles;$("profile").onchange=()=>{$("shape").value=profile().shape;tiers();};$("shape").onchange=tiers;$("tier").onchange=variants;$("variant").onchange=load;
$("search").oninput=()=>{if(catalog)profiles();};$("resetFilters").onclick=()=>{if(!catalog)return;$("search").value="";mods();};
$("saveTree").onclick=()=>{if(!activeTree)return;const idx=saved.findIndex(t=>same(t,activeTree));if(idx>=0)saved.splice(idx,1);else saved.unshift({...activeTree});saved=saved.slice(0,100);try{localStorage.setItem("rtf.saved.v1",JSON.stringify(saved));message(idx>=0?"Tree removed from saved collection.":"Tree saved on this device.");}catch{message("Saved for this session; browser storage unavailable.");}refreshSaved();};
async function copyText(value){try{await navigator.clipboard.writeText(value);message("Copied to clipboard.");}catch{message(value);}}
$("shareTree").onclick=()=>{if(activeTree)copyText(linkFor(activeTree));};$("copyId").onclick=()=>{if(activeTree)copyText(activeTree.profile+"/"+activeTree.shape+"/"+activeTree.variant+"/"+activeTree.style);};
$("exportTree").onclick=()=>{if(activeTree&&model){const p=profile();download(new Blob([JSON.stringify({schema:2,selection:activeTree,material:p,geometry:decorated,blocks:resolveBlocks(decorated,p),status:"Offline preview states; runtime registry validation required"},null,2)],{type:"application/json"}),fileStem(activeTree)+".json");}};
$("capture").onclick=()=>{if(!activeTree||!renderer)return;renderer.draw(angle,elevation,Number($("zoom").value));canvas.toBlob(b=>{if(b)download(b,fileStem(activeTree)+".png");else message("PNG export unavailable.");},"image/png");};
$("resetCamera").onclick=resetCamera;$("spin").onchange=()=>{if($("spin").checked&&!spinFrame){lastSpin=0;spinFrame=requestAnimationFrame(spinTick);}};
$("prev").onclick=()=>cycle(-1);$("next").onclick=()=>cycle(1);$("random").onclick=chooseRandom;
for(const id of ["leaves","snow","vines","decorStyle"])$(id).oninput=rebuild;$("zoom").oninput=draw;
$("textureDir").onchange=e=>{textureCount+=BlockTextures.addFiles(e.target.files);e.target.value="";materials();};
$("textureZip").onchange=async e=>{const fs=[...e.target.files];e.target.disabled=true;$("textureStatus").textContent="Reading local archives…";const errors=[];for(const f of fs){try{textureCount+=await BlockTextures.addArchive(f);}catch(err){errors.push(f.name+": "+err.message);}}e.target.value="";e.target.disabled=false;await materials();if(errors.length)$("textureStatus").textContent+=" Import errors: "+errors.join("; ");};
$("textureReset").onclick=()=>{BlockTextures.reset();textureCount=0;materials();};
$("fullscreen").onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await canvas.parentElement.requestFullscreen();}catch(e){$("status").textContent="Fullscreen unavailable: "+e.message;}};
const pointers=new Map();let pinch=0;
const distance=()=>{const [a,b]=[...pointers.values()];return a&&b?Math.hypot(a[0]-b[0],a[1]-b[1]):0;};
canvas.onpointerdown=e=>{pointers.set(e.pointerId,[e.clientX,e.clientY]);canvas.setPointerCapture(e.pointerId);pinch=distance();};
canvas.onpointermove=e=>{const prev=pointers.get(e.pointerId);if(!prev)return;pointers.set(e.pointerId,[e.clientX,e.clientY]);if(pointers.size>=2){const d=distance();if(pinch>0)$("zoom").value=Math.max(.55,Math.min(5,Number($("zoom").value)*d/pinch));pinch=d;}else{angle+=(e.clientX-prev[0])*.012;elevation=Math.max(-.45,Math.min(1.4,elevation+(e.clientY-prev[1])*.008));}draw();};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{pointers.delete(e.pointerId);pinch=distance();};
canvas.onwheel=e=>{e.preventDefault();$("zoom").value=Math.max(.55,Math.min(5,Number($("zoom").value)*Math.exp(-e.deltaY*.001)));draw();};
canvas.onkeydown=e=>{if(["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"].includes(e.key)){e.preventDefault();angle+=(e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0)*.15;elevation=Math.max(-.45,Math.min(1.4,elevation+(e.key==="ArrowDown"?1:e.key==="ArrowUp"?-1:0)*.1));draw();}};
new ResizeObserver(draw).observe(canvas);
(async()=>{try{renderer=new VoxelRenderer(canvas);let res=await fetch("catalog.json");if(!res.ok)throw Error(res.status);catalog=await res.json();$("unpaired").textContent=(catalog.unpaired_leaves||[]).join(", ")||"None recorded";options($("shape"),Object.keys(catalog.shapes).map(x=>[x,human(x)]));$("shapeCount").textContent=Object.values(catalog.shapes).reduce((n,r)=>n+r.length,0).toLocaleString();$("profileCount").textContent=catalog.profiles.length.toLocaleString();$("modCount").textContent=new Set(catalog.profiles.map(p=>p.namespace)).size;const initialHash=location.hash;mods();if(initialHash){history.replaceState(null,"",initialHash);restoreHash();}refreshSaved();$("random").disabled=false;window.addEventListener("hashchange",restoreHash);}catch(e){$("status").textContent="Catalogue unavailable: "+e.message;}})();
