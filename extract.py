import json, re, os

BOOKS = [
    # file, stage, gradeLabel, bookLabel, idx
    ("PEPXiaoXue3_1.json", "小学", "三年级", "三年级上册", 0),
    ("PEPXiaoXue3_2.json", "小学", "三年级", "三年级下册", 1),
    ("PEPXiaoXue4_1.json", "小学", "四年级", "四年级上册", 2),
    ("PEPXiaoXue4_2.json", "小学", "四年级", "四年级下册", 3),
    ("PEPXiaoXue5_1.json", "小学", "五年级", "五年级上册", 4),
    ("PEPXiaoXue5_2.json", "小学", "五年级", "五年级下册", 5),
    ("PEPXiaoXue6_1.json", "小学", "六年级", "六年级上册", 6),
    ("PEPXiaoXue6_2.json", "小学", "六年级", "六年级下册", 7),
    ("PEPChuZhong7_1.json", "初中", "七年级", "七年级上册", 8),
    ("PEPChuZhong7_2.json", "初中", "七年级", "七年级下册", 9),
    ("PEPChuZhong8_1.json", "初中", "八年级", "八年级上册", 10),
    ("PEPChuZhong8_2.json", "初中", "八年级", "八年级下册", 11),
    ("PEPChuZhong9_1.json", "初中", "九年级", "九年级全一册", 12),
    ("PEPGaoZhong_1.json", "高中", "高一", "必修第一册", 13),
    ("PEPGaoZhong_2.json", "高中", "高一", "必修第二册", 14),
    ("PEPGaoZhong_3.json", "高中", "高二", "必修第三册", 15),
    ("PEPGaoZhong_4.json", "高中", "高二", "必修第四册", 16),
    ("PEPGaoZhong_5.json", "高中", "高二", "必修第五册", 17),
    ("PEPGaoZhong_6.json", "高中", "高三", "选修第六册", 18),
    ("PEPGaoZhong_7.json", "高中", "高三", "选修第七册", 19),
    ("PEPGaoZhong_8.json", "高中", "高三", "选修第八册", 20),
    ("PEPGaoZhong_9.json", "高中", "高三", "选修第九册", 21),
    ("PEPGaoZhong_10.json", "高中", "高三", "选修第十册", 22),
    ("PEPGaoZhong_11.json", "高中", "高三", "选修第十一册", 23),
]

def clean_phone(s):
    if not s: return ""
    s = s.split(";")[0].strip()
    s = s.replace("'", "ˈ")
    return s.strip("/ ")

def first_sentence(w):
    sc = w.get("content", {}) or {}
    ss = ((sc.get("sentence") or {}).get("sentences")) or []
    if not ss: return "", ""
    # prefer a sentence with Chinese, shortest reasonable
    cand = [s for s in ss if s.get("sContent") and s.get("sCn")]
    if not cand: cand = [s for s in ss if s.get("sContent")]
    if not cand: return "", ""
    best = min(cand, key=lambda s: len(s.get("sContent", "")))
    return best.get("sContent", "").strip(), (best.get("sCn") or "").strip()

def phrases(w):
    sc = w.get("content", {}) or {}
    pp = ((sc.get("phrase") or {}).get("phrases")) or []
    out = []
    for p in pp[:2]:
        en, cn = p.get("pContent","").strip(), p.get("pCn","").strip()
        if en and cn: out.append(en + "｜" + cn)
    return out

records = []
seen = set()
stats = []
for fname, stage, grade, book, idx in BOOKS:
    path = os.path.join("rawx", fname)
    lines = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    added = 0
    for line in lines:
        word = line.get("content", {}).get("word", {})
        head = (line.get("headWord") or "").strip()
        if not head: continue
        key = head.lower()
        if key in seen: continue
        info = word.get("content", {}) or {}
        trans = info.get("trans") or []
        cn, pos, en = "", "", ""
        for t in trans:
            if t.get("tranCn"):
                cn = t.get("tranCn").strip()
                pos = (t.get("pos") or "").strip()
                en = (t.get("tranOther") or "").strip()
                break
        if not cn and not en: continue
        ex, excn = first_sentence(word)
        rec = {
            "w": head, "uk": clean_phone(info.get("ukphone")), "us": clean_phone(info.get("usphone")),
            "pos": pos, "cn": cn, "en": en[:160], "ex": ex[:150], "exc": excn[:120],
            "p": phrases(word), "b": idx, "r": line.get("wordRank", 0)
        }
        records.append(rec)
        seen.add(key)
        added += 1
    stats.append((book, len(lines), added))

out = {"books": [{"stage": s, "grade": g, "book": b} for _, s, g, b, _ in BOOKS], "words": records}
json.dump(out, open("build/words.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for s in stats: print(s)
print("unique total:", len(records))
print("size MB:", round(os.path.getsize("build/words.json")/1e6, 2))
