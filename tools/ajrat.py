"""materiallar/testlar/*.pdf -> data/testlar.json (javob, tayanch gap, kalit so'z, joyi, izoh).

    python -I tools/ajrat.py
"""
import collections, glob, io, json, os, re, sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
R = r"D:\Bahtiyor\ielts-reading-arxiv" if "__file__" not in globals() else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BOSH = re.compile(r"(?im)^[ \t]*(?:Questions?|Q)[ \t]*[:№#\-]?[ \t]*(\d{1,2})(?!\d)(?:[ \t]*(?:-|–|—|and|&|,|to)[ \t]*(?:Questions?[ \t]*)?(\d{1,2}))?[ \t]*[:.)]?[ \t]*([^\n]{0,90}?)[ \t]*(?=\n?\s*(?:Correct[ \t]+)?Answers?\b)")
BELGI = [
    ("a", r"(?:Correct[ \t]+)?Answers?[ \t]*(?:\([^)\n]*\))?[ \t]*:"),
    ("s", r"Supporting[ \t]+(?:sentences?|statements?)[ \t]*:?"),
    ("kl", r"Key[ \t]*words?[ \t]+locations?[ \t]*:?"),
    ("k", r"Key[ \t]*words?[ \t]*:"),
    ("e", r"Explanations?[ \t]*:"),
]
BELGI_RE = re.compile(r"(?im)^[ \t]*(?:" + "|".join("(?P<%s>%s)" % b for b in BELGI) + ")")


def matn(path):
    with pymupdf.open(path) as d:
        t = "\n".join(p.get_text() for p in d)
    t = re.sub(r"[\ufffd\u00ad\u0002][ \t]*\n", "", t)      # qator oxiridagi bo'g'in ko'chirish
    t = t.replace("\u00a0", " ").replace("\u200b", "")
    t = re.sub(r"(?m)^[ \t]*\d{1,2}[ \t]*\n(?=[ \t]*(?:TEST\b|Questions?\b))", "", t)
    return t


def toza(s):
    s = re.sub(r"(?<=\w)\ufffd(?=(?:s|t|re|ve|ll|d|m)\b)|(?<=s)\ufffd(?=\s)", "\u2019", s or "").replace("\ufffd", '"')
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(?:\s+\d{1,2})?\s+TEST\s*$", "", s)
    return s.strip(" \t:")


HEADL = re.compile(r"^(?:Questions?|Q)\s*[:№#]?\s*\d{1,2}\b.{0,60}$", re.I)
LAB = re.compile(r"^((?:Correct\s+)?Answers?\s*(?:\([^)\n]*\))?\s*:|Supporting\s+(?:sentences?|statements?)\s*:?|Key\s*words?\s+locations?\s*:?|Key\s*words?\s*:|Explanations?\s*:)\s*(.*)$", re.I)


def reflow(t):
    """PDF qatorlarini o'qishga qulay matnga aylantiradi: sarlavha va belgilar alohida qatorda."""
    t = re.sub(r"(?<=\w)\ufffd(?=(?:s|t|re|ve|ll|d|m)\b)|(?<=s)\ufffd(?=\s)", "\u2019", t).replace("\ufffd", '"')
    out, fresh = [], True
    for line in t.split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        m = LAB.match(line)
        if HEADL.match(line):
            out.append(""); out.append(line); fresh = True
        elif m:
            if len(m.group(2)) < 45 and m.group(1).lower().lstrip("correct ").startswith("answer"):
                out.append(line); fresh = True
            else:
                out.append(m.group(1).strip()); fresh = True
                if m.group(2):
                    out.append(m.group(2)); fresh = False
        elif fresh or not out:
            out.append(line); fresh = False
        else:
            out[-1] += " " + line
    return "\n".join(out).strip()


def savollar(t):
    heads = list(BOSH.finditer(t))
    out = []
    for i, m in enumerate(heads):
        blok = t[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(t)]
        marks = list(BELGI_RE.finditer(blok))
        f = {}
        for j, mk in enumerate(marks):
            qism = blok[mk.end(): marks[j + 1].start() if j + 1 < len(marks) else len(blok)]
            f.setdefault(mk.lastgroup, toza(qism))
        n1 = int(m.group(1)); n2 = int(m.group(2)) if m.group(2) else None
        q = {"n": str(n1) if not n2 else "%d-%d" % (n1, n2)}
        q.update({k: v for k, v in f.items() if v})
        sub = toza(m.group(3)).strip(" .)-–")
        if sub: q["h"] = sub
        out.append((n1, n2 or n1, q))
    return out


def main():
    testlar, muammo = [], collections.defaultdict(list)
    for p in sorted(glob.glob(os.path.join(R, "materiallar", "testlar", "*", "*.pdf"))):
        nom = os.path.basename(p)[:-4]
        m = re.match(r"(\d+) - (.*)", nom)
        num, title = int(m.group(1)), m.group(2)
        raw = matn(p); qs = savollar(raw); x = reflow(raw)
        os.makedirs(os.path.join(R, "matnlar"), exist_ok=True)
        io.open(os.path.join(R, "matnlar", nom + ".txt"), "w", encoding="utf-8", newline=chr(10)).write(x + chr(10))
        qamrov = [i for a, b, _ in qs for i in range(a, b + 1)]
        if not qs:
            muammo["savol topilmadi"].append(num)
        else:
            yoq = [i for i in range(min(qamrov), max(qamrov) + 1) if i not in qamrov]
            if yoq: muammo["raqam uzilgan"].append((num, yoq[:6]))
            if len(qamrov) != len(set(qamrov)): muammo["takror raqam"].append(num)
            if any(not q.get("a") for _, _, q in qs): muammo["javobsiz savol"].append((num, [q["n"] for _, _, q in qs if not q.get("a")][:5]))
            uzun = [q["n"] for _, _, q in qs if len(q.get("a", "")) > 80]
            if uzun: muammo["juda uzun javob"].append((num, uzun[:5]))
        testlar.append({"id": num, "t": title, "q": [q for _, _, q in qs], "x": x})
    os.makedirs(os.path.join(R, "data"), exist_ok=True)
    json.dump(testlar, io.open(os.path.join(R, "data", "testlar.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    n = sum(len(x["q"]) for x in testlar)
    print("test:", len(testlar), "| savol:", n)
    print("maydon qamrovi:", {k: sum(bool(q.get(k)) for x in testlar for q in x["q"]) for k in ("a", "s", "k", "kl", "e")})
    c = sorted(len(x["q"]) for x in testlar); print("testdagi savol: min", c[0], "median", c[len(c) // 2], "max", c[-1])
    for k, v in muammo.items():
        print(k, len(v), v[:10])


main()
