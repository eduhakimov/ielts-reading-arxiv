"""Daily Warm-Ups PDF'idagi vektor rasmlar -> data/dwu_rasm.json (mavzu rangiga bo'yaladigan SVG yo'llari).

    python -I tools/rasm_dwu.py ["kitob.pdf"]

Har rasm: {"w":..,"h":..,"p":[[tur, d], ...]}; tur: 0 = fon rangi (oq), 1 = to'q, 2 = och kulrang, 3 = o'rta kulrang, 4 = chiziq.
Koordinatalar 0.5 pt aniqlikda butun son qilib saqlanadi (viewBox ikki barobar kattalashtirilgan).
"""
import io, json, os, sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "materiallar", "kitoblar", "Daily Warm-Ups Reading.pdf")
TOP, BOTTOM, K = 112, 399, 2

d = pymupdf.open(SRC)
tests = json.load(io.open(os.path.join(R, "data", "dwu.json"), encoding="utf-8"))
out, sizes = {}, []
for t in tests:
    page = d[int(t["id"][1:])]
    dr = [x for x in page.get_drawings() if x["rect"].width < 300 and x["rect"].y0 >= TOP and x["rect"].y1 <= BOTTOM and x["rect"].width + x["rect"].height > 0.5]
    # to'dalarga ajratish: matn ostidagi chiziq kabi yakka mayda shakllar tashlanadi
    cl = []
    for x in dr:
        r = pymupdf.Rect(x["rect"]); hit = [c for c in cl if (c[0] + (-9, -9, 9, 9)).intersects(r)]
        for c in hit:
            r |= c[0]; cl.remove(c)
        cl.append([r, sum(c[1] for c in hit) + 1])
    ok = [c[0] for c in cl if c[1] >= 4 or c[0].width * c[0].height > 900]
    dr = [x for x in dr if any(c.contains(x["rect"]) for c in ok)]
    if len(dr) < 8:
        continue
    x0 = min(x["rect"].x0 for x in dr); y0 = min(x["rect"].y0 for x in dr)
    x1 = max(x["rect"].x1 for x in dr); y1 = max(x["rect"].y1 for x in dr)
    if x1 - x0 < 30 or y1 - y0 < 30:
        continue
    g = lambda p: (round((p.x - x0) * K), round((p.y - y0) * K))
    cur = [0, 0]
    def f(p, move=True):
        a, b = g(p); o = "%d %d" % (a - cur[0], b - cur[1])
        if move: cur[0], cur[1] = a, b
        return o.replace(" -", "-")
    paths = []
    for x in dr:
        seg, last = [], None
        fill = x.get('fill')
        if fill is None: tur = 4
        else:
            gr = sum(fill) / len(fill)
            tur = 0 if gr > 0.95 else 2 if gr > 0.7 else 3 if gr > 0.3 else 1
        if not (paths and paths[-1][0] == tur): cur[0] = cur[1] = 0
        for it in x["items"]:
            if it[0] == "l":
                if last is None or abs(it[1] - last) > 0.01: seg.append("m" + f(it[1]))
                seg.append("l" + f(it[2])); last = it[2]
            elif it[0] == "c":
                if last is None or abs(it[1] - last) > 0.01: seg.append("m" + f(it[1]))
                seg.append("c" + f(it[2], 0) + " " + f(it[3], 0) + " " + f(it[4])); last = it[4]
            elif it[0] == "re":
                r = it[1]
                seg.append("m%sl%sl%sl%sl%s" % (f(r.tl), f(r.tr), f(r.br), f(r.bl), f(r.tl))); last = None
            elif it[0] == "qu":
                q = it[1]
                seg.append("m%sl%sl%sl%sl%s" % (f(q.ul), f(q.ur), f(q.lr), f(q.ll), f(q.ul))); last = None
        if not seg:
            continue
        d1 = "".join(seg).replace(" -", "-")
        if paths and paths[-1][0] == tur: paths[-1][1] += d1
        else: paths.append([tur, d1])
    out[t["id"]] = {"bb": [round(x0), round(y0), round(x1), round(y1)], "w": round((x1 - x0) * K), "h": round((y1 - y0) * K), "p": paths}
    sizes.append((x1 - x0, y1 - y0, len(paths)))
s = json.dumps(out, separators=(",", ":"))
io.open(os.path.join(R, "data", "dwu_rasm.json"), "w", encoding="utf-8").write(s)
io.open(os.path.join(R, "resurs-rasm.js"), "w", encoding="utf-8").write("window.RASM=" + s + ";")
print("rasm:", len(out), "/", len(tests), "| hajm KB:", len(s) // 1024)
print("eni min/max:", round(min(a for a, _, _ in sizes)), round(max(a for a, _, _ in sizes)), "| bo'yi:", round(min(b for _, b, _ in sizes)), round(max(b for _, b, _ in sizes)))
# tekshirish uchun: bir nechta rasmni PDF'dan kesib, bitta varaqqa joylash
if len(sys.argv) > 2:
    sheet = pymupdf.open(); pg = sheet.new_page(width=900, height=620)
    for n, t in enumerate(tests[i] for i in (0, 20, 45, 70, 80, 100, 125, 150)):
        im = out.get(t["id"])
        if not im: continue
        src = d[int(t["id"][1:])]
        clip = pymupdf.Rect(*im["bb"])
        cell = pymupdf.Rect(10 + (n % 4) * 222, 10 + (n // 4) * 305, 222 + (n % 4) * 222, 300 + (n // 4) * 305)
        pg.show_pdf_page(cell, d, int(t["id"][1:]), clip=clip)
    pg.get_pixmap(dpi=80).save(sys.argv[2])
