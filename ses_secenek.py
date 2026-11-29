# EN: Generates documentary-tone voice options with edge-tts + FFmpeg mastering (bass, compression, light room).
# TR: edge-tts + FFmpeg ile belgesel tonunda ses secenekleri uretir (bas, sikistirma, hafif oda yankisi).
# Kullanim: python ses_secenek.py <cikti_klasoru>
import asyncio, glob, os, shutil, subprocess, sys

METIN = ("Bu mezarlar yaklaşık iki bin dört yüz yıl önce, dağın yüzüne elle oyuldu. "
         "Burası Kaunos. Bir zamanlar denizin tam kenarında duran bir liman kenti. "
         "Bir kenti savaş değil, çamur bitirdi.")

# ad: (ses, hiz, perde, ffmpeg ses filtresi)
BELGESEL = "highpass=f=60,bass=g=5:f=110:w=0.7,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=3"
ODA = ",aecho=0.8:0.25:38|61:0.16|0.10"
SECENEK = {
    "A_ahmet_tok": ("tr-TR-AhmetNeural", "-8%", "-12Hz", BELGESEL),
    "B_ahmet_tok_oda": ("tr-TR-AhmetNeural", "-12%", "-18Hz", BELGESEL + ODA),
    "C_andrew_cokdilli": ("en-US-AndrewMultilingualNeural", "-6%", "-6Hz", BELGESEL),
    "D_florian_cokdilli": ("de-DE-FlorianMultilingualNeural", "-6%", "-8Hz", BELGESEL + ODA),
}


def ffmpeg():
    y = shutil.which("ffmpeg")
    if y:
        return y
    return glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin\ffmpeg.exe"), recursive=True)[0]


async def uret(ses, hiz, perde, yol):
    import edge_tts
    await edge_tts.Communicate(METIN, ses, rate=hiz, pitch=perde).save(yol)


def main():
    kl = os.path.abspath(sys.argv[1])
    os.makedirs(kl, exist_ok=True)
    for ad, (ses, hiz, perde, filtre) in SECENEK.items():
        ham = os.path.join(kl, ad + "_ham.mp3")
        try:
            asyncio.run(uret(ses, hiz, perde, ham))
        except Exception as e:
            print(ad, "URETILEMEDI:", e)
            continue
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", ham, "-af", filtre + ",loudnorm=I=-14:TP=-1.5",
                        "-ar", "48000", "-b:a", "192k", os.path.join(kl, ad + ".mp3")], check=True)
        os.remove(ham)
        print(ad, "hazir")


if __name__ == "__main__":
    main()
