"use strict";
// Real depth-buffered WebGL2 cube mesh, no raster screenshot or remote engine.
class VoxelRenderer {
 constructor(canvas){
  this.canvas=canvas;const gl=this.gl=canvas.getContext("webgl2",{antialias:true,alpha:true,premultipliedAlpha:false});
  if(!gl)throw Error("WebGL 2 unavailable; enable hardware acceleration or use a current browser.");
  const shader=(type,source)=>{const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;};
  const program=this.program=gl.createProgram();
  gl.attachShader(program,shader(gl.VERTEX_SHADER,
  "#version 300 es\nin vec3 aPos;in vec2 aUV;in float aLight;uniform mat4 uMatrix;out vec2 vUV;out float vLight;void main(){gl_Position=uMatrix*vec4(aPos,1.0);vUV=aUV;vLight=aLight;}"));
  gl.attachShader(program,shader(gl.FRAGMENT_SHADER,
  "#version 300 es\nprecision highp float;in vec2 vUV;in float vLight;uniform sampler2D uAtlas;out vec4 color;void main(){vec4 t=texture(uAtlas,vUV);if(t.a<0.48)discard;color=vec4(t.rgb*vLight,1.0);}"));
  gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);this.matrix=gl.getUniformLocation(program,"uMatrix");
  this.buffer=gl.createBuffer();this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);
  for(const [name,n,offset] of [["aPos",3,0],["aUV",2,12],["aLight",1,20]]){const loc=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,n,gl.FLOAT,false,24,offset);}
  this.texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.texture);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);this.count=0;this.center=[0,0,0];this.span=1;
 }
 async materials(profile, stillCurrent=()=>true){
  const tiles=await Promise.all([BlockTextures.tile(profile.log,"side"),BlockTextures.tile(profile.log,"end"),BlockTextures.tile(profile.leaf,"leaf"),BlockTextures.tile("minecraft:snow","snow"),BlockTextures.tile(profile.wood||profile.log,"side"),BlockTextures.tile(profile.stripped||profile.log,"side"),BlockTextures.tile(profile.stripped||profile.log,"end"),BlockTextures.tile(profile.alternate_leaves?.[0]||profile.leaf,"leaf"),BlockTextures.tile("minecraft:vine","vine"),BlockTextures.tile("minecraft:moss_carpet","moss"),BlockTextures.tile("minecraft:brown_mushroom","mushroom"),...["fence","trapdoor","pane","slab","stairs","button","fence_gate"].map(k=>BlockTextures.tile(profile.builder_materials?.[k]||profile.log,k==="pane"?"pane":"builder"))]);
  if(!stillCurrent())return null;
  const atlas=document.createElement("canvas");atlas.width=512;atlas.height=256;const c=atlas.getContext("2d");c.imageSmoothingEnabled=false;
  // 64x64 tiles padded by repeating edge pixels, to prevent mipmap atlas seams.
  for(let i=0;i<tiles.length;i++){let x=(i%8)*64,y=Math.floor(i/8)*64,t=tiles[i].canvas;c.drawImage(t,x+16,y+16,32,32);
   c.drawImage(t,0,0,1,32,x,y+16,16,32);c.drawImage(t,31,0,1,32,x+48,y+16,16,32);
   c.drawImage(t,0,0,32,1,x+16,y,32,16);c.drawImage(t,0,31,32,1,x+16,y+48,32,16);
   for(const [sx,sy,dx,dy] of [[0,0,0,0],[31,0,48,0],[0,31,0,48],[31,31,48,48]])c.drawImage(t,sx,sy,1,1,x+dx,y+dy,16,16);
  }
  const gl=this.gl;gl.bindTexture(gl.TEXTURE_2D,this.texture);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,atlas);gl.generateMipmap(gl.TEXTURE_2D);
  return tiles.map(t=>t.source);
 }
 mesh(model,showLeaves,snow,showAccents=true){
  const vox=new Map(),key=(x,y,z)=>x+","+y+","+z,v=model.voxels;
  const leaf=r=>r===3||r===7,solid=r=>r<=2||r===5||r===6;
  for(let i=0;i<v.length;i+=5){let [x,y,z,role,data]=v.slice(i,i+5);if(leaf(role)&&!showLeaves||role>=8&&!showAccents)continue;vox.set(key(x,y,z),[x,y,z,role,data]);}
  if(snow)for(const [x,y,z,r] of [...vox.values()])if((solid(r)||leaf(r))&&!vox.has(key(x,y+1,z)))vox.set(key(x,y+1,z),[x,y+1,z,4,1]);
  if(!vox.size){this.count=0;return;}
  const dirs=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
  const corners=[[[1,0,0],[1,1,0],[1,1,1],[1,0,1]],[[0,0,1],[0,1,1],[0,1,0],[0,0,0]],[[0,1,0],[0,1,1],[1,1,1],[1,1,0]],[[0,0,1],[0,0,0],[1,0,0],[1,0,1]],[[1,0,1],[1,1,1],[0,1,1],[0,0,1]],[[0,0,0],[0,1,0],[1,1,0],[1,0,0]]];
  const out=[],lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
  function quad(x,y,z,points,tile,light,rotate=false){
   const u0=((tile%8)*64+16+.5)/512,v0=(Math.floor(tile/8)*64+16+.5)/256,du=31/512,dv=31/256;
   for(const j of [0,1,2,0,2,3]){const p=points[j];let u=j>=2?1:0,w=j===1||j===2?0:1;if(rotate){let old=u;u=w;w=1-old;}out.push(x+p[0],y+p[1],z+p[2],u0+u*du,v0+w*dv,light);}
  }
  function box(x,y,z,a,b,tile){
   for(let f=0;f<6;f++)quad(x,y,z,corners[f].map(p=>p.map((n,i)=>a[i]+n*(b[i]-a[i]))),tile,[.81,.70,1,.52,.89,.74][f]);
  }
  const horizontal=[[1,0,0],[-1,0,0],[0,0,1],[0,0,-1]];
  for(const [x,y,z,role,data] of vox.values()){
   [x,y,z].forEach((n,k)=>{lo[k]=Math.min(lo[k],n);hi[k]=Math.max(hi[k],n+1);});
   if(role>=12){
    const tile=role-1;
    if(role===12||role===14){
     const pane=role===14,w=pane?1/16:2/16;
     box(x,y,z,[.5-w,0,.5-w],[.5+w,1,.5+w],tile);
     const mask=pane&&data===0?15:data;
     for(let f=0;f<4;f++)if(mask&(1<<f)){
      const d=horizontal[f],a=[.5-w,0,.5-w],b=[.5+w,1,.5+w];
      const ax=d[0]?0:2;if(d[ax]>0)b[ax]=1;else a[ax]=0;
      if(pane)box(x,y,z,a,b,tile);else for(const h of [.375,.75]){a[1]=h;b[1]=h+.1875;box(x,y,z,a,b,tile);}
     }
    }else if(role===13||role===17){
     const d=horizontal[data],a=role===13?[0,0,0]:[.3125,.375,.3125],b=role===13?[1,1,1]:[.6875,.625,.6875],ax=d[0]?0:2,w=role===13?3/16:2/16;
     if(d[ax]>0){a[ax]=1-w;b[ax]=1;}else{a[ax]=0;b[ax]=w;}box(x,y,z,a,b,tile);
    }else if(role===15)box(x,y,z,[0,data?.5:0,0],[1,data?1:.5,1],tile);
    else if(role===16){box(x,y,z,[0,0,0],[1,.5,1],tile);const d=horizontal[data],a=[0,.5,0],b=[1,1,1],ax=d[0]?0:2;if(d[ax]>0)a[ax]=.5;else b[ax]=.5;box(x,y,z,a,b,tile);}
    else if(role===18){const ax=data<2?2:0,a=[.375,.375,.375],b=[.625,.5625,.625];a[ax]=0;b[ax]=1;box(x,y,z,a,b,tile);a[1]=.75;b[1]=.9375;box(x,y,z,a,b,tile);}
    continue;
   }
   if(role===8){const f=data,pts=corners[f].map(p=>p.map((v,k)=>v-dirs[f][k]*.012));quad(x,y,z,pts,8,.89);continue;}
   if(role===10){quad(x,y,z,[[.12,0,.12],[.12,.8,.12],[.88,.8,.88],[.88,0,.88]],10,.92);quad(x,y,z,[[.88,0,.12],[.88,.8,.12],[.12,.8,.88],[.12,0,.88]],10,.83);continue;}
   const thin=role===4||role===9||role===11,height=role===9?1/16:thin?Math.max(1,data||1)/8:1;
   for(let f=0;f<6;f++){
    const [dx,dy,dz]=dirs[f],neighbor=vox.get(key(x+dx,y+dy,z+dz));
    if(neighbor&&solid(neighbor[3])&&!(thin&&f!==3))continue;
    const axis=Math.floor(f/2),logAxis=role<=2?role:data;
    const tile=role===4||role===11?3:role===9?9:role===3?2:role===7?7:role===5?4:role===6?(axis===logAxis?6:5):axis===role?1:0;
    const light=[.81,.70,1,.52,.89,.74][f]*(.91+((Math.imul(x,73856093)^Math.imul(y,19349663)^Math.imul(z,83492791))>>>0)%12/100);
    quad(x,y,z,corners[f].map(([a,b,c])=>[a,b*height,c]),tile,light,[0,4,5].includes(tile)&&logAxis!==1&&(axis===1||logAxis===2));
   }
  }
  this.center=lo.map((n,k)=>(n+hi[k])/2);this.span=Math.max(...hi.map((n,k)=>n-lo[k]),1);
  const gl=this.gl;gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(out),gl.STATIC_DRAW);this.count=out.length/6;
 }
 draw(angle,elev,zoom){
  const c=this.canvas,gl=this.gl,W=c.clientWidth,H=c.clientHeight;if(!W||!H)return;
  const d=Math.min(3,window.devicePixelRatio||1,Math.sqrt(8e6/(W*H)));
  const w=Math.round(W*d),h=Math.round(H*d);if(c.width!==w||c.height!==h){c.width=w;c.height=h;}
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(!this.count)return;
  let ca=Math.cos(angle),sa=Math.sin(angle),ce=Math.cos(elev),se=Math.sin(elev);
  const radius=this.span*.87/zoom,aspect=W/H,sx=1/(radius*Math.max(1,aspect)),sy=1/(radius*Math.max(1,1/aspect)),sz=1/(this.span*3);
  const x=[ca,0,-sa],y=[-sa*se,ce,-ca*se],z=[-sa*ce,-se,-ca*ce];
  const dot=(a,b)=>a.reduce((s,n,i)=>s+n*b[i],0),q=this.center;
  const m=new Float32Array([x[0]*sx,y[0]*sy,z[0]*sz,0,x[1]*sx,y[1]*sy,z[1]*sz,0,x[2]*sx,y[2]*sy,z[2]*sz,0,-dot(x,q)*sx,-dot(y,q)*sy,-dot(z,q)*sz,1]);
  gl.useProgram(this.program);gl.bindVertexArray(this.vao);gl.bindTexture(gl.TEXTURE_2D,this.texture);gl.uniformMatrix4fv(this.matrix,false,m);gl.drawArrays(gl.TRIANGLES,0,this.count);
 }
}
