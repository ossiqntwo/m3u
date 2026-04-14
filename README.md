**IPTV listelerinizdeki çalışan/çalışmayan kanalları hızlıca tespit edin.**

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.7%2B-green.svg)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Android-lightgrey.svg)]()

---

## 📌 Özellikler

| Özellik | Açıklama |
|---------|----------|
| 🚀 Hızlı Tarama | Multithread yapı ile saniyeler içinde binlerce kanal |
| 💾 Bant Yemez | HEAD request ile sadece header kontrolü |
| 📁 Çoklu Format | M3U, JSON, TXT rapor desteği |
| 📱 Mobil Uyumlu | Termux ile Android'te çalışır |
| 📊 Detaylı Rapor | Canlı/ölü oranı, süre, istatistik |
| 🛡️ Proxy Desteği | HTTP/HTTPS/SOCKS5 proxy ile tarama |

---

## 🔧 Kurulum

### Windows / Linux / Mac
```bash
# Python 3.7+ kurulu olmalı
pip install requests
python m3u_checker.py
Android (Termux)
bash
pkg update && pkg upgrade
pkg install python
pip install requests
python m3u_checker.py
🚀 Kullanım
Basit Kullanım
bash
python m3u_checker.py "M3U_LISTESI_ADRESI"
Örnek M3U Listeleri
bash
# Türkiye kanalları
python m3u_checker.py "https://iptv-org.github.io/iptv/countries/tr.m3u"

# Dünya kanalları
python m3u_checker.py "https://iptv-org.github.io/iptv/index.m3u"
Proxy Destekli Kullanım
proxies.txt dosyası oluşturun:

text
http://user:pass@192.168.1.1:8080
socks5://user:pass@192.168.1.1:9050
Script içinden proxy dosyasını seçin.

📁 Çıktı Dosyaları
Dosya	İçerik
canli_listesi.m3u	Sadece çalışan kanallar (VLC'de açın)
sonuclar.json	JSON formatında detaylı sonuç
tarama_raporu.txt	Okunabilir rapor
olu_linkler.txt	Çalışmayan linkler
📊 Ekran Görüntüsü
text
================================================
TARAMA BASLADI
================================================
Toplam Kanal: 11458
Thread Sayisi: 15
================================================

[████████████████████████░░░░░░░░░░░░] %65.2 (7450/11458) | CANLI: TRT 1 HD
⚙️ Yapılandırma
Scriptin başındaki değişkenleri düzenleyebilirsiniz:

python
TIMEOUT = 6      # Bağlantı zaman aşımı (saniye)
THREADS = 15     # Eşzamanlı thread sayısı
⚠️ Uyarı
Bu script sadece eğitim ve kişisel kullanım içindir. Sahibi olduğunuz veya izin aldığınız M3U listelerini temizlemek için kullanın. Yetkisiz erişim veya korsan yayınlardan script yazarı sorumlu değildir.

📞 İletişim
Yazar: ossiqn

Web: https://ossiqn.com.tr

Telegram: t.me/ossiqn

⭐ Beğendiyseniz Yıldız Bırakın
GitHub'daki repoyu yıldızlamayı unutmayın!

📜 Lisans
MIT License - Özgürce kullanın, paylaşın, geliştirin.
