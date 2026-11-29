# EN: Voice cloning with F5-TTS (Turkish fine-tune). Reads a voice profile folder and speaks the given text.
# TR: F5-TTS (Turkce model) ile ses klonlama. Ses profili klasorunu okur, verilen metni o sesle okur.
#
# Kullanim (f5env ortaminda):
#   f5env\Scripts\python.exe klon.py <ses_adi> "<metin>" <cikti.wav>
#   f5env\Scripts\python.exe klon.py <ses_adi> --dosya metin.txt <cikti.wav>
#
# Ses profili: sesler\<ses_adi>\
#   ornek.wav  - 8-15 sn temiz kayit (tek kisi, muzik/yanki yok)
#   ses.json   - {"ornek_metin": "kayitta soylenen cumle", "sahip": "kimin sesi", "izin": "nasil izin alindi"}
# Not: "sahip" ve "izin" alanlari bos ise betik calismaz (ses kimin, hangi izinle kullaniliyor kaydi tutulur).
# Lisans: Turkce model CC-BY-NC - yalnizca deneme/ticari olmayan kullanim.
import json, os, sys, time

KOK = os.path.dirname(os.path.abspath(__file__))
MODEL_DEPO = "marduk-ra/F5-TTS-Turkish"
MODEL_DOSYA = "f5_tts_turkish_1000000.safetensors"

_tts = None


def motor():
    """Modeli bir kez yukler (ilk cagrida indirir)."""
    global _tts
    if _tts is None:
        import glob, shutil
        # pydub ffmpeg.exe arar: winget kurulumunun bin klasoru PATH'e eklenir
        if not shutil.which("ffmpeg"):
            b = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin"), recursive=True)
            if b:
                os.environ["PATH"] = b[0] + os.pathsep + os.environ["PATH"]
        # torchaudio.load torchcodec ister (FFmpeg DLL'leri gerekir, statik kurulumda yok): soundfile ile okunur
        import soundfile as sf, torch, torchaudio

        def _yukle(yol, *a, **k):
            veri, hz = sf.read(yol, dtype="float32", always_2d=True)
            return torch.from_numpy(veri.T), hz

        torchaudio.load = _yukle
        from f5_tts.api import F5TTS
        # Once yerel modeller\ klasorune bakilir (dogrudan indirilmis dosyalar); yoksa Hugging Face'ten indirilir
        ckpt = os.path.join(KOK, "modeller", MODEL_DOSYA)
        vocab = os.path.join(KOK, "modeller", "vocab.txt")
        if not (os.path.exists(ckpt) and os.path.exists(vocab)):
            from huggingface_hub import hf_hub_download
            ckpt = hf_hub_download(MODEL_DEPO, MODEL_DOSYA)
            vocab = hf_hub_download(MODEL_DEPO, "vocab.txt")
        _tts = F5TTS(model="F5TTS_Base", ckpt_file=ckpt, vocab_file=vocab, device="cpu")
    return _tts


def profil(ad):
    kl = os.path.join(KOK, "sesler", ad)
    p = json.load(open(os.path.join(kl, "ses.json"), encoding="utf-8"))
    for alan in ("ornek_metin", "sahip", "izin"):
        if not str(p.get(alan, "")).strip():
            raise SystemExit("sesler\\%s\\ses.json icinde '%s' alani bos" % (ad, alan))
    wav = os.path.join(kl, "ornek.wav")
    if not os.path.exists(wav):
        raise SystemExit("ornek.wav yok: " + wav)
    return wav, p


def seslendir(ad, metin, cikti, adim=32, hiz=1.0):
    """Metni profil sesiyle okur. Donus: (ses_suresi_sn, uretim_suresi_sn)"""
    import soundfile as sf
    wav, p = profil(ad)
    t0 = time.time()
    motor().infer(ref_file=wav, ref_text=p["ornek_metin"], gen_text=metin, file_wave=cikti, nfe_step=adim, speed=hiz, show_info=lambda *a, **k: None)
    gecen = time.time() - t0
    return sf.info(cikti).duration, gecen


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[1] == "--toplu":
        # Toplu: is klasorundeki is.json sahnelerini sirayla okur -> s00.wav, s01.wav ... (model bir kez yuklenir)
        kl = os.path.abspath(a[2])
        sahneler = json.load(open(os.path.join(kl, "is.json"), encoding="utf-8"))["sahneler"]
        top_ses = top_gecen = 0.0
        for n, s in enumerate(sahneler):
            ses, gecen = seslendir(a[0], s["metin"], os.path.join(kl, "s%02d.wav" % n))
            top_ses += ses
            top_gecen += gecen
            print("  sahne %d: ses=%.1fs uretim=%.1fs" % (n, ses, gecen), flush=True)
        print("toplam ses=%.1fs uretim=%.1fs" % (top_ses, top_gecen))
        sys.exit(0)
    if len(a) == 4 and a[1] == "--dosya":
        metin = open(a[2], encoding="utf-8").read().strip()
        ad, cikti = a[0], a[3]
    elif len(a) == 3:
        ad, metin, cikti = a
    else:
        raise SystemExit(__doc__ or "kullanim: klon.py <ses_adi> \"<metin>\" <cikti.wav>")
    ses, gecen = seslendir(ad, metin, cikti)
    print("ses=%.1fs uretim=%.1fs (1 sn ses icin %.1f sn)" % (ses, gecen, gecen / max(ses, 0.1)))
