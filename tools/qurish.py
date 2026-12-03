"""data/testlar.json + tools/shablon.html -> resurs.html (oflayn ochiladigan bitta fayl).

    python -I tools/ajrat.py
    python -I tools/lugat.py
    python -I tools/qurish.py
"""
import base64, gzip, glob, io, json, os, re
from urllib.parse import quote

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(io.open(os.path.join(R, "data", "testlar.json"), encoding="utf-8"))
pdf = {int(re.match(r"(\d+)", os.path.basename(p)).group(1)): os.path.relpath(p, R).replace("\\", "/")
       for p in glob.glob(os.path.join(R, "materiallar", "testlar", "*", "*.pdf"))}
for t in data:
    t["pdf"] = quote(pdf[t["id"]])
data.sort(key=lambda t: t["id"])
for t in data:
    t["b"] = "ielts"
dwu = os.path.join(R, "data", "dwu.json")
if os.path.exists(dwu):
    data = json.load(io.open(dwu, encoding="utf-8")) + data
for f in sorted(glob.glob(os.path.join(R, "data", "tahlil", "chiqish_*.json"))):   # Daily Warm-Up savollari tahlili
    th = json.load(io.open(f, encoding="utf-8"))
    for t in data:
        for q in t["q"] if t["id"] in th else []:
            q.update({k: v for k, v in th[t["id"]].get(str(q["n"]), {}).items() if k in ("s", "k", "e", "w")})
toliq = os.path.join(R, "data", "ielts_matn.json")
if os.path.exists(toliq):                     # to'liq matnli IELTS testlari
    tm = json.load(io.open(toliq, encoding="utf-8"))
    for t in data:
        e = tm.get(str(t["id"])) if t["b"] == "ielts" else None
        if not e:
            continue
        t["full"], t["px"], t["ins"] = 1, e["px"], e["ins"]
        if e.get("img"):
            t["img"] = e["img"]
        for q in t["q"]:
            q.update(e["q"].get(str(q["n"]), {}))
            if e.get("ch"):
                q["ch"] = e["ch"]
rasm = os.path.join(R, "data", "dwu_rasm.json")
if os.path.exists(rasm):                      # rasmi bor matnlarga o'lcham belgisi (yo'llar resurs-rasm.js da)
    rm = json.load(io.open(rasm, encoding="utf-8"))
    for t in data:
        if str(t["id"]) in rm:
            t["im"] = [rm[str(t["id"])]["w"], rm[str(t["id"])]["h"]]
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
html = io.open(os.path.join(R, "tools", "shablon.html"), encoding="utf-8").read().replace("__DATA__", blob)
lugat = io.open(os.path.join(R, "data", "lugat.json"), encoding="utf-8").read().replace("<", "\u003c")
html = html.replace("__LUGAT__", lugat)
def siqilgan(name):                             # window.X={...} faylidagi JSON: gzip + base64
    p = os.path.join(R, name)
    j = io.open(p, encoding="utf-8").read() if os.path.exists(p) else "x={}"
    j = j[j.index("=") + 1:].strip().rstrip(";")
    json.loads(j)
    return base64.b64encode(gzip.compress(j.encode("utf-8"), 9, mtime=0)).decode()


html = html.replace("__RASM__", siqilgan("resurs-rasm.js")).replace("__KITOB__", siqilgan("resurs-kitob.js"))
io.open(os.path.join(R, "resurs.html"), "w", encoding="utf-8", newline="\n").write(html)
print("resurs.html:", len(html) // 1024, "KB,", len(data), "test,", sum(len(t["q"]) for t in data), "savol")
