#!/usr/bin/env python3
"""
VFS Global SMS Doğrulama Kodu Otomatik Alma Sistemi
Bu script telefonnuzdan gelen SMS kodlarını otomatik olarak alır ve VFS botuna iletir.
"""

import time
import re
import requests
import json
import asyncio
from datetime import datetime, timedelta
import logging

# SMS alma yöntemleri için kütüphaneler
try:
    import imaplib
    import email
    from email.mime.text import MIMEText
    IMAP_AVAILABLE = True
except ImportError:
    IMAP_AVAILABLE = False

try:
    import serial
    import serial.tools.list_ports
    GSM_MODEM_AVAILABLE = True
except ImportError:
    GSM_MODEM_AVAILABLE = False

try:
    from android_sms_gateway import AndroidSMSGateway
    ANDROID_SMS_AVAILABLE = True
except ImportError:
    ANDROID_SMS_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SMSCodeHandler:
    """SMS doğrulama kodlarını otomatik alma ve işleme sınıfı"""
    
    def __init__(self, config):
        self.config = config
        self.method = config.get('sms_method', 'manual')  # manual, email, gsm_modem, android_app, webhook
        self.phone_number = config.get('phone_number', '')
        self.last_code_time = None
        
    def get_verification_code(self, timeout=300):
        """
        SMS doğrulama kodunu belirtilen yönteme göre al
        
        Args:
            timeout (int): Maksimum bekleme süresi (saniye)
        
        Returns:
            str: Doğrulama kodu veya None
        """
        logger.info(f"SMS kodu bekleniyor... Yöntem: {self.method}")
        
        if self.method == 'email':
            return self._get_code_from_email(timeout)
        elif self.method == 'gsm_modem':
            return self._get_code_from_gsm_modem(timeout)
        elif self.method == 'android_app':
            return self._get_code_from_android_app(timeout)
        elif self.method == 'webhook':
            return self._get_code_from_webhook(timeout)
        elif self.method == 'api_service':
            return self._get_code_from_api_service(timeout)
        else:
            return self._get_code_manually(timeout)
    
    def _get_code_from_email(self, timeout):
        """Email üzerinden SMS kodu al (email ile SMS yönlendirmesi olan operatörler için)"""
        if not IMAP_AVAILABLE:
            logger.error("IMAP kütüphanesi bulunamadı")
            return self._get_code_manually(timeout)
        
        try:
            email_config = self.config.get('email_config', {})
            
            if not all([email_config.get('server'), email_config.get('username'), email_config.get('password')]):
                logger.error("Email konfigürasyonu eksik")
                return self._get_code_manually(timeout)
            
            # IMAP bağlantısı
            mail = imaplib.IMAP4_SSL(email_config['server'])
            mail.login(email_config['username'], email_config['password'])
            mail.select('inbox')
            
            start_time = time.time()
            while time.time() - start_time < timeout:
                # Son 5 dakikadaki emailları kontrol et
                since_date = (datetime.now() - timedelta(minutes=5)).strftime("%d-%b-%Y")
                
                # VFS'den gelen emailları ara
                search_criteria = f'(FROM "visa.vfsglobal.com" OR FROM "vfsglobal.com" OR SUBJECT "verification" OR SUBJECT "code") SINCE {since_date}'
                result, data = mail.search(None, search_criteria)
                
                if result == 'OK' and data[0]:
                    # En son emaili al
                    latest_email_id = data[0].split()[-1]
                    result, data = mail.fetch(latest_email_id, '(RFC822)')
                    
                    if result == 'OK':
                        email_body = data[0][1].decode('utf-8')
                        msg = email.message_from_string(email_body)
                        
                        # Email içeriğinden kodu çıkar
                        code = self._extract_code_from_text(self._get_email_body(msg))
                        if code:
                            logger.info(f"Email'den kod alındı: {code}")
                            mail.logout()
                            return code
                
                time.sleep(10)  # 10 saniyede bir kontrol et
            
            mail.logout()
            logger.warning("Email'den kod alınamadı, manuel girişe geçiliyor")
            return self._get_code_manually(timeout)
            
        except Exception as e:
            logger.error(f"Email'den kod alma hatası: {e}")
            return self._get_code_manually(timeout)
    
    def _get_code_from_gsm_modem(self, timeout):
        """GSM modem üzerinden SMS kodu al"""
        if not GSM_MODEM_AVAILABLE:
            logger.error("pyserial kütüphanesi bulunamadı")
            return self._get_code_manually(timeout)
        
        try:
            gsm_config = self.config.get('gsm_config', {})
            port = gsm_config.get('port', 'COM3')  # Windows için COM3, Linux için /dev/ttyUSB0
            baudrate = gsm_config.get('baudrate', 9600)
            
            # Seri port bağlantısı
            ser = serial.Serial(port, baudrate, timeout=1)
            time.sleep(2)
            
            # GSM modemi başlat
            ser.write(b'AT\r\n')
            time.sleep(1)
            
            # SMS formatını text moduna ayarla
            ser.write(b'AT+CMGF=1\r\n')
            time.sleep(1)
            
            start_time = time.time()
            while time.time() - start_time < timeout:
                # Yeni SMS'leri oku
                ser.write(b'AT+CMGL="UNREAD"\r\n')
                time.sleep(2)
                
                response = ser.read_all().decode('utf-8', errors='ignore')
                
                # SMS'lerden VFS kodunu ara
                if 'VFS' in response or 'verification' in response.lower():
                    code = self._extract_code_from_text(response)
                    if code:
                        logger.info(f"GSM modem'den kod alındı: {code}")
                        
                        # SMS'i okundu olarak işaretle
                        ser.write(b'AT+CMGD=1,1\r\n')  # Okunmuş SMS'leri sil
                        time.sleep(1)
                        
                        ser.close()
                        return code
                
                time.sleep(15)  # 15 saniyede bir kontrol et
            
            ser.close()
            logger.warning("GSM modem'den kod alınamadı")
            return self._get_code_manually(timeout)
            
        except Exception as e:
            logger.error(f"GSM modem hatası: {e}")
            return self._get_code_manually(timeout)
    
    def _get_code_from_android_app(self, timeout):
        """Android SMS Gateway app üzerinden kod al"""
        try:
            android_config = self.config.get('android_config', {})
            api_url = android_config.get('api_url', 'http://192.168.1.100:8080')  # Android cihazın IP'si
            api_key = android_config.get('api_key', '')
            
            if not api_key:
                logger.error("Android SMS Gateway API key eksik")
                return self._get_code_manually(timeout)
            
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    # Android cihazdan SMS'leri al
                    headers = {'Authorization': f'Bearer {api_key}'}
                    response = requests.get(
                        f'{api_url}/api/sms/recent',
                        headers=headers,
                        params={'limit': 10, 'since': int(start_time)},
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        sms_list = response.json()
                        
                        for sms in sms_list:
                            if any(keyword in sms.get('body', '').lower() for keyword in ['vfs', 'verification', 'code']):
                                code = self._extract_code_from_text(sms.get('body', ''))
                                if code:
                                    logger.info(f"Android app'den kod alındı: {code}")
                                    return code
                
                except requests.RequestException as e:
                    logger.error(f"Android API hatası: {e}")
                
                time.sleep(10)
            
            logger.warning("Android app'den kod alınamadı")
            return self._get_code_manually(timeout)
            
        except Exception as e:
            logger.error(f"Android SMS Gateway hatası: {e}")
            return self._get_code_manually(timeout)
    
    def _get_code_from_webhook(self, timeout):
        """Webhook üzerinden kod al (kendi sunucunuz varsa)"""
        try:
            webhook_config = self.config.get('webhook_config', {})
            webhook_url = webhook_config.get('url', 'https://your-server.com/api/sms-codes')
            api_key = webhook_config.get('api_key', '')
            
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    headers = {}
                    if api_key:
                        headers['Authorization'] = f'Bearer {api_key}'
                    
                    # Son SMS kodlarını kontrol et
                    response = requests.get(
                        webhook_url,
                        headers=headers,
                        params={
                            'phone': self.phone_number,
                            'since': int(start_time),
                            'provider': 'vfs'
                        },
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data.get('code'):
                            logger.info(f"Webhook'dan kod alındı: {data['code']}")
                            return data['code']
                
                except requests.RequestException as e:
                    logger.error(f"Webhook hatası: {e}")
                
                time.sleep(10)
            
            logger.warning("Webhook'dan kod alınamadı")
            return self._get_code_manually(timeout)
            
        except Exception as e:
            logger.error(f"Webhook hatası: {e}")
            return self._get_code_manually(timeout)
    
    def _get_code_from_api_service(self, timeout):
        """SMS API servisi üzerinden kod al (ücretli servisler)"""
        try:
            api_config = self.config.get('api_service_config', {})
            service_type = api_config.get('type', 'sms-activate')  # sms-activate, 5sim, etc.
            api_key = api_config.get('api_key', '')
            
            if service_type == 'sms-activate' and api_key:
                return self._get_code_from_sms_activate(api_key, timeout)
            elif service_type == '5sim' and api_key:
                return self._get_code_from_5sim(api_key, timeout)
            else:
                logger.error("Desteklenmeyen SMS API servisi")
                return self._get_code_manually(timeout)
                
        except Exception as e:
            logger.error(f"SMS API servisi hatası: {e}")
            return self._get_code_manually(timeout)
    
    def _get_code_from_sms_activate(self, api_key, timeout):
        """SMS-Activate.org servisi üzerinden kod al"""
        try:
            # Numara satın al
            response = requests.get(
                'https://sms-activate.org/stubs/handler_api.php',
                params={
                    'api_key': api_key,
                    'action': 'getNumber',
                    'service': 'vf',  # VFS için service kodu
                    'country': '12'  # Türkiye
                }
            )
            
            if 'ACCESS_NUMBER' in response.text:
                activation_id, phone = response.text.split(':')[1:3]
                logger.info(f"SMS-Activate'den numara alındı: {phone}")
                
                # SMS kodunu bekle
                start_time = time.time()
                while time.time() - start_time < timeout:
                    response = requests.get(
                        'https://sms-activate.org/stubs/handler_api.php',
                        params={
                            'api_key': api_key,
                            'action': 'getStatus',
                            'id': activation_id
                        }
                    )
                    
                    if 'STATUS_OK' in response.text:
                        code = response.text.split(':')[1]
                        logger.info(f"SMS-Activate'den kod alındı: {code}")
                        
                        # Aktivasyonu tamamla
                        requests.get(
                            'https://sms-activate.org/stubs/handler_api.php',
                            params={
                                'api_key': api_key,
                                'action': 'setStatus',
                                'status': '6',
                                'id': activation_id
                            }
                        )
                        
                        return code
                    
                    time.sleep(10)
                
                # Zaman aşımı durumunda iptal et
                requests.get(
                    'https://sms-activate.org/stubs/handler_api.php',
                    params={
                        'api_key': api_key,
                        'action': 'setStatus',
                        'status': '8',
                        'id': activation_id
                    }
                )
            
            return self._get_code_manually(timeout)
            
        except Exception as e:
            logger.error(f"SMS-Activate hatası: {e}")
            return self._get_code_manually(timeout)
    
    def _get_code_manually(self, timeout):
        """Manuel kod girişi"""
        logger.info(f"SMS kodunu manuel olarak girin (Telefon: {self.phone_number})")
        
        try:
            # Windows ve Unix sistemleri için farklı timeout mekanizması
            import sys
            
            if sys.platform == 'win32':
                # Windows için basit input (timeout yok)
                print(f"⏰ {timeout} saniye içinde SMS kodunu girin...")
                code = input("VFS SMS doğrulama kodunu girin: ").strip()
                if self._validate_code(code):
                    return code
                print("Geçersiz kod formatı! 4-8 haneli sayı giriniz.")
                return None
            else:
                # Unix sistemler için signal ile timeout
                import signal
                
                def timeout_handler(signum, frame):
                    raise TimeoutError("Zaman aşımı")
                
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(timeout)
                
                try:
                    while True:
                        code = input("VFS SMS doğrulama kodunu girin: ").strip()
                        if self._validate_code(code):
                            signal.alarm(0)  # Timeout'u iptal et
                            return code
                        print("Geçersiz kod formatı! 4-8 haneli sayı giriniz.")
                except TimeoutError:
                    print("\nZaman aşımı! Manuel giriş için çok geç.")
                    return None
                finally:
                    signal.alarm(0)
                
        except Exception as e:
            logger.error(f"Manuel kod girişi hatası: {e}")
            return None
    
    def _extract_code_from_text(self, text):
        """Metin içinden doğrulama kodunu çıkar"""
        if not text:
            return None
        
        # Farklı kod formatlarını ara
        patterns = [
            r'(?:code|kod|verification|doğrulama)[\s:]*(\d{4,8})',  # "Code: 123456"
            r'(\d{6})',  # 6 haneli sayı
            r'(\d{4})',  # 4 haneli sayı
            r'(\d{5})',  # 5 haneli sayı
            r'(\d{8})'   # 8 haneli sayı
        ]
        
        text_lower = text.lower()
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                if self._validate_code(match):
                    return match
        
        return None
    
    def _validate_code(self, code):
        """Kod formatını doğrula"""
        if not code:
            return False
        
        # Sadece rakam içermeli ve 4-8 haneli olmalı
        if not code.isdigit():
            return False
        
        if len(code) < 4 or len(code) > 8:
            return False
        
        return True
    
    def _get_email_body(self, msg):
        """Email mesajından içeriği çıkar"""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body += part.get_payload(decode=True).decode('utf-8', errors='ignore')
        else:
            body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
        
        return body

# VFS Telegram Bot'a entegrasyon için yardımcı sınıf
class VFSSMSIntegration:
    """VFS Telegram Bot'a SMS kod alma entegrasyonu"""
    
    def __init__(self, telegram_bot, sms_config):
        self.telegram_bot = telegram_bot
        self.sms_handler = SMSCodeHandler(sms_config)
    
    async def get_verification_code_async(self, chat_id, timeout=300):
        """Asenkron SMS kod alma"""
        try:
            # Kullanıcıya bilgi ver
            await self.telegram_bot.send_message(
                chat_id, 
                f"📱 SMS doğrulama kodu bekleniyor...\n"
                f"📞 Telefon: {self.sms_handler.phone_number}\n"
                f"⏰ Timeout: {timeout} saniye\n"
                f"🔄 Yöntem: {self.sms_handler.method}"
            )
            
            # SMS kodunu al (farklı thread'de çalıştır)
            import concurrent.futures
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self.sms_handler.get_verification_code, timeout)
                
                # Progress göstergesi
                elapsed = 0
                while not future.done() and elapsed < timeout:
                    await asyncio.sleep(30)
                    elapsed += 30
                    
                    remaining = timeout - elapsed
                    if remaining > 0:
                        await self.telegram_bot.send_message(
                            chat_id,
                            f"⏳ SMS kodu bekleniyor... Kalan süre: {remaining} saniye"
                        )
                
                code = future.result(timeout=5)
                
                if code:
                    await self.telegram_bot.send_message(
                        chat_id,
                        f"✅ SMS doğrulama kodu alındı: {code}"
                    )
                    return code
                else:
                    await self.telegram_bot.send_message(
                        chat_id,
                        "❌ SMS doğrulama kodu alınamadı"
                    )
                    return None
                    
        except Exception as e:
            await self.telegram_bot.send_message(
                chat_id,
                f"❌ SMS kod alma hatası: {str(e)}"
            )
            return None

# Konfigürasyon örnekleri
SMS_CONFIG_EXAMPLES = {
    "email_method": {
        "sms_method": "email",
        "phone_number": "+90555XXXXXXX",
        "email_config": {
            "server": "imap.gmail.com",
            "username": "your-email@gmail.com",
            "password": "your-app-password",  # Gmail için uygulama şifresi
            "port": 993
        }
    },
    
    "gsm_modem_method": {
        "sms_method": "gsm_modem",
        "phone_number": "+90555XXXXXXX",
        "gsm_config": {
            "port": "COM3",  # Windows: COM3, Linux: /dev/ttyUSB0
            "baudrate": 9600,
            "timeout": 1
        }
    },
    
    "android_app_method": {
        "sms_method": "android_app",
        "phone_number": "+90555XXXXXXX",
        "android_config": {
            "api_url": "http://192.168.1.100:8080",  # Android cihazın IP adresi
            "api_key": "your-sms-gateway-api-key"
        }
    },
    
    "webhook_method": {
        "sms_method": "webhook",
        "phone_number": "+90555XXXXXXX",
        "webhook_config": {
            "url": "https://your-server.com/api/sms-codes",
            "api_key": "your-webhook-api-key"
        }
    },
    
    "sms_activate_method": {
        "sms_method": "api_service",
        "api_service_config": {
            "type": "sms-activate",
            "api_key": "your-sms-activate-api-key"
        }
    },
    
    "manual_method": {
        "sms_method": "manual",
        "phone_number": "+90555XXXXXXX"
    }
}

if __name__ == "__main__":
    # Test için örnek kullanım
    test_config = SMS_CONFIG_EXAMPLES["manual_method"]
    
    sms_handler = SMSCodeHandler(test_config)
    
    print("SMS Kod Alma Sistemi Test Ediliyor...")
    code = sms_handler.get_verification_code(timeout=60)
    
    if code:
        print(f"✅ Doğrulama kodu alındı: {code}")
    else:
        print("❌ Doğrulama kodu alınamadı")

"""
📱 SMS KOD ALMA YÖNTEMLERİ:

1. EMAIL YÖNTEMİ:
   - Operatörünüzün SMS-to-Email özelliğini aktifleştirin
   - Gmail/Outlook'tan IMAP ile SMS'leri okuyun
   - Ücretsiz ama kurulum gerektirir

2. GSM MODEM:
   - USB GSM modem kullanın
   - Direkt SIM karttan SMS alın
   - En güvenilir yöntem ama donanım gerektirir

3. ANDROID SMS GATEWAY:
   - Android cihazınıza SMS Gateway app kurun
   - HTTP API üzerinden SMS'leri alın
   - Mevcut telefonunuzu kullanın

4. WEBHOOK:
   - Kendi sunucunuzda SMS API geliştirin
   - Telekomünikasyon operatörü API'si kullanın
   - Profesyonel çözüm

5. SMS API SERVİSLERİ:
   - SMS-Activate, 5SIM gibi ücretli servisler
   - Sanal numara kiralayın
   - Hızlı ama ücretli

6. MANUEL GİRİŞ:
   - Kodları elle girin
   - Fallback yöntem
   - Güvenilir ama yavaş

💡 ÖNERİLER:
- Android SMS Gateway yöntemi çoğu kullanıcı için ideal
- GSM modem en güvenilir ama pahalı
- Email yöntemi ücretsiz alternatif
- Manuel giriş her zaman fallback olarak kullanılır

🔧 KURULUM:
1. Tercih ettiğiniz yöntemi seçin
2. Gerekli kütüphaneleri kurun
3. Konfigürasyonu güncelleyin
4. VFS bot'a entegre edin

⚠️ DİKKAT:
- Operatör SMS politikalarına uyun
- API limitlerini aşmayın
- Güvenlik ayarlarını kontrol edin
"""