"""Thematic PDF'larining butun matni o'zgartirilmagan holda: matnlar/asl/*.txt va resurs-kitob.js

    python -I tools/matn_asl.py ["D:/Reading/IELTS thematic"]

PDF'dan chiqqan matn tahrirlanmaydi: qator va sahifa tartibi saqlanadi.
"""
import glob, io, json, os, re, sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else "D:/Reading/IELTS thematic"
out = os.path.join(R, "matnlar", "asl")
os.makedirs(out, exist_ok=True)
kitob, testlar, bosh = [], [], []
for f in sorted(glob.glob(os.path.join(SRC, "*.pdf"))):
    name = os.path.splitext(os.path.basename(f))[0]
    pages = [p.get_text() for p in pymupdf.open(f)]
    if not "".join(pages).strip():
        bosh.append(name); continue
    body = "".join("===== %d-sahifa =====\n%s\n" % (i + 1, t) for i, t in enumerate(pages))
    io.open(os.path.join(out, name + ".txt"), "w", encoding="utf-8", newline="\n").write(body)
    if "FRAGMENT" in name:
        kitob = pages
    else:
        m = re.match(r"(?i)test[ _]*(\d+)", name)
        testlar.append([int(m.group(1)) if m else 0, re.sub(r"(?i)^test[ _]*\d+[ _]*", "", name).replace("_", " ").strip(), "".join(pages)])
testlar.sort()
s = json.dumps({"kitob": kitob, "testlar": testlar}, ensure_ascii=False, separators=(",", ":"))
io.open(os.path.join(R, "resurs-kitob.js"), "w", encoding="utf-8").write("window.KITOB=" + s + ";")
print("kitob sahifasi:", len(kitob), "| test matni:", len(testlar), "| matnsiz (skan) fayllar:", bosh, "| KB:", len(s) // 1024)
