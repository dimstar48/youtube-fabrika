# Yardimci: transkripti UTF-8 dosyaya yazar (zaman damgali, secmeli).
import subprocess, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel

def arac(ad):
    import glob, os, shutil
    y = shutil.which(ad)
    if y:
        return y
    a = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin") + "\\" + ad + ".exe", recursive=True)
    return a[0] if a else None

wav, cikti = sys.argv[1], sys.argv[2]
tmp = wav + ".16k.wav"
subprocess.run([arac("ffmpeg"), "-y", "-loglevel", "error", "-i", wav, "-ar", "16000", "-ac", "1", tmp], check=True)
veri, _ = sf.read(tmp, dtype="float32")
m = WhisperModel("small", device="cpu", compute_type="int8")
bolumler, _ = m.transcribe(np.ascontiguousarray(veri), language="tr", vad_filter=True)
with open(cikti, "w", encoding="utf-8") as f:
    for b in bolumler:
        f.write("[%6.2f -> %6.2f] %s\n" % (b.start, b.end, b.text.strip()))
print("yazildi:", cikti)
