# usage: python3 fix_lexicon.py script.txt
# Adds pronunciations for English words missing from the melo-tts lexicon, so the
# TTS reads them as words instead of spelling letters. Acronyms (all caps <=5
# letters, or containing digits) are left alone and still spelled out.
import re, sys, warnings
warnings.filterwarnings('ignore')
LEX = 'vits-melo-tts-zh_en/lexicon.txt'

# Hand-tuned brand/tech names (ARPAbet, stress 0/1/2)
OVERRIDE = {
    'agentic': 'AH0 JH EH1 N T IH0 K',
    'sanotts': 'S AA1 N OW0 T IY1 T IY1 EH1 S',
    'tinyml': 'T AY1 N IY0 EH1 M EH1 L',
    'jpmorgan': 'JH EY1 P IY1 M AO1 R G AH0 N',
    'macbook': 'M AE1 K B UH2 K',
    'ualink': 'Y UW1 EY1 L IH1 NG K',
    'pcie': 'P IY1 S IY1 AY1 IY1',
    'javascript': 'JH AA1 V AH0 S K R IH2 P T',
    'webassembly': 'W EH1 B AH0 S EH1 M B L IY0',
    'lerobot': 'L EH1 R OW1 B AA0 T',
    'robodojo': 'R OW1 B OW0 D OW1 JH OW0',
    'tylsemi': 'T AY1 L S EH1 M IY0',
    'openhands': 'OW1 P AH0 N HH AE2 N D Z',
    'rockchip': 'R AA1 K CH IH2 P',
    'semidrive': 'S EH1 M IY0 D R AY2 V',
    'tflops': 'T IY1 F L AA2 P S',
    'tianyi': 'T Y EH1 N IY1',
    'noetra': 'N OW0 EH1 T R AH0',
    'embeddinggemma': 'EH0 M B EH1 D IH0 NG JH EH1 M AH0',
    'medsiglip': 'M EH1 D S IH1 G L IH0 P',
    'bytedance': 'B AY1 T D AE2 N S',
    'gmail': 'JH IY1 M EY2 L',
    'whatsapp': 'W AH1 T S AE2 P',
    'osworld': 'OW1 EH1 S W ER2 L D',
    'omnicore': 'AA1 M N IY0 K AO2 R',
    'robotdriver': 'R OW1 B AA2 T D R AY2 V ER0',
    'alibaba': 'AE1 L IY0 B AA2 B AH0',
    'abc': 'EY1 B IY1 S IY1',
    'livecodebench': 'L AY1 V K OW1 D B EH1 N CH',
    'nanbeige': 'N AA1 N B EY1 JH',
    'robolab': 'R OW1 B OW0 L AE2 B',
    'nanolize': 'N AE1 N OW0 L AY2 Z',
    'xiaomi': 'SH AW1 M IY0',
    'paddlepaddle': 'P AE1 D AH0 L P AE1 D AH0 L',
    'tornadovm': 'T AO0 R N EY1 D OW0 V IY1 EH1 M',
    'elevenlabs': 'IH0 L EH1 V AH0 N L AE1 B Z',
    'iphone': 'AY1 F OW2 N',
    'cvflow': 'S IY1 V IY1 F L OW2',
    'flowdpg': 'F L OW1 D IY1 P IY1 JH IY1',
    'iot': 'AY1 OW1 T IY1',
    'litert': 'L AY1 T AA1 R T IY1',
    'lerobot': 'L IY1 R OW1 B AA0 T',
    'khovanov': 'K OW1 V AH0 N AA0 V',
    'poincare': 'P W AE1 N K AA0 R EY1',
    'cerence': 'S EH1 R AH0 N S',
    'rocm': 'R AA1 K EH1 M',
    'cloudflare': 'K L AW1 D F L EH2 R',
    'openbmb': 'OW1 P AH0 N B IY1 EH1 M B IY1',
    'ayar': 'AY1 AA2 R',
    'cowos': 'K OW1 W AA2 S',
    'sglang': 'EH1 S JH IY1 L AE2 NG',
    'ai': 'EY2 AY1',  # read A.I. instead of the word "ai"
    'nvidia': 'EH0 N V IH1 D IY0 AH0',
    'alpamayo': 'AE2 L P AH0 M AY1 OW0',
    'ambarella': 'AE2 M B AH0 R EH1 L AH0',
    'anthropic': 'AE0 N TH R AA1 P IH0 K',
    'spacex': 'S P EY1 S EH2 K S',
    'tensorrt': 'T EH1 N S ER0 AA2 R T IY1',
    'neuropilot': 'N UH1 R OW0 P AY2 L AH0 T',
    'lerobot': 'L AH0 R OW1 B AA0 T',
    'genio': 'JH IY1 N IY0 OW0',
    'synopsys': 'S IH0 N AA1 P S IH0 S',
    'powershell': 'P AW1 ER0 SH EH2 L',
    'embedl': 'EH1 M B EH0 D AH0 L',
    'mediatek': 'M IY1 D IY0 AH0 T EH2 K',
    'qualcomm': 'K W AA1 L K AA2 M',
    'openai': 'OW1 P AH0 N EY2 AY1',
    'deepseek': 'D IY1 P S IY2 K',
    'gemini': 'JH EH1 M AH0 N AY2',
    'huawei': 'HH W AA1 W EY2',
    'xai': 'EH1 K S EY2 AY1',
    'ollama': 'OW0 L AA1 M AH0',
    'qwen': 'CH W EH1 N',
    'kimi': 'K IY1 M IY0',
    'google': 'G UW1 G AH0 L',
    'deepx': 'D IY1 P EH2 K S',
    'neuron': 'N UH1 R AA0 N',
    'llama': 'L AA1 M AH0',
    'mistral': 'M IH0 S T R AA1 L',
    'nemotron': 'N EH1 M AH0 T R AA2 N',
    'cosmos': 'K AA1 Z M OW0 S',
    'tflite': 'T IY1 EH1 F L AY2 T',
    'nnapi': 'EH1 N EH1 N EY1 P IY1 AY1',
    'pytorch': 'P AY1 T AO2 R CH',
    'onnx': 'AA1 N IH0 K S',
    'github': 'G IH1 T HH AH2 B',
    'linkedin': 'L IH1 NG K T IH2 N',
    'chatgpt': 'CH AE1 T JH IY1 P IY1 T IY1',
    'nuvacore': 'N UW1 V AH0 K AO2 R',
    'nvlink': 'EH1 N V IY1 L IH2 NG K',
    'neocloud': 'N IY1 OW0 K L AW2 D',
    'amodei': 'AA0 M OW1 D EY0',
    'coatue': 'K OW1 T UW0 EY2',
    'antigravity': 'AE2 N T IY0 G R AE1 V IH0 T IY0',
    'cellgemma': 'S EH1 L JH EH1 M AH0',
    'deepswe': 'D IY1 P S W IY1',
    'codex': 'K OW1 D EH2 K S',
    'kiro': 'K IY1 R OW0',
    'mirai': 'M IH0 R AY1',
    'hetzner': 'HH EH1 T S N ER0',
    'jony': 'JH OW1 N IY0',
    'ive': 'AY1 V',
    'pudu': 'P UW1 D UW0',
    'nyobolt': 'N AY1 OW0 B OW2 L T',
}

SPELL = {'gguf', 'soc', 'cpp', 'npu', 'gpu', 'llm', 'vlm', 'vla', 'sdk', 'bsp'}  # always spell out

VOWELS = {'AA','AE','AH','AO','AW','AY','EH','ER','EY','IH','IY','OW','OY','UH','UW'}
def to_entry(word, arpa):
    ph, tn = [], []
    for p in arpa.split():
        m = re.match(r'([A-Z]+)([012]?)$', p); base, st = m.groups()
        ph.append(base.lower())
        tn.append(str({'1': 9, '0': 8, '2': 10}.get(st, 8)) if base in VOWELS else '7')
    return f"{word} {' '.join(ph)} {' '.join(tn)}"

def g2p():
    import nltk.corpus
    class F:
        @staticmethod
        def dict(): return {}
    nltk.corpus.cmudict = F
    import g2p_en.g2p as m
    m.cmudict = F
    return m.G2p()

lines = open(LEX, encoding='utf-8').read().splitlines()
lex = {l.split(' ', 1)[0]: i for i, l in enumerate(lines)}
text = open(sys.argv[1], encoding='utf-8').read() if len(sys.argv) > 1 else ''
words = set()
for tok in re.findall(r'[A-Za-z][A-Za-z0-9]*', text):
    if (re.search(r'\d', tok) or (tok.isupper() and len(tok) <= 5)
            or tok.lower() in SPELL or not re.search(r'[aeiouyAEIOUY]', tok)):
        continue  # acronym / model number: keep spelled out
    words.add(tok.lower())

G = None; added = []
todo = dict(OVERRIDE)
for w in sorted(words):
    if w in todo or w in lex: continue
    if G is None: G = g2p()
    todo[w] = ' '.join(G.predict(w))
for w, arpa in todo.items():
    e = to_entry(w, arpa)
    if w in lex: lines[lex[w]] = e
    else: lex[w] = len(lines); lines.append(e)
    if w in words or w == 'ai': added.append(f'{w}: {arpa}')
open(LEX, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('\n'.join(added))

# Kokoro (酷馬's voice): its lexicon skips unknown English words entirely, so write
# lexicon-extra.txt with IPA (misaki style) for words the Kokoro lexicon lacks.
import os
KD = 'kokoro-multi-lang-v1_1'
if os.path.isdir(KD):
    IPA = {'AA':'ɑ','AE':'æ','AO':'ɔ','AW':'W','AY':'I','EH':'ɛ','EY':'A','IH':'ɪ','IY':'i',
           'OW':'O','OY':'Y','UH':'ʊ','UW':'u','B':'b','CH':'ʧ','D':'d','DH':'ð','F':'f','G':'ɡ',
           'HH':'h','JH':'ʤ','K':'k','L':'l','M':'m','N':'n','NG':'ŋ','P':'p','R':'ɹ','S':'s',
           'SH':'ʃ','T':'t','TH':'θ','V':'v','W':'w','Y':'j','Z':'z','ZH':'ʒ'}
    def arpa2ipa(arpa):
        out = []
        for p in arpa.split():
            base, st = re.match(r'([A-Z]+)([012]?)$', p).groups()
            if base in VOWELS:
                if st == '1': out.append('ˈ')
                elif st == '2': out.append('ˌ')
                if base == 'AH': out.append('ʌ' if st in '12' and st else 'ə')
                elif base == 'ER': out += (['ɜ', 'ɹ'] if st in ('1', '2') else ['ə', 'ɹ'])
                else: out.append(IPA[base])
            else:
                out.append(IPA[base])
        return ' '.join(out)
    klex = set()
    for f in ('lexicon-us-en.txt',):
        for l in open(f'{KD}/{f}', encoding='utf-8'):
            klex.add(l.split(' ', 1)[0])
    extra = {}
    for tok in re.findall(r'[A-Za-z][A-Za-z0-9]*', text):
        w = tok.lower()
        if w in klex or re.search(r'\d', tok) or (tok.isupper() and len(tok) <= 5) \
                or w in SPELL or not re.search(r'[aeiouy]', w):
            continue  # known, or acronym that podcast_tts.py spells letter by letter
        arpa = todo.get(w) or OVERRIDE.get(w)
        if arpa is None:
            if G is None: G = g2p()
            arpa = ' '.join(G.predict(w))
        extra[w] = arpa2ipa(arpa)
    open(f'{KD}/lexicon-extra.txt', 'w', encoding='utf-8').write(
        ''.join(f'{w} {p}\n' for w, p in extra.items()) or 'zzzplaceholder z\n')
    print('kokoro-extra:', ', '.join(extra) or '(none)')
