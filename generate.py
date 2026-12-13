#!/usr/bin/env python3
"""Deterministic sparse Java structure NBT generator (stdlib only).
Ported from the development batch. Generated geometry is a build artifact.
"""
import argparse, csv, gzip, hashlib, io, json, math, random, re, struct, zipfile
from collections import deque, Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NS='rtf_treepack'
TIERS=[('bush',10,(2,4)),('young',15,(4,7)),('small',20,(7,11)),('medium',25,(11,17)),('large',15,(17,24)),('old_growth',8,(23,34)),('deadfall',5,(7,18)),('rare',2,(18,27))]
FAMILIES={'oak':'round','birch':'slender','spruce':'conifer','jungle':'tropical','acacia':'savanna','dark_oak':'wide','mangrove':'mangrove','cherry':'blossom','pale_oak':'wide'}
MOD_HINTS={'willow':'willow','redwood':'redwood','fir':'conifer','pine':'conifer','cedar':'conifer','cypress':'conifer','larch':'conifer','sugi':'conifer','araucaria':'conifer','aspen':'slender','birch':'slender','palm':'palm','coconut':'palm','baobab':'baobab','acacia':'savanna','ghaf':'savanna','olive':'savanna','palo_verde':'savanna','saxaul':'savanna','joshua':'savanna','mahogany':'tropical','eucalyptus':'tropical','kapok':'tropical','jacaranda':'blossom','wisteria':'willow','cherry':'blossom','maple':'round','blackwood':'wide','umbran':'wide','dead':'dead','hellbark':'dead'}
D=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def neighbors(p):
 x,y,z=p; return [(x+a,y+b,z+c) for a,b,c in D]
def state(name,**props):return (name,tuple(sorted(props.items())))
def seed_for(*v):return int.from_bytes(hashlib.sha256(':'.join(map(str,v)).encode()).digest()[:8],'big')
def line(a,b):
 p=list(a); out=[tuple(p)]; steps=[abs(b[i]-a[i]) for i in range(3)]; done=[0]*3
 while tuple(p)!=b:
  k=min((i for i in range(3) if done[i]<steps[i]),key=lambda i:(done[i]+.5)/steps[i]);p[k]+=1 if b[k]>a[k] else -1;done[k]+=1;out.append(tuple(p))
 return out
class Tree:
 def __init__(self,log,leaf,r,shape): self.b={};self.wood=set();self.leafset=set();self.log=log;self.leaf=leaf;self.r=r;self.shape=shape
 def wood_at(self,p,axis='y'):
  if p[1]<0 or abs(p[0])>15 or abs(p[2])>15:return
  self.b[p]=state(self.log,axis=axis);self.wood.add(p);self.leafset.discard(p)
 def limb(self,a,b,rad=0):
  path=line(a,b)
  for i,p in enumerate(path):
   prev=path[max(0,i-1)];nxt=path[min(len(path)-1,i+1)];axis='xyz'[max(range(3),key=lambda k:abs(nxt[k]-prev[k]))] if prev!=nxt else 'y';self.wood_at(p,axis)
   if rad:
    for dx in range(-rad,rad+1):
     for dz in range(-rad,rad+1):
      if dx*dx+dz*dz<=rad*rad:self.wood_at((p[0]+dx,p[1],p[2]+dz),axis)
 def foliage(self,c,rx,ry,rz,density=.90):
  if not self.leaf:return
  x,y,z=c;r=self.r
  for dx in range(-math.ceil(rx),math.ceil(rx)+1):
   for dy in range(-math.ceil(ry),math.ceil(ry)+1):
    for dz in range(-math.ceil(rz),math.ceil(rz)+1):
     p=(x+dx,y+dy,z+dz)
     if p in self.wood or p[1]<1 or abs(p[0])>15 or abs(p[2])>15:continue
     q=(dx/rx)**2+(dy/ry)**2+(dz/rz)**2
     if q<=.68 or (q<=1.12 and r.random()<density*(1.1-q/2)):
      self.leafset.add(p)
 def finish(self,snow=False,vines=False,lantern=False):
  dist={p:0 for p in self.wood};q=deque(sorted(self.wood))
  while q:
   p=q.popleft()
   if dist[p]>=6:continue
   for n in neighbors(p):
    if n in self.leafset and n not in dist:dist[n]=dist[p]+1;q.append(n)
  self.leafset.intersection_update(dist)
  for p in self.leafset:self.b[p]=state(self.leaf,distance=str(dist[p]),persistent='false',waterlogged='false')
  if vines:
   candidates=[]
   for x,y,z in sorted(self.leafset):
    for dx,dz,side in [(1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')]:
     p=(x+dx,y,z+dz)
     if p not in self.b and (p[0],p[1]-1,p[2]) not in self.b and abs(p[0])<=15 and abs(p[2])<=15:candidates.append((p,side))
   self.r.shuffle(candidates)
   for p,side in candidates[:min(24,max(2,len(candidates)//15))]:
    if p in self.b:continue
    prop={s:'false' for s in ['north','south','east','west','up']};prop[side]='true'
    for k in range(self.r.randint(2,8)):
     v=(p[0],p[1]-k,p[2]);
     if v in self.b or v[1]<1:break
     self.b[v]=state('minecraft:vine',**prop)
  if snow:
   for x,y,z in sorted(self.leafset|self.wood):
    p=(x,y+1,z)
    if p not in self.b and self.r.random()<.65:self.b[p]=state('minecraft:snow',layers=str(self.r.choice([1,1,1,2])))
  if lantern:
   opts=[(x,y-1,z) for x,y,z in sorted(self.wood) if y>3 and (x,y-1,z) not in self.b and (x,y-2,z) not in self.b]
   if opts:self.b[self.r.choice(opts)]=state('minecraft:lantern',hanging='true',waterlogged='false')
  return self.b

def generate(log,leaf,shape,tier,h,seed,index,snow=False,decor=False):
 r=random.Random(seed);t=Tree(log,leaf,r,shape)
 if shape=='dead': leaf=None;t.leaf=None
 if tier=='deadfall':
  kind=index%5
  if kind in (0,1,2):
   length=min(13,h);end=(length,r.randint(0,2),r.randint(-3,3));t.limb((0,0,0),end);t.limb((0,0,0),(0,r.randint(1,3),0));
   for k in range(1,4):
    a=(round(end[0]*k/4),round(end[1]*k/4),round(end[2]*k/4));b=(a[0]+r.randint(-1,1),a[1]+r.randint(2,4),a[2]+r.choice([-1,1])*r.randint(1,3));t.limb(a,b)
    if kind==2:t.foliage(b,2.3,1.6,2.3)
  else:
   end=(r.randint(-2,2),h//2 if kind==3 else h,r.randint(-2,2));t.limb((0,0,0),end)
   for k in range(2,5):
    y=max(1,end[1]*k//5);a=(round(end[0]*y/end[1]),y,round(end[2]*y/end[1]));t.limb(a,(a[0]+r.randint(-3,3),y+r.randint(1,3),a[2]+r.randint(-3,3)))
  return t.finish(snow=snow)
 if tier=='bush' and shape=='dead':
  t.limb((0,0,0),(0,max(1,h-1),0));
  for j in range(r.randint(2,4)):
   a=(0,r.randint(0,max(1,h-1)),0);b=(r.randint(-2,2),r.randint(1,4),r.randint(-2,2));t.limb(a,b)
  return t.finish()
 if tier=='bush':
  t.limb((0,0,0),(0,max(1,h-2),0));t.foliage((0,max(1,h-2),0),r.uniform(1.4,2.7),r.uniform(1.1,1.8),r.uniform(1.4,2.7));return t.finish(snow=snow)
 if shape in ('wide','baobab'): h=max(4,round(h*.83))
 if shape in ('conifer','redwood','slender'): h=min(36,round(h*1.12))
 lean= r.randint(0,max(1,min(5,h//4))); ang=r.uniform(0,math.tau); lx=round(math.cos(ang)*lean);lz=round(math.sin(ang)*lean)
 if shape=='savanna':lx=round(math.cos(ang)*max(2,lean));lz=round(math.sin(ang)*max(2,lean))
 mid=(round(lx*.35)+r.choice([-1,0,0,1]),max(1,h//2),round(lz*.35)+r.choice([-1,0,0,1])); top=(lx,h,lz)
 path=line((0,0,0),mid)+line(mid,top)[1:]
 thick=2 if tier in ('old_growth','rare') and shape in ('wide','tropical','redwood','baobab','mangrove') else 1 if h>=17 and shape not in ('slender','palm') else 0
 for p in path:
  t.wood_at(p)
  rad=thick if p[1]<h*.32 else max(0,thick-1)
  for dx in range(-rad,rad+1):
   for dz in range(-rad,rad+1):
    if dx*dx+dz*dz<=rad*rad:t.wood_at((p[0]+dx,p[1],p[2]+dz))
 if h>=9:
  for a in range(r.randint(3,6)):
   theta=ang+a*math.tau/5+r.uniform(-.25,.25);reach=r.randint(2,4) if thick else r.randint(1,2);end=(round(math.cos(theta)*reach),1,round(math.sin(theta)*reach));t.limb((0,min(4,max(1,h//5)),0),end)
 def at(y):return min(path,key=lambda p:abs(p[1]-y))
 if shape in ('conifer','redwood'):
  start=int(h*(.42 if shape=='redwood' else .23));step=max(2,h//8)
  for y in range(max(2,start),h,step):
   a=at(y);fraction=(h-y)/h;radius=max(1.1,(h*.27 if shape=='conifer' else h*.20)*fraction+0.5);num=r.randint(3,5);phase=r.uniform(0,math.tau)
   for j in range(num):
    th=phase+j*math.tau/num;reach=max(1,round(radius*r.uniform(.72,1.24)));b=(a[0]+round(math.cos(th)*reach),max(1,y+r.choice([-1,0,0,1])),a[2]+round(math.sin(th)*reach));t.limb(a,b);t.foliage(b,r.uniform(1.4,2.4),r.uniform(1.15,2),r.uniform(1.4,2.4))
  t.foliage(top,1.5,2.5,1.5)
 elif shape=='palm':
  for j in range(r.randint(5,8)):
   th=ang+j*math.tau/7;reach=r.randint(3,6);a=(lx+round(math.cos(th)*2),h+1,lz+round(math.sin(th)*2));b=(lx+round(math.cos(th)*reach),h-1,lz+round(math.sin(th)*reach));t.limb(top,a);t.foliage(a,1.6,1.3,1.6)
   for p in line(a,b):t.foliage(p,1.25,1,1.25)
 else:
  n=max(2,min(10,h//3+r.randint(0,3)));phase=r.uniform(0,math.tau)
  spread={'round':.29,'slender':.18,'wide':.43,'savanna':.43,'tropical':.35,'mangrove':.36,'blossom':.35,'willow':.36,'baobab':.35}.get(shape,.28)
  for j in range(n):
   f=r.uniform(.40,.84) if shape not in ('savanna','tropical','willow') else r.uniform(.52,.89);a=at(round(h*f));th=phase+j*2.39996+r.uniform(-.5,.5);reach=max(1,min(10,round(h*spread*r.uniform(.48,1.08))));rise=r.randint(1,max(1,h//4));
   if shape=='savanna':rise=r.randint(1,max(1,h//7))
   b=(max(-12,min(12,a[0]+round(math.cos(th)*reach))),min(h+2,a[1]+rise),max(-12,min(12,a[2]+round(math.sin(th)*reach))));elbow=(round((a[0]+b[0])/2),a[1]+max(1,rise//3),round((a[2]+b[2])/2));t.limb(a,elbow);t.limb(elbow,b)
   size=min(4.8,max(1.45,h*.15*r.uniform(.75,1.18)));ry=size*(.48 if shape in ('savanna','tropical') else .80 if shape in ('wide','blossom','willow') else 1.05);t.foliage(b,size,max(1.2,ry),size*r.uniform(.8,1.12))
   if h>=12 and r.random()<.7:
    th2=th+r.choice([-1,1])*r.uniform(.6,1.4);end=(max(-13,min(13,b[0]+round(math.cos(th2)*size))),b[1]+r.randint(0,2),max(-13,min(13,b[2]+round(math.sin(th2)*size))));t.limb(elbow,end);t.foliage(end,size*.67,max(1.1,ry*.8),size*.7)
   if shape=='willow':
    for k in range(r.randint(2,4)):
     c=(b[0]+r.randint(-2,2),b[1]-r.randint(1,4),b[2]+r.randint(-2,2));t.foliage(c,1.5,r.uniform(2,4),1.5)
  size=min(4.5,max(1.6,h*.16));t.foliage(top,size,max(1.3,size*(.55 if shape in ('savanna','tropical') else .9)),size)
 if shape=='mangrove' and h>=7:
  for j in range(5):
   th=ang+j*math.tau/5;rr=r.randint(2,4);t.limb(at(max(2,h//4)),(round(math.cos(th)*rr),1,round(math.sin(th)*rr)))
 return t.finish(snow=snow,vines=(shape in ('tropical','mangrove','willow') and h>=9 and r.random()<.65),lantern=(decor and tier=='rare' and index%2==0))

def u16(s):b=s.encode();return struct.pack('>H',len(b))+b
def payload(t,v):
 if t==3:return struct.pack('>i',v)
 if t==8:return u16(v)
 if t==9:
  typ,ls=v;return bytes([typ])+struct.pack('>i',len(ls))+b''.join(payload(typ,x) for x in ls)
 if t==10:return b''.join(bytes([tt])+u16(k)+payload(tt,vv) for k,(tt,vv) in v.items())+b'\x00'
 raise ValueError(t)
def encode(b,version=3955):
 lo=[min(p[i] for p in b) for i in range(3)];hi=[max(p[i] for p in b) for i in range(3)];pal=sorted(set(b.values()));ids={s:i for i,s in enumerate(pal)}
 root={'DataVersion':(3,version),'size':(9,(3,[hi[i]-lo[i]+1 for i in range(3)])),'palette':(9,(10,[{'Name':(8,s[0]),**({'Properties':(10,{k:(8,v) for k,v in s[1]})} if s[1] else {})} for s in pal])),'blocks':(9,(10,[{'pos':(9,(3,[p[i]-lo[i] for i in range(3)])),'state':(3,ids[b[p]])} for p in sorted(b,key=lambda p:(p[1],p[0],p[2]))])),'entities':(9,(10,[]))}
 return gzip.compress(b'\x0a\x00\x00'+payload(10,root),mtime=0)
def decode(data):
 f=io.BytesIO(gzip.decompress(data));read=lambda n:f.read(n);num=lambda fmt:struct.unpack(fmt,read(struct.calcsize(fmt)))[0];string=lambda:read(num('>H')).decode()
 def val(t):
  if t==3:return num('>i')
  if t==8:return string()
  if t==9:
   tt=num('>B');return [val(tt) for _ in range(num('>i'))]
  if t==10:
   d={}
   while (tt:=num('>B')):k=string();d[k]=val(tt)
   return d
  raise ValueError(t)
 assert num('>B')==10;string();root=val(10);assert not f.read();return root

def signature(b,log,leaf):
 groups=[(x,y,z,0 if s[0]==log else 1 if s[0]==leaf else 2) for (x,y,z),s in b.items()];hashes=[]
 for swap in [False,True]:
  for sx,sz in [(1,1),(1,-1),(-1,1),(-1,-1)]:
   g=[(sx*(z if swap else x),y,sz*(x if swap else z),k) for x,y,z,k in groups];lo=[min(p[i] for p in g) for i in range(3)];g=sorted((x-lo[0],y-lo[1],z-lo[2],k) for x,y,z,k in g);hashes.append(hashlib.sha256(repr(g).encode()).digest())
 return min(hashes).hex()
def validate(b,log,leaf,raw):
 wood={p for p,s in b.items() if s[0]==log};assert (0,0,0) in wood;assert min(p[1] for p in wood)==0;assert len(b)<=16000;assert all(abs(x)<=15 and abs(z)<=15 and 0<=y<=40 for x,y,z in b)
 reached={(0,0,0)};q=deque(reached)
 while q:
  for p in neighbors(q.popleft()):
   if p in wood and p not in reached:reached.add(p);q.append(p)
 assert reached==wood,('disconnected wood',len(wood-reached))
 for p,s in b.items():
  if s[0]==leaf:
   d=int(dict(s[1])['distance']);assert 1<=d<=6;assert any(n in wood if d==1 else n in b and b[n][0]==leaf and int(dict(b[n][1])['distance'])==d-1 for n in neighbors(p))
 root=decode(raw);assert len(root['blocks'])==len(b);assert len({tuple(v['pos']) for v in root['blocks']})==len(b);assert all(0<=v['state']<len(root['palette']) and all(0<=v['pos'][i]<root['size'][i] for i in range(3)) for v in root['blocks']);lo=[min(p[i] for p in b) for i in range(3)];decoded={tuple(p+lo[i] for i,p in enumerate(v['pos'])):state(root['palette'][v['state']]['Name'],**root['palette'][v['state']].get('Properties',{})) for v in root['blocks']};assert decoded==b
 bottom=[p for p in wood if p[1]==0];origin=min(bottom,key=lambda p:(p[0],p[2]));assert all(abs(x-origin[0])<=16 and abs(z-origin[2])<=16 for x,y,z in b)
 return root['size']
