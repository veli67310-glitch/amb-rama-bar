#!/usr/bin/env python3
"""
VFS Global Bot Başlatıcı
Tüm sistemi kontrol eder ve botu başlatır
"""

import sys
import os
import json
import logging
import subprocess
from datetime import datetime

# Logging setup - Windows UTF-8 uyumluluğu için
import locale
import codecs

# Windows konsol kodlaması düzeltmesi
if sys.platform == 'win32':
    # Windows konsol için UTF-8 desteği
    try:
        # Windows 10 1903+ için UTF-8 desteği
        import os
        os.system('chcp 65001 >nul 2>&1')
        
        # stdout/stderr için UTF-8 encoding
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
        else:
            # Eski Python sürümleri için fallback
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)
    except:
        pass

# Logging setup
try:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('vfs_bot_startup.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
except:
    # Fallback basic logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
logger = logging.getLogger(__name__)

class VFSBotStarter:
    """VFS Bot başlatıcı sınıfı"""
    
    def __init__(self):
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_file = os.path.join(self.script_dir, 'vfs_telegram_config.json')
        self.config = None
        
    def load_config(self):
        """Konfigürasyonu yükle"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                logger.info("[BASARILI] Konfigürasyon yüklendi")
                return True
            else:
                logger.error("[HATA] Konfigürasyon dosyası bulunamadı")
                return False
        except Exception as e:
            logger.error(f"[HATA] Konfigürasyon yükleme hatası: {e}")
            return False
    
    def check_requirements(self):
        """Gerekli paketlerin kurulu olup olmadığını kontrol et"""
        logger.info("[PAKET] Paket gereksinimleri kontrol ediliyor...")
        
        requirements_file = os.path.join(self.script_dir, 'requirements.txt')
        
        if not os.path.exists(requirements_file):
            logger.error("[HATA] requirements.txt dosyası bulunamadı")
            return False
        
        try:
            # pip freeze çıktısını al
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'freeze'],
                capture_output=True,
                text=True,
                check=True
            )
            
            installed_packages = result.stdout.lower()
            
            # requirements.txt'i oku
            with open(requirements_file, 'r', encoding='utf-8') as f:
                requirements = f.readlines()
            
            missing_packages = []
            
            for req in requirements:
                req = req.strip()
                if req and not req.startswith('#'):
                    # Paket adını al (version bilgilerini kaldır)
                    package_name = req.split('>=')[0].split('==')[0].split('<')[0].strip()
                    
                    if package_name and package_name.lower() not in installed_packages:
                        missing_packages.append(req)
            
            if missing_packages:
                logger.warning(f"[UYARI] Eksik paketler: {', '.join(missing_packages)}")
                
                # Otomatik kurulum teklifi
                install = input("Eksik paketleri otomatik kurmak ister misiniz? (y/N): ").strip().lower()
                
                if install == 'y':
                    return self.install_requirements()
                else:
                    logger.info("[BILGI] Manuel kurulum için: pip install -r requirements.txt")
                    return False
            else:
                logger.info("[BASARILI] Tüm gerekli paketler kurulu")
                return True
                
        except Exception as e:
            logger.error(f"[HATA] Paket kontrolü hatası: {e}")
            return False
    
    def install_requirements(self):
        """Gerekli paketleri kur"""
        logger.info("[KURULUM] Paketler kuruluyor...")
        
        try:
            requirements_file = os.path.join(self.script_dir, 'requirements.txt')
            
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', requirements_file],
                check=True,
                capture_output=True,
                text=True
            )
            
            logger.info("[BASARILI] Paketler başarıyla kuruldu")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"[HATA] Paket kurulum hatası: {e}")
            logger.error(f"Hata detayı: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"[HATA] Kurulum genel hatası: {e}")
            return False
    
    def validate_config(self):
        """Konfigürasyonu doğrula"""
        logger.info("[KONFIG] Konfigürasyon doğrulanıyor...")
        
        if not self.config:
            logger.error("[HATA] Konfigürasyon yüklenmemiş")
            return False
        
        critical_fields = [
            ('telegram', 'bot_token'),
            ('user_credentials', 'email'),
            ('user_credentials', 'password'),
            ('sms_config', 'phone_number'),
            ('form_data', 'first_name'),
            ('form_data', 'last_name')
        ]
        
        missing_fields = []
        
        for section, field in critical_fields:
            try:
                value = self.config[section][field]
                if not value or value in ['', 'your_email@example.com', 'your_password', 'Your_First_Name']:
                    missing_fields.append(f"{section}.{field}")
            except KeyError:
                missing_fields.append(f"{section}.{field}")
        
        if missing_fields:
            logger.warning(f"[UYARI] Eksik/varsayılan konfigürasyonlar: {', '.join(missing_fields)}")
            
            print("\n[KONFIG] KONFİGÜRASYON GEREKLİ!")
            print("Lütfen aşağıdaki bilgileri vfs_telegram_config.json dosyasında güncelleyin:")
            print(f"[EKSIK] Eksik alanlar: {', '.join(missing_fields)}")
            
            configure = input("\nKonfigürasyonu şimdi düzenlemek ister misiniz? (y/N): ").strip().lower()
            
            if configure == 'y':
                self.interactive_config()
                return True
            else:
                return False
        else:
            logger.info("[BASARILI] Konfigürasyon doğrulandı")
            return True
    
    def interactive_config(self):
        """İnteraktif konfigürasyon"""
        print("\n[KONFIG] İnteraktif Konfigürasyon")
        print("=" * 40)
        
        try:
            # Telegram Bot Token
            if not self.config['telegram']['bot_token'] or self.config['telegram']['bot_token'] == '':
                bot_token = input("Telegram Bot Token: ").strip()
                if bot_token:
                    self.config['telegram']['bot_token'] = bot_token
            
            # VFS Email
            if (not self.config['user_credentials']['email'] or 
                self.config['user_credentials']['email'] == 'your_email@example.com'):
                email = input("VFS Email: ").strip()
                if email:
                    self.config['user_credentials']['email'] = email
            
            # VFS Password
            if (not self.config['user_credentials']['password'] or 
                self.config['user_credentials']['password'] == 'your_password'):
                password = input("VFS Password: ").strip()
                if password:
                    self.config['user_credentials']['password'] = password
            
            # Phone Number
            if (not self.config['sms_config']['phone_number'] or 
                self.config['sms_config']['phone_number'] == '+90555XXXXXXX'):
                phone = input("Telefon Numarası (+90555XXXXXXX): ").strip()
                if phone:
                    self.config['sms_config']['phone_number'] = phone
            
            # First Name
            if (not self.config['form_data']['first_name'] or 
                self.config['form_data']['first_name'] == 'Your_First_Name'):
                first_name = input("İsim: ").strip()
                if first_name:
                    self.config['form_data']['first_name'] = first_name
            
            # Last Name
            if (not self.config['form_data']['last_name'] or 
                self.config['form_data']['last_name'] == 'Your_Last_Name'):
                last_name = input("Soyisim: ").strip()
                if last_name:
                    self.config['form_data']['last_name'] = last_name
            
            # Konfigürasyonu kaydet
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            
            print("[BASARILI] Konfigürasyon kaydedildi")
            logger.info("[BASARILI] İnteraktif konfigürasyon tamamlandı")
            
        except Exception as e:
            logger.error(f"[HATA] İnteraktif konfigürasyon hatası: {e}")
    
    def run_system_test(self):
        """Sistem testini çalıştır"""
        logger.info("[TEST] Sistem testi çalıştırılıyor...")
        
        test_script = os.path.join(self.script_dir, 'test_system.py')
        
        if not os.path.exists(test_script):
            logger.warning("[UYARI] Test scripti bulunamadı, test atlanıyor")
            return True
        
        try:
            result = subprocess.run(
                [sys.executable, test_script],
                capture_output=True,
                text=True,
                timeout=300  # 5 dakika timeout
            )
            
            if result.returncode == 0:
                logger.info("[BASARILI] Sistem testi başarılı")
                return True
            else:
                logger.error(f"[HATA] Sistem testi başarısız: {result.stderr}")
                
                # Test sonucunu göster
                print("\n📊 SİSTEM TEST SONUCU:")
                print(result.stdout)
                
                continue_anyway = input("Teste rağmen devam etmek ister misiniz? (y/N): ").strip().lower()
                return continue_anyway == 'y'
                
        except subprocess.TimeoutExpired:
            logger.error("[HATA] Sistem testi zaman aşımına uğradı")
            return False
        except Exception as e:
            logger.error(f"[HATA] Sistem testi hatası: {e}")
            return False
    
    def start_bot(self, bot_type='telegram'):
        """Botu başlat"""
        logger.info(f"[START] {bot_type.title()} bot başlatılıyor...")
        
        try:
            if bot_type == 'telegram':
                bot_script = os.path.join(self.script_dir, 'vfs_telegram_bot.py')
            elif bot_type == 'edge':
                bot_script = os.path.join(self.script_dir, 'vfsedge.py')
            elif bot_type == 'sms':
                bot_script = os.path.join(self.script_dir, 'vfs_sms_integration.py')
            else:
                logger.error(f"[HATA] Bilinmeyen bot tipi: {bot_type}")
                return False
            
            if not os.path.exists(bot_script):
                logger.error(f"[HATA] Bot scripti bulunamadı: {bot_script}")
                return False
            
            print(f"\n[START] {bot_type.title()} Bot Başlatılıyor...")
            print("=" * 40)
            print("[BILGI] Bot çalışmaya başlayacak...")
            print("[BILGI] Durdurmak için Ctrl+C kullanın")
            print("=" * 40)
            
            # Bot'u başlat
            subprocess.run([sys.executable, bot_script], check=True)
            
            return True
            
        except KeyboardInterrupt:
            print("\n[DURDUR] Bot kullanıcı tarafından durduruldu")
            logger.info("[DURDUR] Bot kullanıcı tarafından durduruldu")
            return True
        except Exception as e:
            logger.error(f"[HATA] Bot başlatma hatası: {e}")
            return False
    
    def show_menu(self):
        """Ana menüyü göster"""
        print("\n[VFS] VFS GLOBAL BOT BAŞLATICI")
        print("=" * 40)
        print("1. [TELEGRAM] Telegram Bot'u Başlat")
        print("2. [EDGE] Edge Multi-Tab Bot'u Başlat")
        print("3. [SMS] SMS Integration Bot'u Başlat")
        print("4. [TEST] Sistem Testini Çalıştır")
        print("5. [KONFIG] Konfigürasyonu Düzenle")
        print("6. [PAKET] Paketleri Yeniden Kur")
        print("0. [CIKIS] Çıkış")
        print("=" * 40)
        
        choice = input("Seçiminiz (0-6): ").strip()
        return choice
    
    def run(self):
        """Ana çalıştırma fonksiyonu"""
        print("[VFS] VFS Global Bot Başlatıcı")
        print("=" * 50)
        print(f"[TARIH] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"[PLATFORM] Platform: {sys.platform}")
        print(f"[PYTHON] Python: {sys.version.split()[0]}")
        print("=" * 50)
        
        # İlk kurulum kontrolü
        logger.info("[KONTROL] İlk kurulum kontrolü...")
        
        if not self.load_config():
            logger.error("[HATA] Başlatma başarısız - konfigürasyon sorunu")
            return False
        
        # Ana döngü
        while True:
            try:
                choice = self.show_menu()
                
                if choice == '1':  # Telegram Bot
                    if self.check_requirements() and self.validate_config():
                        self.start_bot('telegram')
                    else:
                        input("Devam etmek için Enter tuşuna basın...")
                
                elif choice == '2':  # Edge Bot
                    if self.check_requirements():
                        self.start_bot('edge')
                    else:
                        input("Devam etmek için Enter tuşuna basın...")
                
                elif choice == '3':  # SMS Bot
                    if self.check_requirements():
                        self.start_bot('sms')
                    else:
                        input("Devam etmek için Enter tuşuna basın...")
                
                elif choice == '4':  # Sistem Testi
                    self.run_system_test()
                    input("Devam etmek için Enter tuşuna basın...")
                
                elif choice == '5':  # Konfigürasyon
                    self.interactive_config()
                    self.load_config()  # Reload
                    input("Devam etmek için Enter tuşuna basın...")
                
                elif choice == '6':  # Paket kurulumu
                    self.install_requirements()
                    input("Devam etmek için Enter tuşuna basın...")
                
                elif choice == '0':  # Çıkış
                    print("[CIKIS] Güle güle!")
                    logger.info("[CIKIS] Başlatıcı kapatıldı")
                    return True
                
                else:
                    print("[HATA] Geçersiz seçim!")
                    input("Devam etmek için Enter tuşuna basın...")
                    
            except KeyboardInterrupt:
                print("\n[IPTAL] İşlem iptal edildi")
                continue
            except Exception as e:
                logger.error(f"[HATA] Beklenmeyen hata: {e}")
                print(f"[HATA] Hata: {e}")
                input("Devam etmek için Enter tuşuna basın...")

def main():
    """Ana fonksiyon"""
    starter = VFSBotStarter()
    
    try:
        return starter.run()
    except KeyboardInterrupt:
        print("\n[CIKIS] Başlatıcı kapatıldı")
        return True
    except Exception as e:
        print(f"\n[HATA] Kritik hata: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)