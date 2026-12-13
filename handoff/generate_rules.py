"""Generate per-profile, per-biome and per-terminal review ledgers. No runtime approvals."""
import argparse,csv,json,shutil
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def generate(catalog,audit,policy):
    terms={t["id"]:t for t in audit["terminals"]}
    assoc=defaultdict(list)
    for a in audit["assignments"]:assoc[a["terminal"]].append(a)
    entries=[];by_biome=defaultdict(list);by_feature=defaultdict(list)
    for p in catalog["profiles"]:
        shape=p["shape"];stem=p["log"].split(":")[-1].removesuffix("_log").removesuffix("_wood")
        spec=policy["species_design"].get(stem,{"recommended_shape":shape,"ecology":"special","notes":"Review native species and feature behavior."})
        eco=spec["ecology"];special=[]
        if not p.get("leaf"):special.append("unresolved foliage")
        if p.get("provider_mixture"):special.append("preserve weighted and alternate provider; single palette preview insufficient")
        if "azalea" in (p.get("leaf") or ""):special.append("azalea roots and ground transformation")
        if "mangrove" in stem: special.append("native wetland/root/propagule adapter")
        if shape=="dead" or eco=="dead":special.append("separate deadwood or dimension-specific adapter")
        if eco=="wetland":special.append("verify native water/soil/root constraints")
        if spec["recommended_shape"]!=shape:special.append("recommended morphology differs from existing preview; refine before approval")
        evidence=[]
        for fid in p.get("features",[]):
            t=terms.get(fid,{})
            evidence.append({"feature":fid,"type":t.get("type"),"source":t.get("source"),"provider_states":t.get("materials",[]),"decorators":t.get("decorators"),"paths":assoc[fid]})
            by_feature[fid].append(p["id"])
            if t.get("type")!="minecraft:tree":special.append("dedicated feature adapter: "+str(t.get("type")))
            if t.get("decorators"):special.append("preserve native decorators and probabilities")
        biomes=sorted({a["biome"] for e in evidence for a in e["paths"]})
        rows=catalog["shapes"].get(shape,[])
        entry={"id":p["id"],"owner":p["namespace"],"palette":{k:p.get(k) for k in ("log","leaf","wood","stripped","alternate_leaves","builder_materials")},"geometry":{"preview_shape":shape,"recommended_shape":spec["recommended_shape"],"variant_count":len(rows),"indices_by_tier":{tier:[r["index"] for r in rows if r["tier"]==tier] for tier in policy["tier_order"]}},"ecology_candidate":eco,"rules":policy["ecologies"][eco],"species_note":spec["notes"],"observed_source_biomes":biomes,"observed_feature_evidence":evidence,"special_requirements":sorted(set(special)),"approval":"BLOCKED_PENDING_RUNTIME_REVIEW","fallback":"retain original feature/branch","source_status":"source-associated" if evidence and biomes else "inventory-only or unreferenced source feature"}
        entries.append(entry)
        for biome in biomes:
            paths=[a for e in evidence for a in e["paths"] if a["biome"]==biome]
            by_biome[biome].append({"profile":p["id"],"candidate_ecology":eco,"source_feature_paths":paths,"approval":entry["approval"]})
    ledger=[]
    for t in audit["terminals"]:
        matches=sorted(set(by_feature[t["id"]]))
        ledger.append({"feature":t["id"],"type":t["type"],"source":t.get("source"),"materials":t["materials"],"decorators":t.get("decorators"),"paths":assoc[t["id"]],"profiles":matches,"action":"review provider/placement/decorators" if matches else "classify tree, special tree or non-tree; retain original","approval":"BLOCKED_PENDING_RUNTIME_REVIEW"})
    return {"schema":1,"target":policy["target"],"geometry_version":catalog["geometry_version"],"status":"source-derived review ledger; no runtime-approved replacements","profiles":entries,"biomes":dict(sorted(by_biome.items())),"terminals":ledger,"vegetation_roots":audit.get("vegetation_roots",{}),"unresolved":audit.get("unresolved",[]),"source_notes":audit.get("source_notes",[]),"conflicts":audit.get("conflicts",[]),"parse_errors":audit.get("parse_errors",[]),"unpaired_leaves":catalog.get("unpaired_leaves",[]),"unresolved_logs":catalog.get("unresolved_logs",[]),"manual_feature_review":catalog.get("manual_feature_review",[])}
def write(out,r,policy):
    out.mkdir(parents=True,exist_ok=True)
    dump(out/"tree_rules.json",{k:r[k] for k in ("schema","target","geometry_version","status","profiles")})
    dump(out/"biome_rules.json",{"status":r["status"],"biomes":r["biomes"],"native_vegetation_roots":r["vegetation_roots"],"ecologies":policy["ecologies"],"objects":policy["objects"]})
    dump(out/"feature_review.json",{k:r[k] for k in ("status","terminals","unresolved","source_notes","conflicts","parse_errors","unpaired_leaves","unresolved_logs","manual_feature_review")})
    with (out/"tree_rules.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["profile_id","owner","log","leaf","preview_shape","recommended_shape","ecology","variant_count","source_biomes","source_features","special_requirements","approval"])
        for p in r["profiles"]:w.writerow([p["id"],p["owner"],p["palette"]["log"],p["palette"]["leaf"],p["geometry"]["preview_shape"],p["geometry"]["recommended_shape"],p["ecology_candidate"],p["geometry"]["variant_count"],";".join(p["observed_source_biomes"]),";".join(e["feature"] for e in p["observed_feature_evidence"]),";".join(p["special_requirements"]),p["approval"]])
    counts={"profiles":len(r["profiles"]),"source_associated_profiles":sum(p["source_status"]=="source-associated" for p in r["profiles"]),"biomes_with_associations":len(r["biomes"]),"biomes_with_source_vegetation_inventory":len(r["vegetation_roots"]),"candidate_terminals":len(r["terminals"]),"unresolved_occurrences":len(r["unresolved"]),"runtime_approved_profiles":0}
    dump(out/"summary.json",counts)
    md=["# Generated tree integration ledger","","Source-derived candidates, not approved replacements.","","Counts: "+", ".join(f"{k}={v}" for k,v in counts.items()),"","| Profile | Preview shape | Recommended shape | Ecology | Observed source biomes | Review |","|---|---|---|---|---|---|"]
    for p in r["profiles"]:md.append("| "+" | ".join([p["id"],p["geometry"]["preview_shape"],p["geometry"]["recommended_shape"],p["ecology_candidate"],", ".join(p["observed_source_biomes"]) or "Not resolved","; ".join(p["special_requirements"]) or "Runtime approval required"])+" |")
    (out/"TREE_RULES.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    links=["tree_rules.json","tree_rules.csv","biome_rules.json","feature_review.json","TREE_RULES.md","summary.json","worldgen_policy.json","log_inventory_rules.json","rtf_existing_routes.json"]
    for name in ("worldgen_policy.json","log_inventory_rules.json","rtf_existing_routes.json"):shutil.copyfile(ROOT/name,out/name)
    for name in ("START_HERE.md","RUNTIME_INTEGRATION.md","PLACEMENT_AND_ECOLOGY.md","MATERIALS_AND_EXPORT.md","TEST_AND_RELEASE.md"):
        shutil.copyfile(ROOT.parent/"docs"/"handoff"/name,out/name);links.insert(0,name)
    (out/"index.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RTF developer handover</title><style>body{max-width:800px;margin:40px auto;padding:20px;font:16px system-ui;background:#142019;color:#e9f2e9}a{color:#b8e68c}li{margin:12px 0}</style><h1>Developer integration handover</h1><p>Source-derived review ledger. No runtime-approved replacements yet.</p><p><a href="../">Back to Tree Explorer</a></p><ul>'+''.join(f'<li><a href="{x}">{x}</a></li>' for x in links)+'</ul></html>',encoding="utf-8")
    print(json.dumps(counts,sort_keys=True))
    return counts
def main():
    p=argparse.ArgumentParser();p.add_argument("--catalog",required=True,type=Path);p.add_argument("--audit",required=True,type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    policy=json.loads((ROOT/"worldgen_policy.json").read_text())
    write(a.out,generate(json.loads(a.catalog.read_text()),json.loads(a.audit.read_text()),policy),policy)
if __name__=="__main__":main()
