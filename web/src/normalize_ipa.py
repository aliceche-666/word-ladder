"""词库音标规范化 v2.2
- 英式列：清洗源数据（ASCII 冒号、^ \ є 乱码、中文分隔符、'for v.' 注释、首尾残缺）
- 美式列：以 cmudict 为权威源全部重建，映射改为教材通用美音（AA→ɑː、AO→ɔː、EH→e、ER→ɜːr/ər、G→g），
  同形异音词用英式列做语义对齐择优
- 词形：折叠多余空格
用法: python3 normalize_ipa.py words_final.bak.json words_final.json
"""
import json, re, sys, difflib, cmudict

D = cmudict.dict()
V = 'aeiouæɑɒɔəɜɪʊʌ'


def fix_uk(s):
    if not s:
        return s
    s = s.strip()
    s = re.sub(r'^for\s+(v|n|adj|adv)\.\s*', '', s, flags=re.I)
    s = s.replace('\\', 'ɜ').replace('^', 'g').replace('є', 'e')
    s = s.replace('，', ' / ').replace('；', ' / ')
    s = s.replace(':', 'ː').replace('.', '').replace('ɛ', 'e').replace('ːː', 'ː')
    s = s.replace('ɚ', 'ər').replace('ɝ', 'ɜː').replace('ɒɪ', 'ɔɪ')
    # 逗号作次重音
    s = re.sub(r'(?<=[aeiouæɑɒɔəɜɪʊʌ]),(?=[bcdfghjklmnpqrstvwzʃʒθðŋ])', 'ˌ', s)
    parts = [p.strip() for p in s.split(' / ')]
    ok = [p for p in parts if p and not p.endswith('-') and re.search('[' + V + ']', p)]
    s = ' / '.join(ok) if ok else s
    # 去掉「同一读法重复拼接」的脏数据，如 ˈsɪnəmɑːˈsɪnəmə
    segs = s.split('ˈ')
    if len(segs) == 3 and difflib.SequenceMatcher(None, segs[1], segs[2]).ratio() > 0.7:
        s = 'ˈ' + segs[2]
    return re.sub(r'\s+', ' ', s).strip(' /')


def norm_fb(s):
    """无 cmudict 覆盖时对源美式音标做最小规范化"""
    if not s:
        return s
    s = s.replace('^', 'g').replace('є', 'e').replace('；', ' / ').replace('，', ' / ')
    s = s.replace(':', 'ː').replace('.', '').replace('ɛ', 'e')
    s = s.replace('ɝ', 'ɜːr').replace('ɚ', 'ər').replace('ɡ', 'g')
    s = s.replace('ɒɪ', 'ɔɪ').replace('ɔːɪ', 'ɔɪ').replace('ɑːɪ', 'aɪ')
    s = re.sub(r'ɒ', 'ɑː', s)
    s = re.sub(r'ɑ(?!ː)(?!ɪ)', 'ɑː', s)
    s = re.sub(r'ɔ(?!ː)(?!ɪ)', 'ɔː', s)
    s = s.replace('ɜːrr', 'ɜːr').replace('ːː', 'ː')
    return re.sub(r'\s+', ' ', s).strip(' / ')


def bre(ip):
    """美音粗转英式，仅供比对择优"""
    ip = ip.replace('ɚ', 'ə').replace('ɝ', 'ɜː')
    ip = re.sub(r'ɑːr', 'ɑː', ip); ip = re.sub(r'ɔːr', 'ɔː', ip); ip = re.sub(r'ɜːr', 'ɜː', ip)
    ip = re.sub(r'ər', 'ə', ip); ip = re.sub(r'ɪr', 'ɪə', ip)
    ip = re.sub(r'[eæ]r', 'eə', ip); ip = re.sub(r'ʊr', 'ʊə', ip)
    ip = ip.replace('oʊ', 'əʊ'); ip = re.sub(r'r', '', ip)
    return ip


def key(ip):
    ip = ip.replace('ˌ', '').replace(' ', '').replace('ɒ', 'ɑ')
    ip = ip.replace('ɑː', 'ɑ').replace('ɔː', 'ɔ')
    ip = ip.replace('əʊ', 'o').replace('oʊ', 'o')
    ip = ip.replace('iː', 'i').replace('uː', 'u').replace('ɜː', 'ɜ')
    return re.sub(r'r', '', ip)


def polish_ending(ip):
    """教材习惯：-ed/-es 的弱读记作 ɪd / ɪz；词尾非重读 u 记作 uː"""
    ip = re.sub(r'(?<=[tdszʃʒ])ə(?=d$)', 'ɪ', ip)
    ip = re.sub(r'(?<=[tdszʃʒ])ə(?=z$)', 'ɪ', ip)
    if ip.endswith('u'):
        ip = ip[:-1] + 'uː'
    if ip.endswith('ər') and len(ip) > 4:
        pass
    return ip


def cons(ip):
    ip = ip.split(' / ')[0].replace('ˈ', '').replace('ˌ', '').replace(' ', '').replace('ː', '')
    return re.sub(r'[aeiouæɑɒɔəɜɪʊʌ]', '', ip).replace('r', '')


def patch_uk_tail(w):
    """英式列源数据丢了词尾（复数/过去式），按美式列的辅音尾补齐"""
    uk, us = w['uk'], w['us']
    if not uk or not us:
        return uk
    cu, ca = cons(uk), cons(us)
    if cu == ca or not ca.startswith(cu):
        return uk
    extra = ca[len(cu):]
    if extra in ('z', 'd') and uk[-1:] in 'szʃʒtd':
        return uk + 'ɪ' + extra
    if extra in ('s', 'z', 't', 'd', 'st', 'ts', 'ks', 'nz', 'ŋz', 'lz', 'mz', 'zd'):
        return uk + extra
    return uk


def word_variants(p):
    if p in D:
        return D[p][:12]
    alt = p.replace("'", '')
    return D.get(alt, [])[:12]


def pick_us(text, uk):
    """逐词选读音变体，返回带空格的美式音标"""
    from us_ipa import _ipa
    uk_tokens = uk.split(' / ')[0].split(' ') if uk else []
    out = []
    toks = re.sub(r"[^a-zA-Z' ]", '', text).lower().split()
    if not toks:
        return None
    for i, t in enumerate(toks):
        vs = word_variants(t)
        if not vs:
            return None
        cands = [x for x in (_ipa(v, True) for v in vs) if x]
        cands = [c.replace('ɡ', 'g') for c in cands]
        if not cands:
            return None
        cands = [polish_ending(c) for c in cands]
        if len(cands) > 1:
            guide = uk_tokens[i] if len(uk_tokens) == len(toks) else ''
            gk = key(guide) if guide else ''
            cands = sorted(cands, key=lambda c: difflib.SequenceMatcher(None, key(bre(c)), gk).ratio(), reverse=True)
        out.append(cands[0])
    return ' '.join(out)


def main(src, dst):
    W = json.load(open(src))
    words = W['words']
    st = {'uk': 0, 'us': 0, 'w': 0, 'skip': 0}
    for w in words:
        ow = w['w']
        w['w'] = re.sub(r'\s+', ' ', ow).strip()
        if w['w'] != ow:
            st['w'] += 1
        nu_uk = fix_uk(w['uk'])
        if nu_uk != w['uk']:
            st['uk'] += 1
        w['uk'] = nu_uk
        nu = pick_us(w['w'], w['uk'])
        if nu:
            if nu != w['us']:
                st['us'] += 1
            w['us'] = nu
        else:
            st['skip'] += 1
            w['us'] = norm_fb(w['us'])
    for w in words:
        w['uk'] = patch_uk_tail(w)
    json.dump(W, open(dst, 'w'), ensure_ascii=False, indent=1)
    print(st)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
