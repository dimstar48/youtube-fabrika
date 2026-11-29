# EN: Shorts factory - per-scene script -> voice (edge-tts) -> photos with pan -> vertical video with burned subtitles (FFmpeg).
# TR: Shorts fabrikasi - sahne sahne senaryo -> ses (edge-tts) -> kaydirmali fotograflar -> altyazili dikey video (FFmpeg).
# Kullanim: python uret.py <is_klasoru>   (klasorde is.json: {"ses":..., "sahneler":[{"dosya":"g00.jpg","metin":"..."}]})
import asyncio, glob, json, os, shutil, subprocess, sys

W, H, FPS = 1080, 1920, 30


def arac(ad):
    y = shutil.which(ad)
    if y:
        return y
    aday = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin\\" + ad + ".exe"), recursive=True)
    if not aday:
        raise SystemExit(ad + " bulunamadi")
    return aday[0]


async def seslendir(metin, ses, mp3):
    """Sesi uretir, kelime zamanlarini dondurur: [(baslangic_sn, bitis_sn, kelime)]"""
    import edge_tts
    kelimeler = []
    c = edge_tts.Communicate(metin, ses, rate="+6%", boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for p in c.stream():
            if p["type"] == "audio":
                f.write(p["data"])
            elif p["type"] == "WordBoundary":
                b = p["offset"] / 1e7
                kelimeler.append((b, b + p["duration"] / 1e7, p["text"]))
    return kelimeler


def sure(ffprobe, dosya):
    c = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dosya], capture_output=True, text=True)
    return float(c.stdout.strip())


def zaman(t):
    s = int(t)
    return "%d:%02d:%02d.%02d" % (s // 3600, s % 3600 // 60, s % 60, int((t - s) * 100))


def altyazi_yaz(sahne_kelimeleri, yol, grup=3):
    """sahne_kelimeleri: [(sahne_baslangic, sahne_bitis, [(b, e, kelime)])] - altyazi sahne sinirini asmaz."""
    bas = """[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: A,Arial,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,7,3,2,90,90,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (W, H)
    satir = []
    for sb, se, kel in sahne_kelimeleri:
        i = 0
        while i < len(kel):
            g = kel[i:i + grup]
            for k, (_, _, w) in enumerate(g):  # cumle sonunda grubu kes
                if w[-1:] in ".?!:" and k < len(g) - 1:
                    g = g[:k + 1]
                    break
            i += len(g)
            bit = sb + kel[i][0] if i < len(kel) else se
            satir.append("Dialogue: 0,%s,%s,A,,0,0,0,,%s" % (zaman(sb + g[0][0]), zaman(bit), " ".join(w for _, _, w in g)))
    with open(yol, "w", encoding="utf-8-sig") as f:
        f.write(bas + "\n".join(satir) + "\n")


def main():
    os.chdir(os.path.abspath(sys.argv[1]))
    isj = json.load(open("is.json", encoding="utf-8"))
    ffmpeg, ffprobe = arac("ffmpeg"), arac("ffprobe")
    sahneler = isj["sahneler"]
    ses = isj.get("ses", "tr-TR-AhmetNeural")

    print("1) ses")
    klon = isj.get("klon_ses")  # sesler\<ad> profili verilirse F5-TTS ile klon ses kullanilir
    uz = "wav" if klon else "mp3"
    if klon:
        kok = os.path.dirname(os.path.abspath(__file__))
        subprocess.run([os.path.join(kok, "f5env", "Scripts", "python.exe"), os.path.join(kok, "klon.py"), klon, "--toplu", os.getcwd()], check=True)
    t, sk, sureler = 0.0, [], []
    for n, s in enumerate(sahneler):
        if klon:
            # F5-TTS kelime zamani vermez: kelimeler sahne suresine harf sayisiyla orantili dagitilir
            d = sure(ffprobe, "s%02d.wav" % n)
            ks = s["metin"].split()
            top = float(sum(len(k) + 1 for k in ks))
            kel, b = [], 0.0
            for k in ks:
                e = b + d * (len(k) + 1) / top
                kel.append((b, e, k))
                b = e
        else:
            kel = asyncio.run(seslendir(s["metin"], ses, "s%02d.mp3" % n))
        d = sure(ffprobe, "s%02d.%s" % (n, uz))
        sk.append((t, t + d, kel))
        sureler.append(d)
        t += d
    toplam = t
    altyazi_yaz(sk, "altyazi.ass")

    print("2) montaj")
    girdi, f = [], []
    for n, s in enumerate(sahneler):
        d = sureler[n]
        girdi += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", s["dosya"]]
        # Fotograf hedefin %12 buyugune olceklenir, pencere sahne boyunca kayar (yon sahneye gore degisir)
        p = "(t/%.3f)" % d if n % 2 == 0 else "(1-t/%.3f)" % d
        f.append("[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:x='(iw-%d)*%s':y='(ih-%d)*%s',"
                 "eq=contrast=1.06:saturation=1.15,setsar=1,fps=%d[v%d]"
                 % (n, int(W * 1.12), int(H * 1.12), W, H, W, p, H, p, FPS, n))
    for n in range(len(sahneler)):
        girdi += ["-i", "s%02d.%s" % (n, uz)]
    N = len(sahneler)
    f.append("".join("[v%d]" % n for n in range(N)) + "concat=n=%d:v=1:a=0,ass=altyazi.ass[vo]" % N)
    f.append("".join("[%d:a]" % (N + n) for n in range(N)) + "concat=n=%d:v=0:a=1,loudnorm=I=-14:TP=-1.5[ao]" % N)
    subprocess.run([ffmpeg, "-y", "-loglevel", "error"] + girdi + ["-filter_complex", ";".join(f),
                   "-map", "[vo]", "-map", "[ao]", "-t", "%.3f" % toplam,
                   "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "video.mp4"], check=True)

    print("3) kontrol")
    c = subprocess.run([ffmpeg, "-i", "video.mp4", "-af", "volumedetect", "-vf", "blackdetect=d=0.5", "-f", "null", "-"], capture_output=True, text=True)
    ses_db = [l.split("mean_volume:")[1].strip() for l in c.stderr.splitlines() if "mean_volume" in l]
    siyah = sum("black_start" in l for l in c.stderr.splitlines())
    print("sure=%.1fs boyut=%.1fMB ortalama_ses=%s siyah_bolum=%d" % (sure(ffprobe, "video.mp4"), os.path.getsize("video.mp4") / 1e6, ses_db, siyah))
    # her sahnenin ortasindan bir kare: onizleme
    sec = "+".join("eq(n\\,%d)" % int((sk[n][0] + sureler[n] / 2) * FPS) for n in range(N))
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", "video.mp4", "-vf", "select='%s',scale=270:480,tile=%dx1" % (sec, N),
                    "-frames:v", "1", "-fps_mode", "vfr", "onizleme.jpg"], check=True)


if __name__ == "__main__":
    main()
