"use strict";
(async()=>{
 const res=await Promise.all([fetch("catalog.json"),fetch("showcase.json")]);if(res.some(r=>!r.ok))throw Error("Showcase assets unavailable");
 const [catalog,samples]=await Promise.all(res.map(r=>r.json()));
 const canvas=document.getElementById("render"),renderer=new VoxelRenderer(canvas),grid=document.getElementById("specimens");
 document.getElementById("hero-count").textContent=Object.values(catalog.shapes).reduce((a,b)=>a+b.length,0).toLocaleString("en-US")+" geometries";
 for(const s of samples){
  const p=catalog.profiles.find(p=>p.id===s.profile),row=catalog.shapes[s.shape]?.find(r=>r.index===s.index);
  if(!p||!row)throw Error("Missing showcase sample "+s.slug);
  const r=await fetch(row.path);if(!r.ok)throw Error("Missing geometry "+row.path);
  const model=decorateModel(await r.json(),s.style,p,"all");
  await renderer.materials(p);renderer.mesh(model,true,false,true);renderer.draw(.8,.25,1.32);
  const gl=renderer.gl,pixel=new Uint8Array(canvas.width*canvas.height*4);gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
  let visible=0;for(let i=3;i<pixel.length;i+=4)if(pixel[i])visible++;
  if(visible<1000)throw Error("Blank showcase render "+s.slug);
  const png=canvas.toDataURL("image/png"),img=document.createElement("img");img.src=png;img.alt=s.name;await img.decode();
  const card=document.createElement("article");card.className="specimen";card.id="sample-"+s.slug;
  const num=document.createElement("small");num.className="number";num.textContent=s.tag;
  const meta=document.createElement("div");meta.className="meta";const title=document.createElement("h3");title.textContent=s.name;
  const count=document.createElement("small");count.className="count";count.textContent=model.count.toLocaleString("en-US")+" blocks";
  const detail=document.createElement("small");detail.textContent=p.namespace.replaceAll("_"," ").toUpperCase()+" · "+s.style.toUpperCase();
  meta.append(title,count,detail);card.append(img,num,meta);grid.append(card);
  const hero=document.getElementById("hero-"+s.slug);if(hero){hero.src=png;await hero.decode();}
 }
 document.body.dataset.ready="true";
})().catch(e=>{document.body.dataset.error=e.message;console.error(e);});
