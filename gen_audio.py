import os, sys, json, time, glob
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", "/tmp/hf")
import numpy as np, soundfile as sf

ACC = sys.argv[1]        # 'a' 美式 / 'b' 英式
VOICE = sys.argv[2]      # 音色
OUT = sys.argv[3]
DATA = os.path.join(ROOT, "words_final.json")

os.makedirs(OUT, exist_ok=True)
words = [w["w"] for w in json.load(open(DATA, encoding="utf-8"))["words"]]
print(f"[{ACC}] total {len(words)} -> {OUT}", flush=True)

from kokoro import KPipeline
p = KPipeline(lang_code=ACC, repo_id="hexgrad/Kokoro-82M")

t0 = time.time(); done = 0; fail = 0
for i, w in enumerate(words):
    fp = os.path.join(OUT, f"{i}.wav")
    if os.path.exists(fp) and os.path.getsize(fp) > 2000:
        done += 1; continue
    try:
        segs = [au for _, _, au in p(w, voice=VOICE, speed=1.0, split_pattern=r"\n+")]
        a = np.concatenate(segs) if len(segs) > 1 else segs[0]
        sf.write(fp, a, 24000)
        done += 1
    except Exception as e:
        fail += 1
        open(os.path.join(OUT, "errors.log"), "a").write(f"{i}\t{w}\t{e}\n")
    if (i + 1) % 100 == 0:
        el = time.time() - t0
        print(f"[{ACC}] {i+1}/{len(words)} done={done} fail={fail} {el/60:.1f}min eta={el/(i+1)*(len(words)-i-1)/60:.0f}min", flush=True)
print(f"[{ACC}] FINISHED done={done} fail={fail} {(time.time()-t0)/60:.1f}min", flush=True)
