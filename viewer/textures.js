"use strict";
// Original generated pixel-art fallback. No Mojang or mod artwork redistributed.
// User assets stay in this browser session; no upload or external network calls.
const BlockTextures=(()=>{
 const assets=new Map(),cache=new Map(),size=32;
 let revision=0;
 const hash=s=>{let n=2166136261;for(let i=0;i<s.length;i++)n=Math.imul(n^s.charCodeAt(i),16777619);return n>>>0;};
 const rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
 const names=id=>{const [ns,name]=id.split(":");return[ns,name];};
 function colors(id){
  let n=id.toLowerCase(),b=[119,84,53],l=[75,132,53];
  if(/birch|aspen/.test(n))b=[192,184,159];if(/dark_oak|spruce|fir|ebony|blackwood/.test(n))b=[75,53,40];
  if(/redwood|mahogany/.test(n))b=[137,73,43];if(/acacia|palm|mangrove/.test(n))b=[119,112,96];
  if(/cherry|sakura/.test(n))b=[100,67,62];
  if(/cherry|sakura|pink|flowering_azalea/.test(n))l=[210,127,163];
  else if(/red_|orange_|yellow_|golden/.test(n))l=/red_/.test(n)?[185,61,36]:/orange_/.test(n)?[208,112,31]:[205,174,41];
  else if(/blue_|indigo/.test(n))l=[72,111,177];else if(/spruce|fir|pine|redwood/.test(n))l=[46,108,75];
  else if(/pale_oak/.test(n))l=[111,121,108];
  return{b,l};
 }
 function art(id,kind){
  const c=document.createElement("canvas");c.width=c.height=size;const ctx=c.getContext("2d"),im=ctx.createImageData(size,size),r=rng(hash(id+kind)),{b,l}=colors(id);
  const streak=Array.from({length:size},()=>r()), leafGrid=Array.from({length:64},()=>r());
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
   const i=(y*size+x)*4;let rgb=b,t=0,a=255;
   if(kind==="pane"){rgb=/light_blue/.test(id)?[154,210,222]:/pink/.test(id)?[211,142,167]:[118,158,94];a=(x<2||x>29||y<2||y>29||Math.abs(x+y-32)<2)?255:0;t=(r()-.5)*12;
   }else if(kind==="vine"){
    rgb=[77,121,46];const stem=Math.abs(x-(15+Math.round(4*Math.sin(y*.35))))<2;const blade=(y%8<4&&Math.abs(x-16)<9&&r()>.30);a=stem||blade?255:0;t=(r()-.5)*40;
   }else if(kind==="moss"){rgb=[87,120,43];t=(r()-.5)*45;}
   else if(kind==="mushroom"){rgb=y<15?[147,104,63]:[183,162,124];a=(y<15&&Math.abs(x-16)<12-y*.15)||(y>=15&&Math.abs(x-16)<3)?255:0;t=(r()-.5)*24;}
   else if(kind==="leaf"){
    const gx=x>>2,gy=y>>2,v=leafGrid[gy*8+gx],vein=(x%4===1||y%4===1)?6:-5;
    rgb=l;t=(v-.5)*49+(r()-.5)*25+vein;if(v<.18&&r()<.66)a=0;
   }else if(kind==="end"){
    rgb=b.map((v,k)=>v+(k===0?37:26));const d=Math.max(Math.abs(x-15.5),Math.abs(y-15.5));
    t=d>13?-38:Math.floor(d/2.4)%2===0?14:-12;t+=(r()-.5)*14;
   }else if(kind==="snow"){rgb=[231,240,245];t=(r()-.5)*13;}
   else {if(id.includes(":stripped_"))rgb=b.map(v=>Math.min(240,v+45));const ridge=streak[(x+Math.floor(1.8*Math.sin(y*.23+x*.11))+32)%32];t=(ridge-.5)*70+(r()-.5)*15;
    if(/birch|aspen/.test(id)&&((y%11<2&&x%13<7)||(y%17===4&&x%19<8)))t-=100;}
   for(let k=0;k<3;k++)im.data[i+k]=Math.max(0,Math.min(255,rgb[k]+t));im.data[i+3]=a;
  }
  ctx.putImageData(im,0,0);return c;
 }
 function paths(id,kind){
  const [ns,name]=names(id),root="assets/"+ns+"/textures/block/";
  if(kind==="pane")return[root+name.replace(/_pane$/,"")+".png",root+name+"_top.png"];
  if(kind==="builder"){const stem=name.replace(/_(fence_gate|fence|stairs|slab|button)$/,"");return[root+name+".png",root+stem+"_planks.png"];}
  if(kind==="snow")return[root+"snow.png"];
  if(kind==="moss")return[root+"moss_block.png",root+"moss_carpet.png"];
  if(kind==="end")return[root+name+"_top.png",root+name+"_end.png",root+name+".png"];
  return[root+name+".png",root+name+"_side.png"];
 }
 async function tile(id,kind){
  if(!id)id="minecraft:oak_leaves";let key=revision+":"+id+":"+kind;
  if(cache.has(key))return cache.get(key);
  const work=(async()=>{
   for(const path of paths(id,kind)){
    const file=assets.get(path);if(!file)continue;
    try{const image=await createImageBitmap(typeof file==="function"?await file():file);
     const c=document.createElement("canvas");c.width=c.height=size;
     const ctx=c.getContext("2d");ctx.imageSmoothingEnabled=false;
     // Animated vertical strips use first square frame. Preserve nearest-neighbour pixel art.
     const h=image.height>=image.width?image.width:image.height;
     ctx.drawImage(image,0,0,image.width,h,0,0,size,size);image.close();
     // Vanilla tint-index foliage is grayscale. Apply a representative preview biome tint only.
     if((kind==="leaf"||kind==="vine")&&id.startsWith("minecraft:")&&!/cherry|azalea|pale_oak/.test(id)){
      const im=ctx.getImageData(0,0,size,size),{l}=colors(id);let gray=0,opaque=0;
      for(let i=0;i<im.data.length;i+=4)if(im.data[i+3]){opaque++;if(Math.max(...im.data.slice(i,i+3))-Math.min(...im.data.slice(i,i+3))<12)gray++;}
      if(opaque&&gray/opaque>.85){for(let i=0;i<im.data.length;i+=4)for(let k=0;k<3;k++)im.data[i+k]=Math.round(im.data[i+k]*Math.min(1,l[k]/120));ctx.putImageData(im,0,0);}
     }
     return{canvas:c,source:path};
    }catch(e){console.warn("Could not decode texture",path,e);}
   }
   return{canvas:art(id,kind),source:null};
  })();cache.set(key,work);return work;
 }
 function validPath(path){return path.match(/(?:^|\/)(assets\/[a-z0-9_.-]+\/textures\/block\/[a-z0-9_./-]+\.png)$/i)?.[1];}
 function addFiles(files){let n=0;for(const f of files){const p=validPath(f.webkitRelativePath||f.name);if(p){assets.set(p,f);n++;}}revision++;cache.clear();return n;}
 // ZIP/JAR central directory, no third-party scripts. Lazy extraction of PNGs only.
 async function addArchive(file){
  const bytes=await file.arrayBuffer(),v=new DataView(bytes),end=bytes.byteLength;
  let e=-1;for(let i=end-22;i>=Math.max(0,end-65557);i--)if(v.getUint32(i,true)===0x06054b50&&i+22+v.getUint16(i+20,true)===end){e=i;break;}
  if(e<0)throw Error("Not a standard ZIP/JAR archive");
  const total=v.getUint16(e+10,true);let pos=v.getUint32(e+16,true),count=0;
  if(total===65535||pos===4294967295)throw Error("ZIP64 archives are not supported; extract the assets folder instead.");
  const decoder=new TextDecoder();
  for(let i=0;i<total;i++){
   if(pos+46>end||v.getUint32(pos,true)!==0x02014b50)throw Error("Invalid ZIP directory");
   const flags=v.getUint16(pos+8,true),method=v.getUint16(pos+10,true),compressed=v.getUint32(pos+20,true),length=v.getUint32(pos+24,true),nl=v.getUint16(pos+28,true),xl=v.getUint16(pos+30,true),cl=v.getUint16(pos+32,true),local=v.getUint32(pos+42,true);
   if(pos+46+nl+xl+cl>end)throw Error("Invalid ZIP entry");
   const name=validPath(decoder.decode(new Uint8Array(bytes,pos+46,nl)));pos+=46+nl+xl+cl;
   if(!name||flags&1||![0,8].includes(method)||length>4*1024*1024||compressed>4*1024*1024)continue;
   if(local+30>end||v.getUint32(local,true)!==0x04034b50)continue;
   const start=local+30+v.getUint16(local+26,true)+v.getUint16(local+28,true);if(start+compressed>end)continue;
   assets.set(name,async()=>{
    let raw=new Blob([bytes.slice(start,start+compressed)]);
    if(method===0)return new Blob([raw],{type:"image/png"});
    const stream=raw.stream().pipeThrough(new DecompressionStream("deflate-raw"));
    const reader=stream.getReader(),chunks=[];let actual=0;
    while(true){const {done,value}=await reader.read();if(done)break;actual+=value.length;if(actual>length||actual>4*1024*1024){await reader.cancel();throw Error("Invalid PNG entry size");}chunks.push(value);}
    if(actual!==length)throw Error("ZIP entry size mismatch");return new Blob(chunks,{type:"image/png"});
   });count++;
  }
  revision++;cache.clear();return count;
 }
 function reset(){assets.clear();cache.clear();revision++;}
 return{tile,addFiles,addArchive,reset};
})();
