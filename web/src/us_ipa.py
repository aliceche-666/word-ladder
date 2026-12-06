"""把 cmudict 的 ARPAbet 转成学习者熟悉的 IPA（通用美音）"""
import re, cmudict
D = cmudict.dict()

VOW = {'AA':'ɑː','AE':'æ','AH':'ʌ','AO':'ɔː','AW':'aʊ','AY':'aɪ','EH':'e','ER':'ɜːr','EY':'eɪ',
       'IH':'ɪ','IY':'iː','OW':'oʊ','OY':'ɔɪ','UH':'ʊ','UW':'uː'}
CON = {'B':'b','CH':'tʃ','D':'d','DH':'ð','F':'f','G':'g','HH':'h','JH':'dʒ','K':'k','L':'l',
       'M':'m','N':'n','NG':'ŋ','P':'p','R':'r','S':'s','SH':'ʃ','T':'t','TH':'θ','V':'v',
       'W':'w','Y':'j','Z':'z','ZH':'ʒ'}
# 合法音节首辅音连缀（ARPAbet）
OK2 = {'P L','P R','B L','B R','T R','D R','K L','K R','G L','G R','F L','F R','TH R','SH R',
       'T W','D W','K W','S W','S P','S T','S K','S M','S N','S L','P Y','B Y','K Y','F Y',
       'V Y','M Y','N Y','L Y','H Y','HH Y','G W','S F'}
OK3 = {'S P L','S P R','S T R','S K R','S K W','S P Y','S K Y'}

def _ipa(phones, primary=True):
    toks = []
    for p in phones:
        m = re.match(r'^([A-Z]+)([012])?$', p)
        if not m:
            return None
        base, st = m.group(1), m.group(2)
        if base in VOW:
            sym = VOW[base]
            if base == 'AH' and st in (None, '0'):
                sym = 'ə'
            if base == 'ER' and st in (None, '0'):
                sym = 'ər'
            if base == 'IY' and st == '0':
                sym = 'i'
            if base == 'UW' and st == '0':
                sym = 'u'
            toks.append(('V', sym, st, base))
        elif base in CON:
            toks.append(('C', CON[base], None, base))
        else:
            return None
    # 多音节才标重音
    nv = sum(1 for t in toks if t[0] == 'V')
    prim = [i for i, t in enumerate(toks) if t[0] == 'V' and t[2] == '1']
    marks = {}
    if primary and nv > 1:
        for i, t in enumerate(toks):
            if t[0] == 'V' and t[2] == '1':
                sym = 'ˈ' if i == prim[-1] else 'ˌ'
                j = i
                cluster = []
                while j > 0 and toks[j-1][0] == 'C':
                    j -= 1
                    cluster.insert(0, toks[j][3])
                # 只保留合法的音节首连缀
                while len(cluster) > 1:
                    key = ' '.join(cluster)
                    if key in OK2 or key in OK3:
                        break
                    cluster.pop(0)
                    j += 1
                marks[j] = sym
    out = ''
    for idx, t in enumerate(toks):
        out += marks.get(idx, '') + t[1]
    return out

def word_ipa(w, primary=True):
    key = re.sub(r"[^a-z']", '', w.lower()).replace("'", '')
    if not key:
        return None
    pr = D.get(key)
    if not pr:
        return None
    return _ipa(pr[0], primary)

def phrase_ipa(text):
    if not text or not text.strip():
        return None
    parts = re.split(r'(\s+)', text.strip())
    outs = []
    for p in parts:
        if not p.strip():
            outs.append(' ')
            continue
        ip = word_ipa(p)
        if not ip:
            return None
        outs.append(ip)
    s = ''.join(outs).strip()
    s = re.sub(r'\s+', ' ', s)
    return s or None

if __name__ == '__main__':
    for w in ['face','cake','date back','outstanding','amphibious','conservative','student',
              'eighteen','tomato','usually','skim','thorough','playground','grandfather',
              'read a newspaper','get up','usually get up','an','the day after tomorrow']:
        print(f'{w:<24}-> {phrase_ipa(w)}')
