"""Daily Warm-Ups: Reading (PDF) -> data/dwu.json + matnlar/daily-warm-up/*.txt

    python -I tools/kitob_dwu.py "D:/Reading/Nonfiction and fiction.pdf"

Har sahifa: sarlavha, matn, "Warm-Up N", bo'lim nomi, 4 ta variantli savol. Javoblar kitob oxiridagi kalitdan olinadi.
"""
import io, json, os, re, sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "materiallar", "kitoblar", "Daily Warm-Ups Reading.pdf")


def fix(t):
    t = re.sub(r"(?<=\w)\ufffd(?=(?:s|t|re|ve|ll|d|m)\b)|(?<=s)\ufffd(?=\s)", "\u2019", t)
    return t.replace("\ufffd", '"').replace("\u00a0", " ")


def one(s):
    return re.sub(r"\s+", " ", s).strip()


JUNK = re.compile(r"Teacher Created Resources|#3487 Daily Warm-Ups|^\s*\d{1,3}\s*$")
d = pymupdf.open(SRC)

# javoblar kaliti: bosma sahifa raqami -> harflar
key = {}
tail = fix("\n".join(d[i].get_text() for i in range(len(d) - 12, len(d))))
for m in re.finditer(r"Page\s+(\d+)\s+[^\n]*\n((?:\s*\d\.\s*[a-d]\s*\n?)+)", tail):
    key[int(m.group(1))] = re.findall(r"\d\.\s*([a-d])", m.group(2))

tests, bad = [], []
for i, page in enumerate(d):
    text = fix(page.get_text())
    if not re.search(r"(?m)^Warm-Up \d+", text) or not re.search(r"(?i)story questions", text):
        continue
    lines = [l for l in text.split("\n") if l.strip() and not JUNK.search(l)]
    page_blocks = page.get_text("blocks")
    if re.match(r"(?i)story questions", one(lines[0])):      # matn qatlamida savollar sarlavhadan oldin kelgan sahifa
        k = next(n for n, b in enumerate(page_blocks) if "Teacher Created" in b[4] or "Daily Warm-Ups" in b[4])
        page_blocks = page_blocks[k:] + page_blocks[:k]
        text = fix(chr(10).join(b[4] for b in page_blocks if b[6] == 0))
        lines = [l for l in text.split(chr(10)) if l.strip() and not JUNK.search(l)]
    title = one(lines[0])
    if title.isupper():
        title = title.title()
    cat = re.search(r"(?m)^(Nonfiction|Fiction):\s*(.+)$", text)
    num = int(re.search(r"(?m)^Warm-Up (\d+)", text).group(1))
    # matn: sarlavha bilan "Warm-Up" orasidagi bloklar (har blok bitta abzas)
    blocks = [b for b in page_blocks if b[6] == 0]
    paras, on = [], False
    for b in blocks:
        t = "\n".join(l for l in fix(b[4]).split("\n") if l.strip() and not JUNK.search(l))
        if not t.strip():
            continue
        if t.strip().startswith("Warm-Up") or re.match(r"(?i)story questions", t.strip()):
            break
        if not on:
            on = True
            rest = t.strip().split("\n", 1)
            if one(rest[0]).lower() == title.lower():
                t = rest[1] if len(rest) > 1 else ""
        t = one(re.sub(r"(?<=\w)-\s*\n\s*", "-", t))
        if t:
            paras.append(t)
    # savollar
    body = re.split(r"(?i)story questions", text, 1)[1]
    parts = re.split(r"(?m)^\s*([1-9])\.\s+", body)
    qs = []
    for n, blk in zip(parts[1::2], parts[2::2]):
        blk = " " + one(blk) + " "
        opts = {}
        for m in re.finditer(r"\s([a-d])\.\s+(.*?)(?=\s[a-d]\.\s|\s*$)", blk):
            k = m.group(1)
            if k in opts:                      # kitobdagi xato: harf takrorlangan, bo'sh qolgan harfga beriladi
                k = next(x for x in "abcd" if x not in opts)
            opts[k] = m.group(2).strip()
        qt = one(re.split(r"\s[a-d]\.\s", blk, 1)[0])
        qs.append({"n": n, "qt": qt, "o": opts})
    ans = key.get(i, [])
    for q, a in zip(qs, ans):
        q["a"] = a
    if len(qs) != 4 or len(ans) != len(qs) or any(len(q["o"]) != 4 for q in qs) or len(paras) < 1 or sum(map(len, paras)) < 200:
        bad.append((i, title, len(qs), len(ans), [len(q["o"]) for q in qs], len(paras)))
    tests.append({"id": "d%d" % i, "b": "dwu", "p": "nf" if cat.group(1) == "Nonfiction" else "fi", "sec": one(cat.group(2)),
                  "wn": num, "t": title, "px": "\n\n".join(paras), "q": [q for q in qs if q.get("a")]})

for n, t in enumerate(tests, 1):
    t["no"] = n
os.makedirs(os.path.join(R, "data"), exist_ok=True)
json.dump(tests, io.open(os.path.join(R, "data", "dwu.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
out = os.path.join(R, "matnlar", "daily-warm-up")
os.makedirs(out, exist_ok=True)
for t in tests:
    name = "%03d - %s.txt" % (t["no"], re.sub(r'[<>:"/\\|?*]', "", t["t"]))
    body = [t["t"], "%s: %s, Warm-Up %d" % ("Nonfiction" if t["p"] == "nf" else "Fiction", t["sec"], t["wn"]), "", t["px"], ""]
    for q in t["q"]:
        body += ["%s. %s" % (q["n"], q["qt"])] + ["   %s. %s" % (k, v) for k, v in sorted(q["o"].items())] + ["   Answer: " + q["a"], ""]
    io.open(os.path.join(out, name), "w", encoding="utf-8", newline="\n").write("\n".join(body))
print("matn:", len(tests), "| kalit:", len(key), "| savol:", sum(len(t["q"]) for t in tests))
secs = {}
for t in tests:
    secs.setdefault((t["p"], t["sec"]), 0); secs[(t["p"], t["sec"])] += 1
print(secs)
print("abzas/matn o'rtacha:", sum(t["px"].count("\n\n") + 1 for t in tests) / max(1, len(tests)))
print("muammoli:", len(bad), bad[:12])
