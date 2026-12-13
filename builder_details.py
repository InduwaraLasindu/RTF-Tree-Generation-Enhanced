"""Builder-inspired, bounded accessory additions. Never remove supporting logs.

Roles 12 fence, 13 open trapdoor, 14 tinted pane, 15 slab, 16 stair,
17 button, 18 fence gate. Data: horizontal connection bitmask (12,14),
support-facing direction (13,16,17,18), or slab half (15).
This is offline geometry; the worldgen rarity policy is not a runtime hook.
"""
import random
from generate import seed_for
from advanced import LOG

D=((1,0,0),(-1,0,0),(0,0,1),(0,0,-1))
NAMES=("east","west","south","north")
MAX_DETAILS=24
TYPES={12:"fence",13:"trapdoor",15:"slab",16:"stairs",17:"button",18:"fence_gate"}
ELIGIBLE={"small","medium","large","old_growth","rare","deadfall"}
def plus(p,d):return tuple(x+y for x,y in zip(p,d))
def minus(p,d):return tuple(x-y for x,y in zip(p,d))
def within(p):return abs(p[0])<=15 and abs(p[2])<=15 and 1<=p[1]<=39
def details(b,patch,shape,index,tier):
    if tier not in ELIGIBLE:return {}
    r=random.Random(seed_for("builder-v1",shape,index))
    wood={p for p,s in b.items() if s[0]==LOG}
    occupied=set(b)|set(patch)
    out={}
    budget=min(MAX_DETAILS,max(4,len(wood)//7))
    def put(p,role,data):
        if len(out)>=budget or p in occupied or p in out or not within(p):return False
        out[p]=(role,data);return True
    roots=[];tips=[];sides=[];under=[]
    for p in sorted(wood):
        for f,d in enumerate(D):
            q=plus(p,d)
            if q in occupied or not within(q):continue
            if p[1]<=3:roots.append((p,q,f))
            else:
                sides.append((p,q,f))
                if p[1]>=4 and sum(plus(p,e) in wood for e in D)<=2:tips.append((p,q,f))
        if p[1]>=5 and minus(p,(0,1,0)) not in occupied:under.append(p)
    for x in (roots,tips,sides,under):r.shuffle(x)
    # Stair/slab root transitions, positioned just beyond full-block buttresses.
    for p,q,f in roots[:max(1,budget//5)]:
        if q[1]<=2:put(q,16,f^1)
    # Taper limbs with fence/gate extensions. Adjacent logs stay intact for leaf distance.
    for p,q,f in tips:
        if len(out)>=budget//2+2:break
        if put(q,12,0):
            end=plus(q,D[f])
            if r.random()<.55:put(end,18,f)
    # Bark fins and knots. Open trapdoors hug the adjacent log, not a random floating sheet.
    for p,q,f in sides:
        if len(out)>=budget-3:break
        put(q,13 if r.random()<.65 else 17,f^1)
    # Delicate pane strands: limited to weeping, cold or fantasy-looking crowns.
    # These are explicitly artistic accents, not a claim of ecological realism.
    if shape in {"willow","conifer","redwood","blossom","mangrove"} and r.random()<.5:
        for p in under[:2]:
            q=minus(p,(0,1,0))
            if put(q,14,0) and r.random()<.45:put(minus(q,(0,1,0)),14,0)
    # Finish lower roots with a slab if space remains.
    for p,q,f in roots:
        if len(out)>=budget:break
        if q[1]<=2:put(q,15,0)
    for p,(role,data) in list(out.items()):
        if role==12:
            mask=sum(1<<i for i,d in enumerate(D) if plus(p,d) in wood or out.get(plus(p,d),(0,0))[0] in (12,18))
            out[p]=(role,mask)
        elif role==14:
            out[p]=(role,sum(1<<i for i,d in enumerate(D) if out.get(plus(p,d),(0,0))[0]==14))
    validate(b,patch,out)
    return out

def validate(b,patch,out):
    assert len(out)<=MAX_DETAILS
    wood={p for p,s in b.items() if s[0]==LOG}
    for p,(role,data) in out.items():
        assert within(p) and p not in b and p not in patch
        if role in (12,14):assert 0<=data<=15
        elif role==15:assert data in (0,1)
        else:assert role in TYPES and data in range(4)
        if role in (13,17):assert plus(p,D[data]) in wood
        if role==14:assert plus(p,(0,1,0)) in wood or out.get(plus(p,(0,1,0)),(0,0))[0]==14
        if role==18:assert any(out.get(plus(p,d),(0,0))[0]==12 for d in D)
        if role in (12,15,16):assert any(plus(p,d) in wood for d in D)

def palette(profile,inventory):
    ns,name=profile["log"].split(":",1);stem=name.removesuffix("_log").removesuffix("_wood")
    known={m["namespace"]+":"+x for m in inventory["mods"] for x in m.get("builder_blocks",[])}
    # Match exact source IDs. No arbitrary vanilla fallback for absent mod wood.
    out={k:ns+":"+stem+"_"+k for k in TYPES.values() if ns+":"+stem+"_"+k in known}
    shape=profile["shape"]
    out["pane"]="minecraft:"+("light_blue" if shape in {"conifer","redwood"} else "pink" if shape=="blossom" else "green")+"_stained_glass_pane"
    return out

def state_for(role,data,profile):
    from generate import state
    name=profile.get("builder_materials",{}).get("pane" if role==14 else TYPES[role])
    if not name:return None
    if role in (12,14):props={n:str(bool(data&(1<<i))).lower() for i,n in enumerate(NAMES)};props["waterlogged"]="false"
    elif role==13:props={"facing":NAMES[data^1],"half":"bottom","open":"true","powered":"false","waterlogged":"false"}
    elif role==15:props={"type":"top" if data else "bottom","waterlogged":"false"}
    elif role==16:props={"facing":NAMES[data],"half":"bottom","shape":"straight","waterlogged":"false"}
    elif role==17:props={"face":"wall","facing":NAMES[data^1],"powered":"false"}
    else:props={"facing":NAMES[data],"in_wall":"false","open":"false","powered":"false"}
    return state(name,**props)
