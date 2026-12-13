"""Audit actual worldgen resource graphs in mod JARs or source trees.
No destructive rewrites; the output is a review queue, not a runtime compatibility claim."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from collections import defaultdict

RESOURCE=re.compile(r"(?:^|/)data/([^/]+)/worldgen/(configured_feature|placed_feature|biome)/(.+)\.json$")
KINDS=("configured_feature","placed_feature","biome")
TREE_WORD=re.compile(r"(?:^|[_/])(?:tree|trees|log|logs|snag|trunk)(?:$|[_/])")
MATERIAL=re.compile(r"(?::|^)[a-z0-9_/]+_(?:log|wood|leaves|roots|stem|hyphae)$")
def qualify(id):return id if ":" in id else "minecraft:"+id

def parse_resource(raw, source_directory):
    # Nature's Spirit source includes whole-line // comments. Keep original byte hash;
    # never relax strict JAR parsing or remove comments within quoted strings.
    try:return json.loads(raw),False
    except json.JSONDecodeError:
        if not source_directory:raise
        text=raw.decode('utf-8-sig')
        cleaned='\n'.join('' if line.lstrip().startswith('//') else line for line in text.splitlines())
        if cleaned==text:raise
        return json.loads(cleaned),True

def load(paths):
    db={k:{} for k in KINDS};sources={k:{} for k in KINDS};conflicts=[];errors=[];notes=[]
    for root in paths:
        if root.is_dir():
            entries=((p.relative_to(root).as_posix(),p.read_bytes()) for p in sorted(root.rglob("*.json")) if RESOURCE.search(p.relative_to(root).as_posix()))
        else:
            with zipfile.ZipFile(root) as z:
                entries=[(p,z.read(p)) for p in sorted(z.namelist()) if RESOURCE.search(p)]
        for path,raw in entries:
            ns,kind,name=RESOURCE.search(path).groups();id=ns+":"+name
            # Embedded optional resourcepacks are separate overlays, not simultaneously active.
            # To audit one, pass its root explicitly as an input instead of the enclosing mod.
            if 'resourcepacks' in Path(path).parts:
                notes.append({'path':str(root)+':'+path,'reason':'optional resourcepack excluded from base audit'});continue
            try:obj,normalized=parse_resource(raw,root.is_dir())
            except Exception as e:errors.append({"path":str(root)+":"+path,"error":str(e)});continue
            source={"path":str(root)+":"+path,"sha256":hashlib.sha256(raw).hexdigest()}
            if normalized:notes.append({'path':source['path'],'reason':'source-only whole-line JSON comments normalized; runtime resource must be verified'})
            if id in db[kind] and db[kind][id]!=obj:
                conflicts.append({"kind":kind,"id":id,"first":sources[kind][id],"other":source})
                continue # do not guess pack precedence
            db[kind][id]=obj;sources[kind][id]=source
    return db,sources,conflicts,errors,notes

def states(obj,path="$"):
    result=[]
    if isinstance(obj,dict):
        if isinstance(obj.get("Name"),str):
            n=qualify(obj["Name"])
            if MATERIAL.search(n) or n=="minecraft:bamboo_block":
                result.append({"id":n,"path":path,"properties":obj.get("Properties",{})})
        for k,v in obj.items():result.extend(states(v,path+"."+k))
    elif isinstance(obj,list):
        for i,v in enumerate(obj):result.extend(states(v,f"{path}[{i}]"))
    return result

def audit(db,sources):
    terminal={}; unresolved=[]; assignments=[]; graph=defaultdict(set)
    def walk(kind,value,chain,biome,step):
        if isinstance(value,str):
            if value.startswith("#"):
                unresolved.append({"biome":biome,"chain":chain,"reason":"tag requires runtime resolution","ref":value});return
            id=qualify(value);marker=kind+":"+id
            if marker in chain:
                unresolved.append({"biome":biome,"chain":chain+[marker],"reason":"cycle"});return
            obj=db[kind].get(id)
            if obj is None:
                unresolved.append({"biome":biome,"chain":chain,"reason":"missing "+kind,"ref":id});return
            walk(kind,obj,chain+[marker],biome,step);return
        if not isinstance(value,dict):
            unresolved.append({"biome":biome,"chain":chain,"reason":"unsupported holder encoding"});return
        if kind=="placed_feature":
            if "feature" in value:walk("configured_feature",value["feature"],chain+["placed.feature"],biome,step)
            else:unresolved.append({"biome":biome,"chain":chain,"reason":"placed feature has no feature"})
            return
        ftype=qualify(value.get("type","unknown"));cfg=value.get("config",{})
        found=states(cfg)
        typ=ftype.split(":")[-1]
        # Recognized vanilla selectors: preserve ordering and weight fields in future compiler.
        if typ=="random_selector" and ftype.startswith("minecraft:"):
            for i,item in enumerate(cfg.get("features",[])):
                if isinstance(item,dict) and "feature" in item:walk("placed_feature",item["feature"],chain+[f"selector.features[{i}]"],biome,step)
                else:unresolved.append({"biome":biome,"chain":chain,"reason":"unknown selector item"})
            if "default" in cfg:walk("placed_feature",cfg["default"],chain+["selector.default"],biome,step)
            return
        if ftype=="minecraft:simple_random_selector":
            for i,item in enumerate(cfg.get("features",[])):walk("placed_feature",item,chain+[f"selector.features[{i}]"],biome,step)
            return
        if ftype=="minecraft:random_boolean_selector":
            for k in ("feature_true","feature_false"):
                if k in cfg:walk("placed_feature",cfg[k],chain+["selector."+k],biome,step)
            return
        # Explicit known tree code, material evidence, or a tree-like resource name.
        # The last two are deliberately candidates; no auto-replacement.
        id=next((s.split("configured_feature:",1)[1] for s in reversed(chain) if s.startswith("configured_feature:")),None)
        candidate=ftype=="minecraft:tree" or bool(found) or bool(TREE_WORD.search(typ)) or bool(id and TREE_WORD.search(id.split(":")[-1]))
        if candidate:
            key=id or "inline:"+hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()[:20]
            record={"id":key,"type":ftype,"materials":found,"decorators":cfg.get("decorators"),"status":"review required"}
            if id:record["source"]=sources["configured_feature"].get(id)
            terminal[key]=record;graph[key].add(biome)
            assignments.append({"biome":biome,"step":step,"terminal":key,"chain":chain})
        elif ftype.split(":")[0]!="minecraft":
            unresolved.append({"biome":biome,"chain":chain,"reason":"unclassified custom feature type","type":ftype})
        # Some non-tree features nest placed features (e.g. patches). Retain original, but audit child.
        for field in ("feature","vegetation_feature","tree_feature"):
            if isinstance(cfg,dict) and field in cfg:
                walk("placed_feature",cfg[field],chain+["nested."+field],biome,step)
    for biome,obj in sorted(db["biome"].items()):
        for step,roots in enumerate(obj.get("features",[])):
            if not isinstance(roots,list):continue
            for i,root in enumerate(roots):walk("placed_feature",root,[f"biome:{biome}",f"step:{step}",f"root:{i}"],biome,step)
    # Audit registered-looking configured resources even when a source biome doesn't reference them.
    for id,obj in sorted(db["configured_feature"].items()):
        if id in terminal:continue
        typ=obj.get("type","unknown");found=states(obj.get("config",{}))
        if typ=="minecraft:tree" or found or TREE_WORD.search(id.split(":")[-1]) or TREE_WORD.search(typ.split(":")[-1]):
            terminal[id]={"id":id,"type":typ,"materials":found,"source":sources["configured_feature"][id],"status":"unreferenced by scanned biome graphs; review"}
    for key,entry in terminal.items():entry["biomes"]=sorted(graph[key])
    # Retain every native vegetation root, not only tree candidates. Source order and
    # original placement arrays are required by the receiving integration team.
    vegetation={}
    for biome,obj in sorted(db["biome"].items()):
        steps=obj.get("features",[])
        roots=steps[9] if isinstance(steps,list) and len(steps)>9 else []
        records=[]
        if isinstance(roots,list):
            for index,root in enumerate(roots):
                placed_id=qualify(root) if isinstance(root,str) and not root.startswith("#") else None
                placed=db["placed_feature"].get(placed_id) if placed_id else root if isinstance(root,dict) else None
                configured=placed.get("feature") if isinstance(placed,dict) else None
                configured_id=qualify(configured) if isinstance(configured,str) and not configured.startswith("#") else None
                cfg=db["configured_feature"].get(configured_id) if configured_id else configured if isinstance(configured,dict) else None
                records.append({"index":index,"original_root":root if isinstance(root,str) else None,
                    "placed_id":placed_id,"placed_source":sources["placed_feature"].get(placed_id),
                    "placement_modifiers":placed.get("placement") if isinstance(placed,dict) else None,
                    "configured_id":configured_id,"configured_type":cfg.get("type") if isinstance(cfg,dict) else None,
                    "configured_source":sources["configured_feature"].get(configured_id),
                    "status":"source-resolved; retain native until approved" if isinstance(cfg,dict) else "unresolved; retain native"})
        vegetation[biome]=records
    return {"terminals":sorted(terminal.values(),key=lambda e:e["id"]),"assignments":assignments,"unresolved":unresolved,
            "vegetation_roots":vegetation,"counts":{k:len(v) for k,v in db.items()}}

def main():
    p=argparse.ArgumentParser();p.add_argument("inputs",nargs="+",type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    db,sources,conflicts,errors,notes=load(a.inputs);report=audit(db,sources);report.update({"conflicts":conflicts,"parse_errors":errors,"source_notes":notes,"status":"source audit; validate runtime registries"})
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"counts":report["counts"],"candidates":len(report["terminals"]),"assignments":len(report["assignments"]),"unresolved":len(report["unresolved"]),"conflicts":len(conflicts),"parse_errors":len(errors)},indent=2))
    if errors:
        for e in errors:print(json.dumps(e),flush=True)
        raise SystemExit("Resource parsing failed; inspect report")
if __name__=="__main__":main()
