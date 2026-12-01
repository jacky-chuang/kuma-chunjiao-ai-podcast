# usage: python3 podcast_tts.py script.txt out.mp3
# 酷馬: Kokoro multi-lang v1.1, speaker 58 (male, low) + bass/compression
# 春嬌: melo-tts zh_en, pitch-shifted up (original voice)
import sys, re, subprocess, numpy as np, soundfile as sf, sherpa_onnx as s
M = 'vits-melo-tts-zh_en'
K = 'kokoro-multi-lang-v1_1'
melo = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=s.OfflineTtsVitsModelConfig(model=f'{M}/model.onnx', lexicon=f'{M}/lexicon.txt', tokens=f'{M}/tokens.txt', dict_dir=f'{M}/dict'), num_threads=4), rule_fsts=f'{M}/date.fst,{M}/phone.fst,{M}/number.fst'))
koko = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=f'{K}/model.onnx', voices=f'{K}/voices.bin', tokens=f'{K}/tokens.txt', data_dir=f'{K}/espeak-ng-data', dict_dir=f'{K}/dict', lexicon=f'{K}/lexicon-extra.txt,{K}/lexicon-us-en.txt,{K}/lexicon-zh.txt'), num_threads=4), rule_fsts=f'{K}/date-zh.fst,{K}/phone-zh.fst,{K}/number-zh.fst'))
KUMA_SID, KUMA_SPEED = 58, 1.0
KUMA_FX = 'bass=g=3:f=140,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80'
CJ_PF, CJ_SPEED = 1.12, 1.05
SR = 44100

klex = set()
for f in ('lexicon-extra.txt', 'lexicon-us-en.txt'):
    for l in open(f'{K}/{f}', encoding='utf-8'):
        klex.add(l.split(' ', 1)[0])

def kokoro_text(t):
    # Kokoro skips English words missing from its lexicon: spell unknown ones letter by letter
    def rep(m):
        tok = m.group(0)
        if tok.lower() in klex: return tok
        parts = re.findall(r'[A-Za-z]+|\d+', tok)
        out = []
        for p in parts:
            if p.isdigit(): out.append(p)
            elif p.lower() in klex and len(p) > 1 and not p.isupper(): out.append(p)
            else: out.append(' '.join(p.upper()))
        return ' ' + ' '.join(out) + ' '
    return re.sub(r'[A-Za-z][A-Za-z0-9]*', rep, t)

def chunks(t, n=120):
    parts = re.split(r'(?<=[。！？!?；])', t); buf = ''
    for p in parts:
        if len(buf) + len(p) > n and buf: yield buf; buf = ''
        buf += p
    if buf.strip(): yield buf

def ff(inp, af, outp):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', inp, '-af', af, '-ar', str(SR), '-ac', '1', outp], check=True)

out = []
for line in open(sys.argv[1], encoding='utf-8'):
    m = re.match(r'\s*(酷馬|春嬌)[：:]\s*(.+)', line)
    if not m: continue
    who, text = m.groups()
    seg = []
    for c in chunks(text):
        if who == '酷馬':
            a = koko.generate(kokoro_text(c), sid=KUMA_SID, speed=KUMA_SPEED)
        else:
            a = melo.generate(c, sid=0, speed=CJ_SPEED)
        sr = a.sample_rate; seg.append(np.array(a.samples, dtype=np.float32))
    sf.write('seg.wav', np.concatenate(seg), sr)
    if who == '酷馬':
        ff('seg.wav', KUMA_FX, 'seg2.wav')
    else:
        ff('seg.wav', f'asetrate={int(sr*CJ_PF)},aresample={sr},atempo={1/CJ_PF:.4f}', 'seg2.wav')
    d, _ = sf.read('seg2.wav', dtype='float32')
    d = d / (np.sqrt(np.mean(d**2)) + 1e-9) * 0.08  # match loudness between the two voices
    out += [d, np.zeros(int(SR*0.35), dtype=np.float32)]
sf.write('all.wav', np.clip(np.concatenate(out), -1, 1), SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'all.wav', '-af', 'loudnorm', '-b:a', '64k', sys.argv[2]], check=True)
print('ok', sum(len(x) for x in out)/SR, 'sec')
