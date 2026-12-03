"""Thematic IELTS kitobi parchasi (PDF) -> data/ielts_matn.json: passage matni, savol varag'i, savollar, diagrammalar.

    python -I tools/kitob_ielts.py "D:/Reading/IELTS thematic/Thematic IELTS Reading practice tests FRAGMENT.pdf"

Parchada 13 ta testning to'liq matni bor. To'liq kitob olinsa, PAGES ro'yxatini kengaytirish kifoya.
"""
import base64, io, json, os, re, sys
import pymupdf
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "materiallar", "qo'shimcha", "Thematic IELTS Reading practice tests FRAGMENT.pdf")
# test raqami: (matn sahifalari, savol sahifasi, tur)
PAGES = {1: ([6], 7, "note"), 2: ([8], 9, "note"), 19: ([10], 11, "tfng"), 20: ([12], 13, "tfng"), 39: ([14, 15], 16, "para"),
         40: ([17, 18], 19, "para"), 71: ([20], 21, "summary"), 72: ([22], 23, "summary"), 87: ([24, 25], 26, "mcq"),
         143: ([27], 28, "diagram"), 144: ([29], 30, "diagram"), 186: ([31], 32, "flow"), 187: ([33], 34, "diagram")}
TUZAT = {(186, "36"): "cluster"}                                   # arxivdagi javobga izoh yopishib qolgan
d = pymupdf.open(SRC)


def one(s):
    return re.sub(r"\s+", " ", s.replace("\u00ad", "")).strip()


def blocks(i):
    out = []
    for b in d[i].get_text("dict")["blocks"]:
        if b["type"]:
            continue
        lines = ["".join(s["text"] for s in l["spans"]) for l in b["lines"]]
        sp = b["lines"][0]["spans"][0]
        out.append((b["bbox"], sp["size"], sp["font"], lines))
    return out


def join(lines):
    s = ""
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if s.endswith("­"):
            s = s[:-1] + l
        else:
            s = s + l if s.endswith("-") and l[:1].islower() else (s + " " + l if s else l)
    return one(s)


def passage(pages):
    paras, foot, title = [], [], ""
    for i in pages:
        bl = [b for b in blocks(i) if b[0][1] < 700]
        # ustunlar: chap ustun, keyin o'ng ustun
        bl.sort(key=lambda b: (b[0][0] >= 245, b[0][1]))
        skip = False
        for box, size, font, lines in bl:
            t = join(lines)
            if not t or re.fullmatch(r"\d+", t):
                continue
            if size < 9:
                foot.append(t); continue
            if re.match(r"TEST\s*\d+|You should spend|Questions \d|Reading Passage", t) or (size >= 13 and t.isupper()):
                continue
            if t.startswith("[Note") or skip:
                skip = not t.endswith("]"); continue
            if not title and not paras and "Bold" in font + "" or (not title and not paras and "Italic" in font):
                title = t; continue
            new = re.match(r"^[A-J] (?=[A-Z‘'\"])", t) and "Bold" in font
            if paras and not new and not re.search(r"[.!?:][’'\"”)]*$", paras[-1]):
                paras[-1] = join([paras[-1], t])
            else:
                paras.append(t)
    for sub in ("during the English Civil War of the seventeenth century ", "New York City ", "tunnels in their territories "):
        if paras and paras[0].startswith(sub):          # sarlavha osti satri matnga yopishgan
            title, paras[0] = title + " " + sub.strip(), paras[0][len(sub):]
    body = ([title] if title else []) + paras + (["* " + one(" ".join(foot)).lstrip("* ")] if foot else [])
    return "\n\n".join(body)


def sheet(i):
    """Savol varag'i: sarlavha qatorlarisiz, o'qish tartibida."""
    bl = [b for b in blocks(i) if b[0][1] < 700]
    bl.sort(key=lambda b: (round(b[0][1] / 4), b[0][0]))
    out, bullet = [], False
    for box, size, font, lines in bl:
        t = "\n".join(one(l) for l in lines if one(l))
        if not t or re.match(r"(Cambridge IELTS|TEST\s*\d+)", t):
            continue
        if t == "●":
            bullet = True; continue
        if bullet:
            t, bullet = "• " + join(lines), False
        out.append(t)
    return out


def instr(parts):
    s = "\n".join(parts)
    s = re.sub(r"(?m)^([A-J])\n(?=[a-z])", r"\1. ", s)              # variantlar jadvali
    s = re.sub(r"(?m)^(TRUE|FALSE|NOT GIVEN)\n", r"\1: ", s)
    s = re.sub(r"\.{6,}|…{2,}\.?|\.+…[.…]*", "______", s)
    s = re.sub("[\uf0e0-\uf0ea]", "\u2193", s)                      # Wingdings strelkasi
    return s.replace("\u25cf\n", "\u2022 ").strip()


def picture(i):
    bl = [b for b in blocks(i) if "Write your answers" in " ".join(b[3])]
    top = bl[0][0][3] + 6
    r = d[i].rect
    pix = d[i].get_pixmap(dpi=140, clip=pymupdf.Rect(36, top, r.width - 36, 662), colorspace=pymupdf.csGRAY)
    im = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    bb = im.point(lambda v: 255 if v > 245 else 0).point(lambda v: 255 - v).getbbox()
    if bb:
        im = im.crop((max(0, bb[0] - 12), max(0, bb[1] - 12), min(im.width, bb[2] + 12), min(im.height, bb[3] + 12)))
    buf = io.BytesIO(); im.quantize(16).save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


old = {t["id"]: t for t in json.load(io.open(os.path.join(R, "data", "testlar.json"), encoding="utf-8"))}
out, bad = {}, []
for no, (pp, qp, kind) in PAGES.items():
    e = {"px": passage(pp), "q": {}}
    nums = [q["n"] for q in old[no]["q"]]
    text = "\n".join(d[qp].get_text().split("\n"))
    if kind in ("tfng", "para", "mcq"):
        marks = [m for m in re.finditer(r"(?m)^\s*(\d{1,2})[ \t]*\t\s*", text) if m.group(1) in nums]
        head = text[:marks[0].start()] if marks else text
        e["ins"] = instr([one(l) for l in head.split("\n") if one(l) and not re.match(r"\s*(\d+\s*$|Cambridge IELTS|TEST\s*\d)", l)])
        e["ins"] = re.sub(r"(?m)^(TRUE|FALSE|NOT GIVEN)\n", r"\1: ", e["ins"])
        for k, m in enumerate(marks):
            chunk = text[m.end(): marks[k + 1].start() if k + 1 < len(marks) else len(text)]
            q = {}
            if kind == "mcq":
                parts = re.split(r"(?m)^\s*([A-D])[ \t]*\t\s*", chunk)
                q["qt"] = one(parts[0])
                q["o"] = {a.lower(): one(re.sub(r"\n\s*\d{3}\s*$", "", b.strip())) for a, b in zip(parts[1::2], parts[2::2])}
                if len(q["o"]) != 4: bad.append((no, m.group(1), "variant", len(q["o"])))
            else:
                q["qt"] = one(re.sub(r"\n\s*\d{2,3}\s*$", "", chunk.strip()))
            e["q"][m.group(1)] = q
        if len(e["q"]) != len(nums): bad.append((no, "savol", len(e["q"]), len(nums)))
    else:
        parts = sheet(qp)
        if kind == "diagram":
            cut = next(k for k, p in enumerate(parts) if "Write your answers" in p)
            e["ins"] = instr(parts[:cut + 1]); e["img"] = picture(qp)
        else:
            e["ins"] = instr(parts)
    if kind == "tfng":
        e["ch"] = ["TRUE", "FALSE", "NOT GIVEN"]
    m = re.search(r"letters?,? A\s*[-–]\s*([B-J])", text)
    if kind in ("para", "summary") and m:
        e["ch"] = [chr(c) for c in range(65, ord(m.group(1)) + 1)]
    for (n, qn), a in TUZAT.items():
        if n == no: e["q"].setdefault(qn, {})["a"] = a
    if len(e["px"]) < 900: bad.append((no, "matn qisqa", len(e["px"])))
    out[str(no)] = e
    name = "%03d - %s.txt" % (no, re.sub(r'[<>:"/\\|?*]', "", old[no]["t"]))
    os.makedirs(os.path.join(R, "matnlar", "ielts-toliq"), exist_ok=True)
    body = [old[no]["t"], "", e["px"], "", "--- Savollar ---", e["ins"], ""]
    for qn, q in e["q"].items():
        if q.get("qt"): body += ["%s. %s" % (qn, q["qt"])] + ["   %s. %s" % (k.upper(), v) for k, v in sorted(q.get("o", {}).items())]
    io.open(os.path.join(R, "matnlar", "ielts-toliq", name), "w", encoding="utf-8", newline="\n").write("\n".join(body) + "\n")
json.dump(out, io.open(os.path.join(R, "data", "ielts_matn.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("to'liq test:", len(out), "| muammo:", bad)
for no in (19, 39, 87, 71):
    e = out[str(no)]
    print("=====", no, e.get("ch")); print(e["px"][:700]); print("..."); print(e["px"][-300:]); print("--- ins"); print(e["ins"][:600]); print(list(e["q"].items())[:2])
