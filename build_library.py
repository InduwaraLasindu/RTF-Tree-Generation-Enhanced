"""Build validated sparse geometry, candidate material profiles and a static 3-D site."""
import argparse
import json
import shutil
from pathlib import Path
from advanced import SHAPES, LOG, LEAF, build_shape
from generate import FAMILIES, MOD_HINTS, state, encode
from catalog.derive_profiles import derive
from decorations import STYLES, decorate, enrich_profiles

ROOT=Path(__file__).resolve().parent
# Explicit candidate pairs: source assets exist, but feature-provider/biome audit is required before replacement.
OVERRIDES={
    "biomesoplenty:maple":["orange_maple","red_maple","yellow_maple"],
    "biomeswevegone:sakura":["white_sakura","yellow_sakura"],
    "natures_spirit:maple":["orange_maple","red_maple","yellow_maple"],
    "natures_spirit:wisteria":["wisteria","blue_wisteria","pink_wisteria","purple_wisteria","white_wisteria"],
}
def shape_for(name):
    if name in FAMILIES:return FAMILIES[name]
    for hint,shape in sorted(MOD_HINTS.items(),key=lambda v:-len(v[0])):
        if hint in name:return shape
    return "round"
def profiles(inventory):
    result=[];unresolved=[]
    for m in inventory["mods"]:
        ns=m["namespace"]
        for log in m["logs"]:
            name=log.removesuffix("_log")
            candidates=[x+"_leaves" for x in OVERRIDES.get(ns+":"+name,[name])]
            leaves=[l for l in candidates if l in m["leaves"]]
            if not leaves:
                unresolved.append(ns+":"+log)
                # Bare-log previews are explicit unresolved materials, not invented foliage.
                leaves=[None]
            for leaf in leaves:
                result.append({"id":ns+":"+log+("/"+leaf if leaf else "/unresolved"),"namespace":ns,
                    "log":ns+":"+log,"leaf":ns+":"+leaf if leaf else None,
                    "shape":shape_for(name),"status":"vanilla baseline" if ns=="minecraft" else "candidate; not runtime-approved",
                    "wood":ns+":"+name+"_wood" if name+"_wood" in m["wood"] else None})
        if ns=="minecraft":
            for leaf in ("azalea_leaves","flowering_azalea_leaves"):
                result.append({"id":"minecraft:oak_log/"+leaf,"namespace":ns,"log":"minecraft:oak_log","leaf":"minecraft:"+leaf,"shape":"round","status":"vanilla baseline","wood":"minecraft:oak_wood"})
    return result,unresolved

def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,separators=(",",":"))+"\n")

def build(out, selected=None, audit=None):
    out.mkdir(parents=True,exist_ok=True)
    inv=json.loads((ROOT/"catalog/inventory.json").read_text())
    p,u=profiles(inv)
    manual=[]
    if audit:
        pairs,manual=derive(audit)
        # Owner namespace describes the biome mod whose source feature uses the materials.
        # Never change an observed block ID to match the owner namespace.
        indexed={(v['namespace'],v['log'],v['leaf']):v for v in p}
        for v in pairs:
            key=(v['owner'],v['log'],v['leaf']);entry=indexed.get(key)
            if entry is None:
                name=v['log'].split(':')[-1].removesuffix('_log').removesuffix('_wood')
                entry={'id':v['owner']+'/'+v['log']+'/'+v['leaf'],'namespace':v['owner'],'log':v['log'],'leaf':v['leaf'],'shape':shape_for(name),'wood':None};p.append(entry);indexed[key]=entry
            entry.update({'status':'Source provider observed; mixture preview only' if v['provider_mixture'] else 'Source provider observed; runtime approval pending','features':v['features'],'biomes':v['biomes'],'provider_mixture':v['provider_mixture']})
    enrich_profiles(p,inv)
    known_leaves={m['namespace']+':'+x for m in inv['mods'] for x in m['leaves']}
    missing_leaves=sorted(known_leaves-{v['leaf'] for v in p if v['leaf']})
    shapes=selected or list(SHAPES)
    manifest={"schema":3,"geometry_version":"2.2-builder-details","rarity_policy":json.loads((ROOT/"catalog/rarity_policy.json").read_text()),"decoration_styles":list(STYLES),"variants_per_shape":200,"profiles":p,"unresolved_logs":u,"unpaired_leaves":missing_leaves,"manual_feature_review":manual,"shapes":{}}
    for f in ("index.html","viewer.js","style.css","selection.js","textures.js","renderer.js","decorations.js","showcase.html","showcase.js","showcase.json","landing.js"):
        shutil.copyfile(ROOT/"viewer"/f,out/f)
    for shape in shapes:
        rows=[]
        for i,tier,b,raw,dims,sig in build_shape(shape):
            path=f"geometry/{shape}/{i:03}.json"
            # Semantic roles: 0 log x, 1 log y, 2 log z, 3 leaf; leaf distance retained.
            voxels=[]
            for (x,y,z),(name,props) in sorted(b.items()):
                prop=dict(props)
                if name==LOG:role="xyz".index(prop.get("axis","y"));distance=0
                elif name==LEAF:role=3;distance=int(prop["distance"])
                else:raise ValueError(name)
                voxels.extend([x,y,z,role,distance])
            patches={style:decorate(b,shape,i,tier,style) for style in STYLES}
            dump(out/path,{"voxels":voxels,"dimensions":dims,"count":len(b),"tier":tier,"decorations":patches})
            rows.append({"index":i,"tier":tier,"path":path,"dimensions":dims,"blocks":len(b),"signature":sig})
        manifest["shapes"][shape]=rows
        print(f"{shape}: {len(rows)} validated variants",flush=True)
    dump(out/"catalog.json",manifest)
    return manifest

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,default=ROOT/"site");ap.add_argument("--shape",choices=list(SHAPES),action="append");ap.add_argument("--audit",type=Path)
    args=ap.parse_args();build(args.out,args.shape,json.loads(args.audit.read_text()) if args.audit else None)
