# EN: Prepares a voice profile: converts sesler\<name>\ornek.* to 24 kHz mono WAV, trims silence, limits to 15 s.
# TR: Ses profilini hazirlar: sesler\<ad>\ornek.* dosyasini 24 kHz mono WAV'a cevirir, sessizligi kirpar, 15 sn ile sinirlar.
# Kullanim: python ses_ekle.py <ses_adi>
import glob, os, shutil, subprocess, sys

KOK = os.path.dirname(os.path.abspath(__file__))


def arac(ad):
    y = shutil.which(ad)
    if y:
        return y
    aday = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin\\" + ad + ".exe"), recursive=True)
    if not aday:
        raise SystemExit(ad + " bulunamadi")
    return aday[0]


def main():
    ad = sys.argv[1]
    kl = os.path.join(KOK, "sesler", ad)
    kaynak = [f for f in glob.glob(os.path.join(kl, "ornek.*")) if not f.lower().endswith(".wav")]
    if not kaynak:
        kaynak = glob.glob(os.path.join(kl, "ornek.wav"))
        if not kaynak:
            raise SystemExit("sesler\\%s icinde ornek.* dosyasi yok" % ad)
        os.replace(kaynak[0], os.path.join(kl, "ham.wav"))
        kaynak = [os.path.join(kl, "ham.wav")]
    hedef = os.path.join(kl, "ornek.wav")
    subprocess.run([arac("ffmpeg"), "-y", "-loglevel", "error", "-i", kaynak[0],
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,loudnorm=I=-18:TP=-2",
                    "-t", "15", "-ar", "24000", "-ac", "1", hedef], check=True)
    c = subprocess.run([arac("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", hedef], capture_output=True, text=True)
    s = float(c.stdout.strip())
    print("hazir: %s (%.1f sn)" % (hedef, s))
    if s < 6:
        print("UYARI: kayit 6 saniyeden kisa; 8-15 saniye onerilir.")
    if not os.path.exists(os.path.join(kl, "ses.json")):
        shutil.copy(os.path.join(KOK, "sesler", "_sablon", "ses.json"), kl)
        print("ses.json olusturuldu - ornek_metin, sahip ve izin alanlarini doldurun.")


if __name__ == "__main__":
    main()
