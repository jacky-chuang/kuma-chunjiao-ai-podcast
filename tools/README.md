# TTS tools for the daily episode

- 酷馬：Kokoro multi-lang v1.1 speaker 58（男聲，低沉）+ 低音／壓縮
- 春嬌：vits-melo-tts-zh_en，升調（原本的聲音）

Setup (run in the working dir):

    pip install -q --break-system-packages sherpa-onnx soundfile g2p_en
    for m in vits-melo-tts-zh_en kokoro-multi-lang-v1_1; do
      curl -sSL -o $m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$m.tar.bz2 && tar xjf $m.tar.bz2
    done

Usage:

    python3 fix_lexicon.py script.txt      # fixes English pronunciations for both models
    python3 podcast_tts.py script.txt out.mp3
