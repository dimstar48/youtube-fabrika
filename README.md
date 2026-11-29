# youtube-fabrika

**TR:** Sahne sahne yazılmış bir senaryodan dikey (9:16) YouTube Shorts videosu üreten küçük bir araç seti.
Ses (edge-tts ya da isteğe bağlı F5-TTS klon ses), kaydırmalı fotoğraflar ve kelime zamanlı yakılmış
altyazı tek bir FFmpeg geçişinde birleştirilir. Türkçe içerik için yazıldı; başka dillerde de çalışır.

**EN:** A small toolkit that turns a scene-by-scene script into a vertical (9:16) YouTube Shorts video.
Narration (edge-tts, or optional F5-TTS voice cloning), panning photos and word-timed burned-in subtitles
are combined in a single FFmpeg pass. Written for Turkish content; works with other languages too.

## Özellikler / Features

- `uret.py` — `is.json` → ses + altyazı (`.ass`, kelime zamanlı, sahne sınırını aşmaz) + montaj → `video.mp4`,
  ardından ses seviyesi / siyah kare kontrolü ve sahne önizleme karesi.
- `ses_secenek.py` — edge-tts sesleriyle belgesel tonunda karşılaştırma örnekleri (FFmpeg mastering).
- `klon.py` — F5-TTS (Türkçe ince ayarlı model) ile izinli ses profilinden konuşma üretimi.
  Profilde `sahip` ve `izin` alanları boşsa çalışmaz.
- `ses_ekle.py`, `referans.py`, `kirp.py` — ses profili hazırlama yardımcıları.
- `transkript.py`, `transkript_kelime.py` — faster-whisper ile (kelime düzeyinde) zaman damgalı transkript.

## Kurulum / Setup

```
pip install -r requirements.txt
```

FFmpeg gerekir (PATH'te ya da Windows'ta `winget install Gyan.FFmpeg`).
Klon ses kullanılacaksa F5-TTS ayrı bir sanal ortama (`f5env`) kurulur: `pip install f5-tts soundfile`.

## Kullanım / Usage

```
python uret.py ornek
```

`ornek/is.json` biçimi:

```json
{
  "ses": "tr-TR-AhmetNeural",
  "sahneler": [
    {"dosya": "g00.jpg", "metin": "Sahnede okunacak cümle."}
  ]
}
```

Fotoğraflar depoda yoktur; `ornek/kaynaklar.txt` içindeki Wikimedia Commons bağlantılarından
indirilip `g00.jpg`… adlarıyla konur. Klon ses için `is.json` içine `"klon_ses": "<profil_adi>"` eklenir
(bkz. `sesler/OKU.md`).

## Lisans / License

Kod MIT lisanslıdır (`LICENSE`). Türkçe F5-TTS model ağırlıkları CC-BY-NC'dir (yalnızca ticari olmayan
kullanım); örnek fotoğraflar kendi Commons lisanslarına tabidir. Yalnızca kendi sesinizi ya da izin
veren kişilerin sesini klonlayın.

The code is MIT-licensed. The Turkish F5-TTS model weights are CC-BY-NC (non-commercial only); sample
photos keep their own Commons licenses. Only clone your own voice or voices you have permission to use.
