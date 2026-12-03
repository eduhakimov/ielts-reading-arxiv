# IELTS Reading arxivi (shaxsiy)

Shaxsiy o'quv foydalanishi uchun yopiq arxiv. Manba: Telegram kanali "Thematic IELTS reading answers".
Materiallarning mualliflik huquqi asl egalariga tegishli: repo ochiq qilinmaydi va qayta tarqatilmaydi.

## Tarkib

200 ta test (PDF) va 5 ta qo'shimcha fayl. To'liq ro'yxat: [ROYXAT.md](ROYXAT.md).

- `materiallar/testlar/` – testlar, 50 tadan papkaga bo'lingan
- `materiallar/boshqa/` – javob varaqalari va FRAGMENT to'plami

2026-12-03 da kanal fayllaridan qo'lda yig'ilgan nusxadan import qilingan.

## Mashqxona (resurs.html)

`resurs.html` faylini brauzerda oching. Mashq va imtihon rejimlari, test oldidan kalit so'zlar,
so'z tarjimasi va sinonimlari (test boshlanishidan oldin tanlanadi), xato tahlili, xatolar daftari,
so'z kartochkalari. Natijalar faqat shu brauzerda saqlanadi.

Qayta yig'ish: `python -I tools/ajrat.py`, `python -I tools/lugat.py`, `python -I tools/qurish.py`.
Tarjimalar: Lingvix lug'ati va `data/qoshimcha.tsv`; sinonimlar: Open English WordNet (CC BY 4.0).

matnlar/ papkasida har bir test PDF'ining matn nusxasi bor (tools/ajrat.py yaratadi); mashqxona test yakunida shu matnni ko'rsatadi.

Kitoblar: 1) Daily Warm-Up (tools/kitob_dwu.py, Nonfiction va Fiction qismlari), 2) IELTS Thematic (tools/ajrat.py, savol turi bo'yicha qismlar).
Qayta yig'ish tartibi: kitob_dwu.py, ajrat.py, lugat.py, qurish.py.

## Rasmlar va dizayn

- `python -I tools/rasm_dwu.py` kitob PDF ichidagi vektor rasmlarni `data/dwu_rasm.json` va `resurs-rasm.js` ga chiqaradi (oraliq fayl). Keyin `tools/qurish.py`: u rasmlarni siqib `resurs.html` ichiga joylaydi.
- Dizayn asosiy sayt (eduhakimov.github.io) tokenlari bilan: Manrope/Unbounded, to'q sariq urg'u, yuqori menyu (telefonda pastki panel).
- Imtihon rejimida nusxalash, qo'yish, o'ng tugma yopiq; oynadan chiqilsa matn to'siladi. Brauzer ekran tasvirini to'liq taqiqlay olmaydi.

## To'liq testlar, asl matn va test oynasi

- `tools/kitob_ielts.py` Thematic kitobi parchasidan 13 ta testning passage, savol varag'i, savol va diagrammalarini `data/ielts_matn.json` va `matnlar/ielts-toliq/` ga oladi. Test 186, 36-savol javobi arxivdagi yopishib qolgan izohdan tozalangan.
- `tools/matn_asl.py` barcha PDF matnini tahrirlamasdan `matnlar/asl/` va `resurs-kitob.js` ga chiqaradi (saytda IELTS kitobi ichida "Asl matn"). 4 ta javob varaqasi skan, ularda matn yo'q.
- Qayta yig'ish tartibi: kitob_dwu.py, ajrat.py, rasm_dwu.py, kitob_ielts.py, matn_asl.py, lugat.py, qurish.py.
- `resurs.html` bitta faylning o'zi yetarli: rasm va asl matn uning ichida (gzip).
- Test oynasi: matn va savol yonma-yon, qaydlar, palitra, vaqt taqsimoti (matn, savol, variant). Vaqt o'lchovi kursor/barmoq turgan sohaga qarab taxminiy.
- Bosh sahifa: tugallanmagan testlar, Daily Warm-Up ikki kitob (Nonfiction, Fiction); tepada qidiruv ("/"), palitra va yorug'/qorong'i rejim (asosiy sayt bilan umumiy kalitlar); so'z oynasida yulduzcha va audio talaffuz.

