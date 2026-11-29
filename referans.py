# Yardimci: ham kayittan referans ornek.wav uretir (bolum secimi + filtre zinciri).
# Kullanim: python referans.py <giris> <baslangic_sn> <sure_sn> <cikis> "<ffmpeg -af filtreleri>"
import glob, os, subprocess, sys

def arac(ad):
    import shutil
    y = shutil.which(ad)
    if y:
        return y
    a = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin") + "\\" + ad + ".exe", recursive=True)
    return a[0] if a else None

giris, bas, sure, cikis, filtre = sys.argv[1:6]
subprocess.run([arac("ffmpeg"), "-y", "-loglevel", "error", "-i", giris, "-ss", bas, "-t", sure,
                "-af", filtre, "-ar", "24000", "-ac", "1", cikis], check=True)
c = subprocess.run([arac("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cikis], capture_output=True, text=True)
print("hazir: %s (%s sn)" % (cikis, c.stdout.strip()))
