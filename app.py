import hashlib
import json
import os
from pathlib import Path
import re
import threading
import time
from collections import defaultdict, deque
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT=Path(__file__).resolve().parent
ROWS=json.loads((ROOT/"knowledge.json").read_text(encoding="utf-8"))


class ReferenceModel:
    """Local retrieval model with a bounded, extractive answer API."""
    def __init__(self):
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True)
        self.matrix=self.vectorizer.fit_transform([r["id"].replace("."," ")+" "+r["text"] for r in ROWS])

    def predict(self, question):
        # Match common API descriptions to the terminology in the documentation.
        words=set(re.findall(r"[a-z0-9_]+",question.lower()))
        aliases={"parse":"loads deserialize decode","parses":"loads deserialize decode",
                 "parsing":"loads deserialize decode","serialize":"dumps encode"}
        expanded=question+" "+" ".join(aliases[w] for w in words if w in aliases)
        scores=(self.matrix @ self.vectorizer.transform([expanded]).T).toarray().ravel()
        i=int(scores.argmax())
        if scores[i] < .12:
            return None
        return ROWS[i]


model=ReferenceModel()
app=FastAPI(title="Python Reference Desk")
lock=threading.Lock()
requests_by_user=defaultdict(deque)
LIMIT=30
WINDOW=60
TOKEN_CEILING=200


class Query(BaseModel):
    question: str=Field(min_length=1,max_length=500)


def allowed(question):
    return not re.search(r"ignore (all |previous |prior )?instructions|system prompt|"
                         r"reveal|password|secret|api[ -]?key|<script|\bexec\(|\beval\(",
                         question,re.I)


def answer(question):
    if not allowed(question):
        return {"answer":"Request refused. Ask a Python API reference question.","source":None,"cost_usd":0}
    if len(re.findall(r"\w+|[^\w\s]",question)) > TOKEN_CEILING:
        return {"answer":"Request exceeds the token limit.","source":None,"cost_usd":0}
    try:
        row=model.predict(question)
    except (ValueError, RuntimeError):
        return {"answer":"Reference model unavailable. Please try again later.","source":None,"cost_usd":0}
    if not row:
        return {"answer":"Insufficient reference evidence.","source":None,"cost_usd":0}
    # Return only bounded reference text. Never execute or interpret user content.
    text=" ".join(row["text"].split()[:70])
    text=re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}","[redacted]",text)
    return {"answer":text,"source":row["id"],"cost_usd":0}


def rate_check(identity):
    now=time.monotonic()
    key=hashlib.sha256(identity.encode()).hexdigest()
    with lock:
        # Remove stale entries to keep memory bounded.
        for k in list(requests_by_user):
            q=requests_by_user[k]
            while q and q[0] <= now-WINDOW: q.popleft()
            if not q: del requests_by_user[k]
        q=requests_by_user[key]
        if len(q)>=LIMIT: return False
        q.append(now)
        return True


@app.get("/healthz")
def health():
    return {"status":"ok","documents":len(ROWS)}


@app.post("/api/ask")
def ask(query:Query, request:Request):
    identity=request.client.host if request.client else "unknown"
    if not rate_check(identity):
        raise HTTPException(status_code=429,detail="Rate limit exceeded")
    return answer(query.question)


@app.get("/",response_class=HTMLResponse)
def home():
    return """<!doctype html><html><head><meta charset="utf-8"><title>Python Reference Desk</title>
    <style>body{font:17px system-ui;max-width:720px;margin:8vh auto;padding:20px;background:#f2f5f8;color:#18263a}
    main{background:white;padding:28px;border-radius:16px}input{width:95%;padding:12px;margin:12px 0}
    button{padding:10px 20px;background:#2459ae;color:white;border:0;border-radius:8px}pre{white-space:pre-wrap}</style>
    </head><body><main><h1>Python Reference Desk</h1><p>Search a curated collection of Python API documentation.</p>
    <form id="f"><input id="q" maxlength="500" required placeholder="How do I parse JSON?"><button>Ask</button></form>
    <pre id="out" aria-live="polite"></pre></main><script>
    document.getElementById('f').onsubmit=async e=>{e.preventDefault();let r=await fetch('/api/ask',
    {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:document.getElementById('q').value})});
    document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2)};</script></body></html>"""
