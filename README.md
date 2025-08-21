# 🤖 VFS Global Bot Sistemi

Bu sistem VFS Global Bulgaria vize başvuru sürecini otomatikleştirmek için geliştirilmiştir. 
SMS doğrulama, çoklu sekme desteği ve Telegram bot entegrasyonu ile eksiksiz çözüm sunar.

## 🌟 Özellikler

### 🔥 Ana Özellikler
- ✅ **Telegram Bot Entegrasyonu** - Uzaktan kontrol ve bildirimler
- ✅ **SMS Otomatik Alma** - 6 farklı SMS alma yöntemi
- ✅ **Çoklu Edge Sekmesi** - 3 kişi için aynı anda randevu arama
- ✅ **Anti-Detection** - İnsan benzeri davranış simülasyonu
- ✅ **Windows Uyumlu** - Windows 10/11 için optimize edilmiş
- ✅ **Captcha Çözme** - Otomatik 2Captcha entegrasyonu

### 📱 SMS Alma Yöntemleri
1. **Android SMS Gateway** - En pratik yöntem
2. **Email SMS Yönlendirme** - Operatör desteği ile
3. **GSM Modem** - Donanım ile güvenilir
4. **Webhook API** - Özel sunucu entegrasyonu
5. **SMS Servis API** - SMS-Activate, 5SIM gibi servisler
6. **Manuel Giriş** - Fallback yöntem

## 🚀 Hızlı Başlangıç

### 1. Sistem Kurulumu

```bash
# Gerekli paketleri kur
pip install -r requirements.txt

# Sistem testini çalıştır
python test_system.py
```

### 2. Kolay Başlatma

```bash
# Başlatıcıyı çalıştır (önerilen)
python start_vfs_bot.py
```

### 3. Elle Konfigürasyon

`vfs_telegram_config.json` dosyasını düzenleyin:

```json
{
    "telegram": {
        "bot_token": "YOUR_BOT_TOKEN"
    },
    "user_credentials": {
        "email": "your_vfs_email@example.com",
        "password": "your_vfs_password"
    },
    "sms_config": {
        "sms_method": "android_app",
        "phone_number": "+90555XXXXXXX"
    },
    "form_data": {
        "first_name": "Your_Name",
        "last_name": "Your_Surname"
    }
}
```

## 🔧 Bot Kullanımı

### Telegram Bot Komutları

- `/start` - Botu başlat
- `/config` - Konfigürasyonu ayarla
- `/sms` - SMS ayarlarını yapılandır
- `/search` - Tek randevu ara
- `/search_multi` - 3 kişi için çoklu arama (Edge)
- `/status` - Bot durumunu kontrol et
- `/stop` - Aramayı durdur

### Çoklu Edge Bot Özelliği

```bash
# Edge çoklu sekme botunu direkt çalıştır
python vfsedge.py
```

3 gizli Edge sekmesinde aynı anda:
- Aynı VFS hesabı ile giriş
- 3 farklı kişi için randevu arama
- SMS karışmasını önlemek için 20s gecikme
- Real-time Telegram bildirimleri

## 📋 Dosya Yapısı

```
vfs-bot/
├── 📄 start_vfs_bot.py      # Ana başlatıcı (ÖNERİLEN)
├── 🤖 vfs_telegram_bot.py   # Telegram bot
├── 🌐 vfsedge.py            # Edge çoklu sekme bot
├── 📱 sms_auto_handler.py   # SMS alma sistemi
├── 🔧 vfs_sms_integration.py # SMS entegrasyonu
├── 🧪 test_system.py        # Sistem test aracı
├── ⚙️ vfs_telegram_config.json # Konfigürasyon
├── 📦 requirements.txt      # Gerekli paketler
└── 📖 README.md            # Bu dosya
```

## 🔧 SMS Kurulum Örnekleri

### Android SMS Gateway (Önerilen)
1. Android cihazınıza SMS Gateway uygulaması kurun
2. API URL ve key'i alın
3. Konfigürasyon:
```json
{
    "sms_config": {
        "sms_method": "android_app",
        "android_config": {
            "api_url": "http://192.168.1.100:8080",
            "api_key": "your-api-key"
        }
    }
}
```

### Email SMS Yönlendirme
1. Operatörünüzde SMS-to-Email aktifleştirin
2. Gmail uygulama şifresi oluşturun
3. Konfigürasyon:
```json
{
    "sms_config": {
        "sms_method": "email",
        "email_config": {
            "server": "imap.gmail.com",
            "username": "your-email@gmail.com",
            "password": "your-app-password"
        }
    }
}
```

## 🛠️ Gelişmiş Kullanım

### Komut Satırından Çalıştırma

```bash
# Telegram bot
python vfs_telegram_bot.py

# Edge çoklu bot  
python vfsedge.py

# SMS entegrasyon testi
python vfs_sms_integration.py

# Sistem testi
python test_system.py
```

### Test Modları

```bash
# Sadece import testleri
python -c "from test_system import VFSSystemTester; VFSSystemTester().test_imports()"

# WebDriver testleri
python -c "from test_system import VFSSystemTester; VFSSystemTester().test_webdriver_setup()"
```

## 🐛 Sorun Giderme

### ❌ WebDriver Hatası
```
SessionNotCreatedException: Message: session not created
```
**Çözüm:** Chrome/Edge güncelleyin veya driver'ı yenileyin:
```bash
pip install --upgrade webdriver-manager
```

### ❌ Telegram Bot Token Hatası
**Çözüm:** BotFather'dan yeni token alın ve config'e yazın

### ❌ SMS Kodu Alınamıyor
**Çözüm:** 
1. Telefon numarasını kontrol edin
2. SMS yöntemini değiştirin
3. Manuel fallback kullanın

### ❌ VFS Giriş Başarısız
**Çözüm:**
1. Email/şifre kontrolü yapın
2. VPN kullanmayı deneyin  
3. Farklı saatte deneyin

## ⚙️ Konfigürasyon Detayları

### Automation Ayarları
```json
{
    "automation": {
        "check_interval": 60,        # Kontrol aralığı (saniye)
        "max_attempts": 1000,        # Maksimum deneme sayısı
        "headless_mode": true,       # Görünmez tarayıcı
        "anti_detection_enabled": true # Anti-detection koruması
    }
}
```

### Form Verileri
```json
{
    "form_data": {
        "first_name": "Adınız",
        "last_name": "Soyadınız", 
        "phone": "+90555XXXXXXX",
        "date_of_birth": "01/01/1990",
        "passport_number": "U12345678",
        "nationality": "Turkish"
    }
}
```

## 📊 Performans

- 🚀 **SMS Alma**: 2-10 saniye
- ⚡ **Login Süresi**: 15-30 saniye  
- 🔍 **Randevu Arama**: 10-20 saniye
- 📈 **Toplam Süre**: 1-3 dakika (tek kişi)
- 🌐 **Çoklu Bot**: 3 kişi paralel ~ 5-10 dakika

## 🛡️ Güvenlik

### Önemli Uyarılar
⚠️ **Bu sistem eğitim amaçlıdır**
⚠️ **Sadece kendi hesabınız için kullanın**  
⚠️ **VFS kullanım şartlarına uygun hareket edin**
⚠️ **Aşırı kullanımdan kaçının (IP ban riski)**

### Gizlilik
- 🔐 Bilgileriniz sadece local olarak saklanır
- 🚫 Hiçbir veri 3. taraflara gönderilmez
- 🔑 Şifrelerinizi güvenli tutun
- 🌐 Mümkünse VPN kullanın

## 🆘 Yardım ve Destek

### Hızlı Test
```bash
python start_vfs_bot.py
# Menüden "4. Sistem Testini Çalıştır" seçin
```

### Log Dosyaları
- `vfs_bot_startup.log` - Başlatıcı logları
- `test_system.log` - Test logları  
- `test_report.txt` - Test raporu

### Sık Sorulan Sorular

**S: Hangi SMS yöntemi en iyi?**
C: Android SMS Gateway en pratik, GSM Modem en güvenilir

**S: Kaç randevu alabilirim?**
C: Edge çoklu bot ile aynı anda 3 randevu arayabilirsiniz

**S: Yasal mı?**
C: Kendi hesabınız için kullanım eğitim amaçlıdır

## 📄 Lisans

MIT License - Eğitim ve araştırma amaçlıdır.
Kullanım sorumluluğu tamamen kullanıcıya aittir.