"""Derive preview palette associations from feature-provider evidence, never auto-approve them."""
from collections import defaultdict

LOG_PATHS=("$.trunk_provider","$.log_provider")
LEAF_PATHS=("$.foliage_provider","$.leaves_provider","$.alt_foliage_provider")
def derive(report):
    pairs={};manual=[]
    for t in report["terminals"]:
        logs={s["id"] for s in t["materials"] if s["path"].startswith(LOG_PATHS) and s["id"].endswith(("_log","_wood"))}
        leaves={s["id"] for s in t["materials"] if s["path"].startswith(LEAF_PATHS) and s["id"].endswith("_leaves")}
        if len(logs)!=1 or not leaves:
            if logs or leaves:
                manual.append({"feature":t["id"],"type":t["type"],"logs":sorted(logs),"leaves":sorted(leaves),"reason":"no single log and foliage pairing; dedicated audit required"})
            continue
        log=next(iter(logs));owner=t["id"].split(":")[0]
        for leaf in sorted(leaves):
            key=(owner,log,leaf)
            p=pairs.setdefault(key,{"owner":owner,"log":log,"leaf":leaf,"features":[],"biomes":set(),"provider_mixture":False})
            p["features"].append(t["id"]);p["biomes"].update(t.get("biomes",[]))
            p["provider_mixture"]|=len(leaves)>1 or any("entries[" in s["path"] or s["path"].startswith("$.alt_foliage_provider") for s in t["materials"])
    for p in pairs.values():
        p["features"]=sorted(set(p["features"]));p["biomes"]=sorted(p["biomes"])
    return sorted(pairs.values(),key=lambda p:(p["owner"],p["log"],p["leaf"])),manual
