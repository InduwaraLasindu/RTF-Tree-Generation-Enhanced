"""Deterministic material-role patches for every generated geometry.

Each patch is a sparse replacement/addition list [x,y,z,role,data].
Base roles 0..2 = log axis, 3 = leaf distance; patch roles:
5 all-bark wood (axis), 6 stripped log (axis), 7 alternate leaf (distance),
8 vine (support face index), 9 moss carpet, 10 brown mushroom, 11 snow layer.
4 remains a viewer-only snow overlay. No palette invents modded block IDs.
"""
import random
from generate import seed_for, state, encode, decode
from advanced import LOG, LEAF
import builder_details as builder

STYLES=("natural","lush","weathered","frost","clean","builder")
DIRECTIONS={0:("east",(1,0,0)),1:("west",(-1,0,0)),4:("south",(0,0,1)),5:("north",(0,0,-1))}
HUMID={"tropical","mangrove","willow"}
DRY={"savanna","baobab","palm","dead"}
COLD={"conifer","redwood"}

def add(p,d):return tuple(a+b for a,b in zip(p,d))
def within(p):return abs(p[0])<=15 and 1<=p[1]<=40 and abs(p[2])<=15

def decorate(b,shape,index,tier,style):
    if style not in STYLES:raise ValueError(style)
    if style=="clean":return []
    if style=="builder":
        flat=decorate(b,shape,index,tier,"natural")
        patch={tuple(flat[i:i+3]):tuple(flat[i+3:i+5]) for i in range(0,len(flat),5)}
        patch.update(builder.details(b,patch,shape,index,tier))
        return [n for p,(role,data) in sorted(patch.items()) for n in (*p,role,data)]
    rng=random.Random(seed_for("decor-v1",shape,index,style))
    wood={p for p,s in b.items() if s[0]==LOG}
    leaf={p for p,s in b.items() if s[0]==LEAF}
    patch={}
    # Bark at junctions and roots, exposed stripped scars rather than unrelated planks.
    for p in sorted(wood):
        if p[1]==0:continue
        axis="xyz".index(dict(b[p][1]).get("axis","y"))
        horizontal=sum(add(p,d) in wood for d in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1)))
        if rng.random() < (.19 if p[1]<5 or horizontal>=2 else .07):
            patch[p]=(5,axis)
        elif rng.random() < (.17 if style=="weathered" or tier=="deadfall" else .018):
            patch[p]=(6,axis)
    # Cluster alternate foliage; same species/observed provider only, resolved later.
    if leaf:
        anchors=rng.sample(sorted(leaf),min(len(leaf),max(1,len(leaf)//120)))
        for p in sorted(leaf):
            if any(sum((p[k]-a[k])**2 for k in range(3))<=5 for a in anchors) and rng.random()<.75:
                patch[p]=(7,int(dict(b[p][1])["distance"]))
    # Vines start on a solid log side and extend vertically down with the same face.
    # Never attach to unsupported leaves or invent a floating hanging segment.
    wet=shape in HUMID;dry=shape in DRY;cold=shape in COLD
    vines=style!="frost" and not dry and (style=="lush" or (wet and rng.random()<.88) or (not cold and rng.random()<.25))
    if vines:
        starts=[]
        for p in sorted(wood):
            if p[1]<2:continue
            for face,(_,d) in DIRECTIONS.items():
                q=add(p,tuple(-v for v in d))
                if within(q) and q not in b:starts.append((q,face))
        rng.shuffle(starts)
        budget=min(60 if style=="lush" else 30,max(1,len(wood)//(2 if style=="lush" else 4)))
        for q,face in starts:
            if budget<=0:break
            if q in patch:continue
            length=min(budget,rng.randint(2,10 if style=="lush" or wet else 5))
            for k in range(length):
                p=(q[0],q[1]-k,q[2])
                if not within(p) or p in b or p in patch:break
                patch[p]=(8,face);budget-=1
    # Accent blocks have a real position, not a material overlay.
    tops=[add(p,(0,1,0)) for p in sorted(wood) if within(add(p,(0,1,0))) and add(p,(0,1,0)) not in b]
    rng.shuffle(tops)
    for p in tops:
        if p in patch:continue
        if style=="frost" and rng.random()<.65:
            patch[p]=(11,rng.choice((1,1,2)))
        elif style!="frost" and not dry and (wet or style in ("lush","weathered") or tier=="deadfall"):
            if p[1]<=5 and (tier=="deadfall" or style=="weathered") and rng.random()<.12:
                patch[p]=(10,0)
            elif rng.random()<(.28 if style=="lush" or wet else .10):
                patch[p]=(9,0)
    validate_patch(b,patch)
    return [n for p,(role,data) in sorted(patch.items()) for n in (*p,role,data)]

def validate_patch(b,patch):
    extra={p:v for p,v in patch.items() if v[0]>=12}
    if extra:builder.validate(b,{p:v for p,v in patch.items() if v[0]<12},extra)
    for p,(role,data) in patch.items():
        if role>=12:continue
        assert within(p)
        if role in (5,6):
            assert p in b and b[p][0]==LOG and data in (0,1,2)
        elif role==7:
            assert p in b and b[p][0]==LEAF and data==int(dict(b[p][1])["distance"])
        elif role==8:
            assert p not in b and data in DIRECTIONS
            support=add(p,DIRECTIONS[data][1]);above=add(p,(0,1,0))
            assert (support in b and b[support][0]==LOG) or patch.get(above)==(8,data)
        elif role in (9,10,11):
            assert p not in b and b.get(add(p,(0,-1,0)),("",()))[0]==LOG
            assert (1<=data<=8) if role==11 else data==0
        else:raise AssertionError(role)

def enrich_profiles(profiles,inventory):
    """Use only inventory IDs and observed co-occurring providers for accents."""
    blocks=set()
    for m in inventory["mods"]:
        ns=m["namespace"]
        for kind in ("logs","wood","leaves","stripped"):
            blocks.update(ns+":"+x for x in m.get(kind,[]))
    for p in profiles:
        ns,name=p["log"].split(":",1)
        stem=name.removesuffix("_log").removesuffix("_wood")
        bark=ns+":"+stem+"_wood";stripped=ns+":stripped_"+stem+"_log"
        if ns=="minecraft" and name.endswith("_log"):blocks.add(stripped)
        p["wood"]=bark if bark in blocks else None
        p["stripped"]=stripped if stripped in blocks else None
        shared=set(p.get("features",[]))
        alternatives=sorted({q["leaf"] for q in profiles if q["leaf"] and q["leaf"]!=p["leaf"] and q["namespace"]==p["namespace"] and q["log"]==p["log"] and shared.intersection(q.get("features",[]))})
        p["alternate_leaves"]=alternatives
        p["decoration_styles"]=list(STYLES)
        p["builder_materials"]=builder.palette(p,inventory)
    return profiles

def resolve(b,flat,profile,alternate=None):
    """Resolve semantic geometry to concrete block states for offline NBT export.
    Registry survival/placement still requires Minecraft tests.
    """
    patch={tuple(flat[i:i+3]):tuple(flat[i+3:i+5]) for i in range(0,len(flat),5)}
    validate_patch(b,patch)
    out={}
    for p,(name,props) in b.items():
        if name==LOG:out[p]=state(profile["log"],**dict(props))
        elif name==LEAF and profile.get("leaf"):out[p]=state(profile["leaf"],**dict(props))
    for p,(role,data) in patch.items():
        if role in (5,6):
            id=profile.get("wood" if role==5 else "stripped") or profile["log"]
            out[p]=state(id,axis="xyz"[data])
        elif role==7 and profile.get("leaf"):
            choices=profile.get("alternate_leaves",[])
            id=alternate if alternate in choices else choices[0] if choices else profile["leaf"]
            out[p]=state(id,distance=str(data),persistent="false",waterlogged="false")
        elif role==8:
            props={d:"false" for d in ("east","west","north","south","up")};props[DIRECTIONS[data][0]]="true"
            out[p]=state("minecraft:vine",**props)
        elif role==9:out[p]=state("minecraft:moss_carpet")
        elif role==10:out[p]=state("minecraft:brown_mushroom")
        elif role==11:out[p]=state("minecraft:snow",layers=str(data))
        elif role>=12:
            resolved=builder.state_for(role,data,profile)
            if resolved:out[p]=resolved
    return out
