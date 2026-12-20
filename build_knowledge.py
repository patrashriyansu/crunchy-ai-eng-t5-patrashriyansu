"""Create a compact, public Python API reference for the capstone."""
import json
import re
from pathlib import Path
root=Path(__file__).resolve().parent
source=root.parent/"crunchy-ai-eng-t3-patrashriyansu"/"corpus.json"
docs=json.loads(source.read_text(encoding="utf-8"))
selected={"json":["dumps","loads","dump","load"],"hashlib":["sha256","sha512","md5"],
          "pathlib":["Path","PurePath"],"tempfile":["TemporaryDirectory","NamedTemporaryFile"],
          "math":["sqrt","floor","ceil"],"statistics":["mean","median","mode"],
          "random":["choice","shuffle","sample"],"uuid":["uuid4","uuid5"],
          "csv":["DictReader","DictWriter"],"datetime":["date","datetime","timedelta"],
          "functools":["cache","lru_cache"],"collections":["Counter","deque"],
          "re":["compile","search","match"],"urllib.parse":["urlsplit","urlparse"],
          "shutil":["copy2","copy"],"heapq":["heappop","heappush"],
          "itertools":["pairwise","chain"],"base64":["b64encode","b64decode"]}
rows=[]
for doc in docs:
    for symbol in selected.get(doc["id"],[]):
        marker=doc["id"]+"."+symbol+"\n"
        for section in doc["text"].split("\n\n"):
            if section.startswith(marker):
                rows.append({"id":doc["id"]+"."+symbol,"text":section[len(marker):][:650]})
                break
(root/"knowledge.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
print(len(rows))
