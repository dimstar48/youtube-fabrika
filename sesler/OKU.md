# Ses profilleri

Her ses için bir klasör: `sesler\<ses_adi>\`

| Dosya | İçerik |
|---|---|
| `ornek.wav` | 8–15 saniyelik temiz kayıt. Tek kişi, müzik ve yankı yok, sessiz oda. |
| `ses.json` | Kayıtta söylenen cümle + sesin sahibi + izin notu. |

## Yeni ses ekleme

1. `_sablon` klasörünü kopyalayıp adını değiştirin (ör. `benim_sesim`).
2. Kaydı klasöre koyun. Biçim önemli değil (m4a, mp3, wav); `ornek.*` adını verin, betik WAV'a çevirir:
   `python ses_ekle.py benim_sesim`
3. `ses.json` içini doldurun:
   - `ornek_metin`: kayıtta söylenen cümle, kelimesi kelimesine.
   - `sahip`: ses kimin (ad soyad).
   - `izin`: iznin nasıl alındığı (ör. "kendi sesim", "yazılı izin, 18.11.2026").
4. Deneme: `f5env\Scripts\python.exe klon.py benim_sesim "Okunacak cümle." cikti.wav`

`sahip` veya `izin` boşsa betik çalışmaz. Bu kayıt, hangi sesin hangi izinle
kullanıldığını göstermek içindir; yalnızca kendi sesiniz veya izin veren kişilerin
sesleri eklenir.

## Kayıt ipuçları

- Telefonu ağza 15–20 cm tutun, halı/perde olan sessiz bir odada kaydedin.
- Videolarda istediğiniz tonda okuyun (belgesel tonu isteniyorsa yavaş ve tok).
- Tek nefeste, takılmadan 2–3 cümle yeter.

## Lisans

Türkçe F5-TTS modeli CC-BY-NC lisanslıdır: yalnızca deneme ve ticari olmayan kullanım.
Para kazanan kanalda kullanmadan önce ticari lisanslı bir modele geçilmelidir.
