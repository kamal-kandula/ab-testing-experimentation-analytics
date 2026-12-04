from __future__ import annotations
import math
from typing import Any

def validate_records(records: list[dict[str,Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    return [f"record[{i}] must be an object" for i,r in enumerate(records) if not isinstance(r,dict)]
def analyze(records: list[dict[str,Any]]) -> dict[str,Any]:
    groups={}
    for r in records:
        arm=str(r.get("variant",""))
        if arm not in {"control","treatment"}: continue
        bucket=groups.setdefault(arm,{"users":set(),"conversions":0})
        uid=r.get("user_id")
        if uid: bucket["users"].add(uid)
        if bool(r.get("converted")): bucket["conversions"]+=1
    if not all(k in groups and groups[k]["users"] for k in ("control","treatment")):
        return {"status":"insufficient_data","control":None,"treatment":None,"absolute_lift":None,"relative_lift":None}
    rates={k:groups[k]["conversions"]/len(groups[k]["users"]) for k in groups}
    c,t=rates["control"],rates["treatment"]
    return {"status":"calculated","control":{"users":len(groups['control']['users']),"conversion_rate":round(c,6)},"treatment":{"users":len(groups['treatment']['users']),"conversion_rate":round(t,6)},"absolute_lift":round(t-c,6),"relative_lift":round((t-c)/c,6) if c else None}

