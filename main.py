"""Synthetic planned dataset split, grant scope and lineage receipt."""
import argparse
import json
import sys

PURPOSES={"train","eval"}

def require(ok, message):
    if not ok: raise ValueError(message)

def obj(o,keys,label):
    require(isinstance(o,dict) and set(o)==set(keys),f"invalid {label}")

def seq(v,label):
    require(isinstance(v,list),f"{label} must be list")
    return v

def identifier(v,label):
    require(isinstance(v,str) and bool(v.strip()) and v==v.strip(),f"invalid {label}")
    return v

def purpose(v):
    identifier(v,"purpose")
    require(v in PURPOSES,"unknown purpose")
    return v

def strict_object(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,f"duplicate JSON key: {key}")
        result[key]=value
    return result

def audit(doc):
    obj(doc,["manifest","plan"],"root")
    manifest={}
    for r in seq(doc["manifest"],"manifest"):
        obj(r,["asset","revision","family","active","purposes"],"manifest record")
        aid=identifier(r["asset"],"asset")
        require(aid not in manifest,"duplicate manifest asset")
        identifier(r["revision"],"revision")
        identifier(r["family"],"family")
        require(type(r["active"]) is bool,"active must be boolean")
        grants=seq(r["purposes"],"purposes")
        granted={purpose(p) for p in grants}
        require(len(grants)==len(granted),"duplicate purpose")
        manifest[aid]=r
    plans=[]
    seen=set()
    families={}
    for p in seq(doc["plan"],"plan"):
        obj(p,["asset","revision","purpose"],"planned record")
        aid=identifier(p["asset"],"asset")
        identifier(p["revision"],"revision")
        use=purpose(p["purpose"])
        key=(aid,use)
        require(key not in seen,"duplicate planned asset/purpose")
        seen.add(key)
        plans.append(p)
        r=manifest.get(aid)
        if r:
            # Group overlap checks the entire planned assignment, not just active grants.
            # A stale/revoked record must not make the split appear disjoint.
            families.setdefault(r["family"],set()).add(use)
    require(bool(plans),"empty plan")
    overlap=sorted(f for f,uses in families.items() if uses==PURPOSES)
    overlap_set=set(overlap)
    results=[]
    for p in plans:
        aid,use=p["asset"],p["purpose"]
        r=manifest.get(aid)
        reasons=[]
        if r is None:
            reasons.append("missing_manifest_asset")
        else:
            if not r["active"]: reasons.append("inactive_grant")
            if r["revision"]!=p["revision"]: reasons.append("revision_mismatch")
            if use not in r["purposes"]: reasons.append("purpose_not_granted")
            if r["family"] in overlap_set: reasons.append("family_in_train_and_eval")
        if (aid,"train") in seen and (aid,"eval") in seen:
            reasons.append("asset_in_train_and_eval")
        results.append({"asset":aid,"purpose":use,"status":"HOLD" if reasons else "READY","reasons":reasons})
    ready=sum(r["status"]=="READY" for r in results)
    return {"status":"READY" if ready==len(results) else "HOLD",
            "ready":ready,"required":len(results),"overlapping_family_count":len(overlap),"records":results}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture")
    args=p.parse_args()
    try:
        with open(args.fixture,encoding="utf-8") as f:
            r=audit(json.load(f,object_pairs_hook=strict_object))
    except (OSError,ValueError,RecursionError) as e:
        print(f"invalid input: {e}",file=sys.stderr)
        return 2
    print(json.dumps(r,indent=2))
    return 0 if r["status"]=="READY" else 1

if __name__=="__main__":sys.exit(main())
