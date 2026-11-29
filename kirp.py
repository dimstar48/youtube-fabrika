# Yardimci: ses dosyasini verilen surede keser (yeni kodlama yapmaz, ayni bicim).
# Kullanim: python kirp.py <ses> <sure_sn>
import glob, os, subprocess, sys

def arac(ad):
    import shutil
    y = shutil.which(ad)
    if y:
        return y
    a = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin") + "\\" + ad + ".exe", recursive=True)
    return a[0] if a else None

ses, sure = sys.argv[1], sys.argv[2]
tmp = ses + ".kirp.wav"
subprocess.run([arac("ffmpeg"), "-y", "-loglevel", "error", "-i", ses, "-t", sure, "-ar", "24000", "-ac", "1", tmp], check=True)
os.replace(tmp, ses)
c = subprocess.run([arac("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ses], capture_output=True, text=True)
print("yeni sure: %s sn" % c.stdout.strip())
