#!/usr/bin/env python3
"""
VFS Global Bot Sistem Testi
Tüm modüllerin düzgün çalışıp çalışmadığını kontrol eder
"""

import sys
import os
import json
import logging
import importlib.util
from datetime import datetime

# Logging setup
# Windows UTF-8 uyumluluğu
if sys.platform == 'win32':
    try:
        import codecs
        os.system('chcp 65001 >nul 2>&1')
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_system.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VFSSystemTester:
    """VFS Bot sistem test sınıfı"""
    
    def __init__(self):
        self.test_results = {}
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        
    def test_imports(self):
        """Gerekli modüllerin import edilebilirliğini test et"""
        logger.info("📦 Import testleri başlatılıyor...")
        
        required_modules = [
            'selenium',
            'requests',
            'asyncio',
            'json',
            'logging',
            'telegram',
            'concurrent.futures'
        ]
        
        optional_modules = [
            'pyserial',
            'imaplib',
            'email',
            'twocaptcha',
            'undetected_chromedriver',
            'webdriver_manager'
        ]
        
        results = {"required": {}, "optional": {}}
        
        # Required modules test
        for module in required_modules:
            try:
                __import__(module)
                results["required"][module] = "✅ BAŞARILI"
                logger.info(f"✅ {module} - BAŞARILI")
            except ImportError as e:
                results["required"][module] = f"❌ BAŞARISIZ: {str(e)}"
                logger.error(f"❌ {module} - BAŞARISIZ: {e}")
        
        # Optional modules test
        for module in optional_modules:
            try:
                __import__(module)
                results["optional"][module] = "✅ BAŞARILI"
                logger.info(f"✅ {module} - BAŞARILI (opsiyonel)")
            except ImportError:
                results["optional"][module] = "⚠️ YOK (opsiyonel)"
                logger.warning(f"⚠️ {module} - YOK (opsiyonel)")
        
        self.test_results["imports"] = results
        return results
    
    def test_local_modules(self):
        """Yerel modüllerin yüklenmesini test et"""
        logger.info("🔧 Yerel modüller test ediliyor...")
        
        local_modules = [
            'sms_auto_handler.py',
            'vfs_sms_integration.py',
            'vfsedge.py',
            'vfs_telegram_bot.py'
        ]
        
        results = {}
        
        for module_file in local_modules:
            module_path = os.path.join(self.script_dir, module_file)
            module_name = module_file.replace('.py', '')
            
            try:
                if os.path.exists(module_path):
                    spec = importlib.util.spec_from_file_location(module_name, module_path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    results[module_file] = "✅ YÜKLENDI"
                    logger.info(f"✅ {module_file} - Başarıyla yüklendi")
                else:
                    results[module_file] = "❌ DOSYA BULUNAMADI"
                    logger.error(f"❌ {module_file} - Dosya bulunamadı")
                    
            except Exception as e:
                results[module_file] = f"❌ HATA: {str(e)}"
                logger.error(f"❌ {module_file} - Hata: {e}")
        
        self.test_results["local_modules"] = results
        return results
    
    def test_config_files(self):
        """Konfigürasyon dosyalarını test et"""
        logger.info("⚙️ Konfigürasyon dosyaları test ediliyor...")
        
        config_files = [
            'vfs_telegram_config.json',
            'requirements.txt'
        ]
        
        results = {}
        
        for config_file in config_files:
            config_path = os.path.join(self.script_dir, config_file)
            
            try:
                if os.path.exists(config_path):
                    if config_file.endswith('.json'):
                        # JSON dosyasını parse et
                        with open(config_path, 'r', encoding='utf-8') as f:
                            json.load(f)
                        results[config_file] = "✅ GEÇERLİ JSON"
                        logger.info(f"✅ {config_file} - Geçerli JSON formatı")
                    else:
                        results[config_file] = "✅ MEVCUT"
                        logger.info(f"✅ {config_file} - Dosya mevcut")
                else:
                    results[config_file] = "❌ DOSYA BULUNAMADI"
                    logger.error(f"❌ {config_file} - Dosya bulunamadı")
                    
            except json.JSONDecodeError as e:
                results[config_file] = f"❌ GEÇERSİZ JSON: {str(e)}"
                logger.error(f"❌ {config_file} - Geçersiz JSON: {e}")
            except Exception as e:
                results[config_file] = f"❌ HATA: {str(e)}"
                logger.error(f"❌ {config_file} - Hata: {e}")
        
        self.test_results["config_files"] = results
        return results
    
    def test_system_compatibility(self):
        """Sistem uyumluluğunu test et"""
        logger.info("💻 Sistem uyumluluğu test ediliyor...")
        
        results = {}
        
        # Python version
        python_version = sys.version
        results["python_version"] = f"✅ {python_version}"
        logger.info(f"✅ Python Version: {python_version}")
        
        # Operating System
        platform = sys.platform
        results["platform"] = f"✅ {platform}"
        logger.info(f"✅ Platform: {platform}")
        
        # Windows specific tests
        if platform == 'win32':
            results["windows_compatibility"] = "✅ Windows uyumluluğu aktif"
            logger.info("✅ Windows uyumluluğu aktif")
        else:
            results["windows_compatibility"] = "ℹ️ Unix/Linux sistemi tespit edildi"
            logger.info("ℹ️ Unix/Linux sistemi tespit edildi")
        
        # Memory check
        import psutil
        memory = psutil.virtual_memory()
        results["memory"] = f"✅ RAM: {memory.total // (1024**3)}GB (Kullanılabilir: {memory.available // (1024**3)}GB)"
        logger.info(f"✅ RAM: {memory.total // (1024**3)}GB")
        
        self.test_results["system"] = results
        return results
    
    def test_webdriver_setup(self):
        """WebDriver kurulumunu test et"""
        logger.info("🌐 WebDriver test ediliyor...")
        
        results = {}
        
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.edge.options import Options as EdgeOptions
            from webdriver_manager.chrome import ChromeDriverManager
            from webdriver_manager.microsoft import EdgeChromiumDriverManager
            
            # Chrome WebDriver test
            try:
                chrome_options = Options()
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                
                from selenium.webdriver.chrome.service import Service
                service = Service(ChromeDriverManager().install())
                
                driver = webdriver.Chrome(service=service, options=chrome_options)
                driver.get("https://www.google.com")
                driver.quit()
                
                results["chrome_webdriver"] = "✅ Chrome WebDriver çalışıyor"
                logger.info("✅ Chrome WebDriver çalışıyor")
                
            except Exception as e:
                results["chrome_webdriver"] = f"❌ Chrome WebDriver hatası: {str(e)}"
                logger.error(f"❌ Chrome WebDriver hatası: {e}")
            
            # Edge WebDriver test
            try:
                edge_options = EdgeOptions()
                edge_options.add_argument("--headless")
                edge_options.add_argument("--no-sandbox")
                edge_options.add_argument("--disable-dev-shm-usage")
                
                from selenium.webdriver.edge.service import Service as EdgeService
                service = EdgeService(EdgeChromiumDriverManager().install())
                
                driver = webdriver.Edge(service=service, options=edge_options)
                driver.get("https://www.google.com")
                driver.quit()
                
                results["edge_webdriver"] = "✅ Edge WebDriver çalışıyor"
                logger.info("✅ Edge WebDriver çalışıyor")
                
            except Exception as e:
                results["edge_webdriver"] = f"❌ Edge WebDriver hatası: {str(e)}"
                logger.error(f"❌ Edge WebDriver hatası: {e}")
                
        except ImportError as e:
            results["webdriver_import"] = f"❌ WebDriver import hatası: {str(e)}"
            logger.error(f"❌ WebDriver import hatası: {e}")
        
        self.test_results["webdriver"] = results
        return results
    
    def test_sms_handlers(self):
        """SMS handler'ları test et"""
        logger.info("📱 SMS Handler'ları test ediliyor...")
        
        results = {}
        
        try:
            from sms_auto_handler import SMSCodeHandler
            
            # Manuel SMS handler test
            test_config = {
                "sms_method": "manual",
                "phone_number": "+90555XXXXXXX"
            }
            
            sms_handler = SMSCodeHandler(test_config)
            results["sms_handler_init"] = "✅ SMS Handler başlatıldı"
            logger.info("✅ SMS Handler başlatıldı")
            
            # Email config test (opsiyonel)
            try:
                import imaplib
                results["email_sms_support"] = "✅ Email SMS desteği mevcut"
                logger.info("✅ Email SMS desteği mevcut")
            except ImportError:
                results["email_sms_support"] = "⚠️ Email SMS desteği yok (opsiyonel)"
                logger.warning("⚠️ Email SMS desteği yok (opsiyonel)")
            
            # GSM Modem test (opsiyonel)
            try:
                import serial
                results["gsm_modem_support"] = "✅ GSM Modem desteği mevcut"
                logger.info("✅ GSM Modem desteği mevcut")
            except ImportError:
                results["gsm_modem_support"] = "⚠️ GSM Modem desteği yok (opsiyonel)"
                logger.warning("⚠️ GSM Modem desteği yok (opsiyonel)")
                
        except Exception as e:
            results["sms_handler_error"] = f"❌ SMS Handler hatası: {str(e)}"
            logger.error(f"❌ SMS Handler hatası: {e}")
        
        self.test_results["sms_handlers"] = results
        return results
    
    def generate_report(self):
        """Test raporunu oluştur ve göster"""
        logger.info("📊 Test raporu oluşturuluyor...")
        
        report = [
            "=" * 60,
            "🧪 VFS GLOBAL BOT SİSTEM TEST RAPORU",
            "=" * 60,
            f"📅 Test Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"💻 Platform: {sys.platform}",
            f"🐍 Python: {sys.version.split()[0]}",
            "",
            "📋 TEST SONUÇLARI:",
            ""
        ]
        
        # Test sonuçlarını formatlı olarak ekle
        for category, results in self.test_results.items():
            report.append(f"🔍 {category.upper()}")
            report.append("-" * 40)
            
            if isinstance(results, dict):
                for item, status in results.items():
                    report.append(f"  {item}: {status}")
            else:
                report.append(f"  {results}")
            
            report.append("")
        
        # Özet
        total_tests = sum(len(results) if isinstance(results, dict) else 1 for results in self.test_results.values())
        successful_tests = 0
        failed_tests = 0
        
        for results in self.test_results.values():
            if isinstance(results, dict):
                for status in results.values():
                    if "✅" in status:
                        successful_tests += 1
                    elif "❌" in status:
                        failed_tests += 1
            else:
                if "✅" in results:
                    successful_tests += 1
                elif "❌" in results:
                    failed_tests += 1
        
        report.extend([
            "📊 ÖZET",
            "=" * 60,
            f"✅ Başarılı: {successful_tests}",
            f"❌ Başarısız: {failed_tests}",
            f"⚠️ Uyarı: {total_tests - successful_tests - failed_tests}",
            f"📈 Başarı Oranı: {(successful_tests/total_tests)*100:.1f}%",
            "",
            "🔧 KURULUM ÖNERİLERİ:",
            "1. pip install -r requirements.txt",
            "2. Konfigürasyon dosyalarını düzenleyin",
            "3. VFS bilgilerinizi girin",
            "4. Telegram bot token'ını ayarlayın",
            "",
            "✅ Sistem hazır!" if failed_tests == 0 else "⚠️ Bazı sorunlar var, lütfen çözün!",
            ""
        ])
        
        report_text = "\n".join(report)
        
        # Konsola yazdır
        print(report_text)
        
        # Dosyaya kaydet
        with open('test_report.txt', 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        logger.info("📊 Test raporu 'test_report.txt' dosyasına kaydedildi")
        return report_text
    
    def run_all_tests(self):
        """Tüm testleri çalıştır"""
        logger.info("🚀 VFS Global Bot sistem testleri başlatılıyor...")
        
        try:
            self.test_imports()
            self.test_local_modules()
            self.test_config_files()
            self.test_system_compatibility()
            self.test_webdriver_setup()
            self.test_sms_handlers()
            
            return self.generate_report()
            
        except Exception as e:
            logger.error(f"❌ Test sırasında kritik hata: {e}")
            return f"❌ Test başarısız: {str(e)}"

def main():
    """Ana test fonksiyonu"""
    print("🧪 VFS Global Bot Sistem Testi")
    print("=" * 50)
    
    tester = VFSSystemTester()
    
    try:
        report = tester.run_all_tests()
        
        print("\n" + "=" * 50)
        print("✅ Test tamamlandı!")
        print("📄 Detaylı rapor: test_report.txt")
        print("📄 Log dosyası: test_system.log")
        
        return True
        
    except KeyboardInterrupt:
        print("\n🛑 Test kullanıcı tarafından durduruldu")
        return False
    except Exception as e:
        print(f"\n❌ Test hatası: {e}")
        return False

if __name__ == "__main__":
    # Gerekli paketlerin kurulu olup olmadığını kontrol et
    try:
        import psutil
    except ImportError:
        print("⚠️ psutil paketi eksik. Kuruluyor...")
        os.system("pip install psutil")
        import psutil
    
    success = main()
    sys.exit(0 if success else 1)