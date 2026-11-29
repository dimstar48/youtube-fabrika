# Yardimci: kaydi kelime duzeyinde zaman damgali transkribe eder (medium model, dogruluk icin).
# Kullanim: f5env\Scripts\python.exe -I transkript_kelime.py <ses> <cikti.txt> [model] [--vadsiz]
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

ses, cikti = sys.argv[1], sys.argv[2]
model_adi = "medium"
vadsiz = "--vadsiz" in sys.argv
geri = [a for a in sys.argv[3:] if not a.startswith("--")]
if geri:
    model_adi = geri[0]
tmp = ses + ".16k.wav"
subprocess.run([arac("ffmpeg"), "-y", "-loglevel", "error", "-i", ses, "-ar", "16000", "-ac", "1", tmp], check=True)
veri, _ = sf.read(tmp, dtype="float32")
m = WhisperModel(model_adi, device="cpu", compute_type="int8")
bolumler, _ = m.transcribe(np.ascontiguousarray(veri), language="tr", vad_filter=not vadsiz, word_timestamps=True, beam_size=5)
with open(cikti, "w", encoding="utf-8") as f:
    for b in bolumler:
        f.write("BAŞLIK %s  [%0.2f -> %0.2f]\n" % (b.text.strip(), b.start, b.end))
        for k in (b.words or []):
            f.write("  %0.2f %0.2f %s\n" % (k.start, k.end, k.word))
print("yazildi:", cikti)
