"""data/testlar.json + Lingvix lug'ati + Open English WordNet -> data/lugat.json.

    python -I tools/lugat.py      (ajrat.py dan keyin)

w:  so'z -> [tarjima, talaffuz, [sinonimlar]]
f:  matndagi shakl -> so'z (masalan "tossed" -> "toss")
tk: test raqami -> test oldidan tanishiladigan kalit so'zlar (javoblar kirmaydi)
q:  tarjimasi yo'q, lekin testlarda ko'p uchragan so'zlar (data/qoshimcha.tsv ga qo'shish uchun)
"""
import collections, io, json, os, re, sys
import wn
from wn.morphy import Morphy
from wordfreq import zipf_frequency

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEX = r"D:\Bahtiyor\lingvix-backup\public\data\lexicon.json"
STOP = set("""a an the and or of to in on at for with from by as is are was were be been being has have had
it its this that these those he she they them his her their we our you your i not no but if so than then there here
which who whom whose what when where why how also can could would should will may might must do does did done
one two three four five six seven eight nine ten first second third paragraph line lines section sentence passage
author writer states mentions explains says answer question correct hence thus however about into over more most
some any all each other such only very much many few same new own out up down after before between because while
yes true false given""".split())

def toza_uz(u):
    return re.sub(r"\s+", " ", (u or "").replace("ʻ", "'").replace("`", "'")).strip(" .;,")

# lug'at: Lingvix + qo'lda qo'shilganlar
uz, ipa = collections.OrderedDict(), {}
def qosh(en, u, p=""):
    k = re.sub(r"\([^)]*\)", " ", en or "").lower().replace("’", "'")
    k = re.sub(r"\s+", " ", k).strip(" .,!?")
    k = re.sub(r"^to (?=[a-z])", "", k)
    u = toza_uz(u)
    if not k or not u or len(k) > 40 or not re.match(r"^[a-z][a-z' \-]*$", k):
        return
    lst = uz.setdefault(k, [])
    if u.lower() not in (x.lower() for x in lst) and len(lst) < 3:
        lst.append(u)
    if p and k not in ipa:
        ipa[k] = p

qoshimcha = os.path.join(R, "data", "qoshimcha.tsv")
if os.path.exists(qoshimcha):
    for line in io.open(qoshimcha, encoding="utf-8"):
        a = line.rstrip("\n").split("\t")
        if len(a) >= 2:
            qosh(a[0], a[1])
for row in json.load(io.open(LEX, encoding="utf-8"))["w"]:
    qosh(row[0], row[1], row[2] if len(row) > 2 else "")

net = wn.Wordnet("oewn:2024")
morphy = Morphy()

def shakllar(t):
    out = [t]
    for forms in morphy(t).values():
        out += sorted(forms, key=len)
    if t.endswith("ly"):
        out.append(t[:-2])
    return list(dict.fromkeys(out))

def asos(t):
    c = shakllar(t)
    for x in c:
        if x in uz:
            return x
    for x in c[1:] + c[:1]:
        if net.words(x):
            return x
    return None

SYN = {}
def sinonim(w):
    if w not in SYN:
        out = []
        for ss in net.synsets(w)[:4]:
            for lem in ss.lemmas():
                s = lem.lower().replace("_", " ")
                if s != w and w not in s.split() and s not in out and re.match(r"^[a-z][a-z \-]*$", s) and zipf_frequency(s, "en") >= 3.0:
                    out.append(s)
        SYN[w] = out[:6]
    return SYN[w]

def sozlar(s):
    s = (s or "").replace("’", "'")
    return [re.sub(r"'s$", "", x).strip("'-") for x in re.findall(r"[a-z][a-z'\-]*", s.lower())]

tests = json.load(io.open(os.path.join(R, "data", "testlar.json"), encoding="utf-8"))
if os.path.exists(os.path.join(R, "data", "dwu.json")):
    tests = json.load(io.open(os.path.join(R, "data", "dwu.json"), encoding="utf-8")) + tests
tm = os.path.join(R, "data", "ielts_matn.json")
if os.path.exists(tm):                        # to'liq matnli testlarning passage va savollari ham lug'atga kiradi
    tm = json.load(io.open(tm, encoding="utf-8"))
    for t in tests:
        e = tm.get(str(t["id"]))
        if e:
            t["px"] = e["px"]
            for q in t["q"]:
                q.update(e["q"].get(str(q["n"]), {}))
forms, tk, yoq = {}, {}, collections.Counter()
for t in tests:
    javob = set()
    for q in t["q"]:
        for x in sozlar(q.get("a")):
            javob.add(x); javob.add(asos(x) or x)
    ball = collections.Counter()
    qlist = t["q"] + ([{"s": t["px"] + " " + " ".join(v for q in t["q"] for v in q.get("o", {}).values())}] if t.get("px") else [])
    for q in qlist:
        for field, vazn in (("k", 3), ("s", 1), ("qt", 2), ("a", 0), ("e", 0), ("h", 0), ("kl", 0)):
            for x in sozlar(q.get(field)):
                if len(x) < 3:
                    continue
                if x not in forms:
                    forms[x] = asos(x)
                b = forms[x]
                if vazn and b and x not in STOP and b not in STOP and b not in javob and x not in javob:
                    z = zipf_frequency(b, "en")
                    if 1.5 <= z <= 4.9:
                        if b in uz:
                            ball[b] += vazn * (6 - z)
                        elif vazn == 3:
                            yoq[b] += 1
    for x in sozlar(t["t"]):
        if len(x) >= 3 and x not in forms:
            forms[x] = asos(x)
    tk[t["id"]] = [w for w, _ in ball.most_common(18)]

# so'zlar: butun lug'at (ixtiyoriy so'zni qidirish uchun) + matnda uchraganlarning sinonimlari
used = {b for b in forms.values() if b}
w = {}
for k in set(uz) | used:
    u = "; ".join(uz.get(k, []))
    s = sinonim(k) if (k in used or " " not in k) else []
    if u or s:
        w[k] = [u, ipa.get(k, ""), s]
f = {x: b for x, b in forms.items() if b and b != x and b in w}
json.dump({"w": w, "f": f, "tk": tk}, io.open(os.path.join(R, "data", "lugat.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
kerak = [b for b in used if b not in STOP and zipf_frequency(b, "en") <= 4.9]
bor = sum(b in uz for b in kerak)
print("lug'at:", len(w), "so'z | testlardagi mazmunli so'zlar:", len(kerak), "tarjimasi bor:", bor)
print("kalit so'z/test: min", min(map(len, tk.values())), "o'rtacha", sum(map(len, tk.values())) // len(tk))
print("tarjimasiz kalit so'zlar:", len(yoq), "| 2+ marta:", sum(v >= 2 for v in yoq.values()))
io.open(os.path.join(R, "data", "tarjimasiz.txt"), "w", encoding="utf-8").write("\n".join(k for k, v in yoq.most_common() if v >= 2))
