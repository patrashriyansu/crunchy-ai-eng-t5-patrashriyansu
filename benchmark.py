from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import time
import numpy as np
from app import answer

def run(_):
    start=time.perf_counter()
    result=answer("How does json loads parse a string?")
    return (time.perf_counter()-start)*1000,result["cost_usd"]

with ThreadPoolExecutor(max_workers=8) as pool:
    rows=list(pool.map(run,range(100)))
times=[r[0] for r in rows]
report={"queries":len(rows),"workers":8,"p50_ms":float(np.percentile(times,50)),
        "p95_ms":float(np.percentile(times,95)),"api_cost_per_user_usd":sum(r[1] for r in rows),
        "budget_ms":1000,"scope":"local model calls, excludes network and cold start"}
Path(__file__).with_name("benchmark.json").write_text(json.dumps(report,indent=2))
print(report)
