#!/usr/bin/env python3
"""
VFS Global Edge Multi-Tab Automation
3 gizli Edge sekmesinde aynı VFS hesabıyla farklı kişiler için randevu arama
"""

import time
import asyncio
import threading
import logging
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from sms_auto_handler import SMSCodeHandler

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VFSEdgeMultiTabBot:
    """Edge 3 gizli sekme ile VFS otomasyonu"""
    
    def __init__(self, telegram_bot=None):
        # VFS hesap bilgileri (hepsi için aynı)
        self.vfs_credentials = {
            'email': '',  # Aynı VFS email
            'password': '',  # Aynı VFS şifre
            'phone': ''  # Aynı telefon numarası (SMS için)
        }
        
        # 3 farklı kişinin bilgileri
        self.persons_data = [
            {
                'first_name': 'Mehmet',
                'last_name': 'Demir',
                'birth_date': '15/03/1985',
                'passport_number': 'U87654321',
                'passport_expiry_date': '15/03/2035',
                'nationality': 'Turkish'
            },
            {
                'first_name': 'Fatma',
                'last_name': 'Kaya',
                'birth_date': '20/08/1992',
                'passport_number': 'U11223344',
                'passport_expiry_date': '20/08/2032',
                'nationality': 'Turkish'
            },
            {
                'first_name': 'Ali',
                'last_name': 'Özkan',
                'birth_date': '10/12/1988',
                'passport_number': 'U55667788',
                'passport_expiry_date': '10/12/2038',
                'nationality': 'Turkish'
            }
        ]
        
        self.telegram_bot = telegram_bot
        self.browser = None
        self.tabs = []
        self.results = {}
        self.sms_handler = None
        self.current_tab_index = 0
        
        # Timing ayarları
        self.tab_delay = 20  # Sekmeler arası 20 saniye
        self.sms_timeout = 300  # SMS için 5 dakika timeout
        
    def setup_sms_handler(self, sms_config):
        """SMS handler kurulumu"""
        try:
            self.sms_handler = SMSCodeHandler(sms_config)
            logger.info("✅ SMS handler kuruldu")
            return True
        except Exception as e:
            logger.error(f"❌ SMS handler hatası: {e}")
            return False
    
    def setup_edge_browser(self):
        """Edge tarayıcı gizli modda kurulum"""
        try:
            logger.info("🌐 Edge tarayıcı kurulumu başlatılıyor...")
            
            edge_options = EdgeOptions()
            
            # Gizli mod (InPrivate)
            edge_options.add_argument("--inprivate")
            
            # Anti-detection ayarları
            edge_options.add_argument("--no-sandbox")
            edge_options.add_argument("--disable-dev-shm-usage")
            edge_options.add_argument("--disable-blink-features=AutomationControlled")
            edge_options.add_argument("--disable-web-security")
            edge_options.add_argument("--allow-running-insecure-content")
            edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            edge_options.add_experimental_option('useAutomationExtension', False)
            
            # User agent
            edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0")
            
            # Pencere boyutu
            edge_options.add_argument("--window-size=1366,768")
            
            # EdgeDriver kurulumu
            service = EdgeService(EdgeChromiumDriverManager().install())
            self.browser = webdriver.Edge(service=service, options=edge_options)
            
            # Anti-detection script injection
            self.browser.execute_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
                Object.defineProperty(navigator, 'languages', {get: () => ['tr-TR', 'tr', 'en-US', 'en']});
                window.chrome = {runtime: {}, app: {isInstalled: false}};
                Object.defineProperty(navigator, 'permissions', {
                    get: () => ({
                        query: () => Promise.resolve({state: 'granted'})
                    })
                });
            """)
            
            logger.info("✅ Edge tarayıcı gizli modda başarıyla kuruldu")
            return True
            
        except Exception as e:
            logger.error(f"❌ Edge browser kurulum hatası: {e}")
            return False
    
    def create_three_tabs(self):
        """3 gizli sekme oluştur"""
        try:
            logger.info("📂 3 gizli sekme oluşturuluyor...")
            
            # İlk sekme (mevcut)
            self.browser.get("about:blank")
            self.tabs.append(self.browser.current_window_handle)
            
            # 2 ek sekme aç
            for i in range(2):
                self.browser.execute_script("window.open('about:blank', '_blank');")
                time.sleep(1)
            
            # Tüm sekme handle'larını al
            all_handles = self.browser.window_handles
            self.tabs = all_handles[:3]  # İlk 3 sekme
            
            logger.info(f"✅ {len(self.tabs)} gizli sekme oluşturuldu")
            
            # Her sekmeyi hazırla
            for i, tab_handle in enumerate(self.tabs):
                self.browser.switch_to.window(tab_handle)
                self.browser.get("https://visa.vfsglobal.com/bgr/tr/login")
                logger.info(f"📋 Sekme {i+1} VFS login sayfasında hazırlandı")
                time.sleep(2)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Sekme oluşturma hatası: {e}")
            return False
    
    async def process_all_tabs(self, chat_id=None):
        """3 sekmede sırayla işlem yap"""
        try:
            logger.info("🚀 3 sekmede VFS otomasyonu başlatılıyor...")
            
            if chat_id:
                await self.send_telegram_message(chat_id, "🚀 3 gizli Edge sekmesinde randevu arama başlatıldı!")
            
            # Her sekmeyi sırayla işle
            for tab_index in range(3):
                self.current_tab_index = tab_index
                person_data = self.persons_data[tab_index]
                
                logger.info(f"🔄 Sekme {tab_index + 1} işleniyor: {person_data['first_name']} {person_data['last_name']}")
                
                if chat_id:
                    await self.send_telegram_message(
                        chat_id, 
                        f"📋 Sekme {tab_index + 1}: {person_data['first_name']} {person_data['last_name']} için işlem başlatılıyor..."
                    )
                
                # Sekmeye geç
                self.browser.switch_to.window(self.tabs[tab_index])
                
                # Login işlemi
                login_success = await self.perform_vfs_login(tab_index + 1, chat_id)
                
                if login_success:
                    # Randevu arama
                    slots = await self.search_appointments(tab_index + 1, chat_id)
                    
                    if slots:
                        # Form doldurma ve rezervasyon
                        booking_success = await self.book_appointment(tab_index + 1, person_data, slots[0], chat_id)
                        
                        self.results[tab_index] = {
                            'success': booking_success,
                            'person': f"{person_data['first_name']} {person_data['last_name']}",
                            'slot': slots[0] if booking_success else None,
                            'tab': tab_index + 1
                        }
                        
                        if booking_success and chat_id:
                            await self.send_telegram_message(
                                chat_id,
                                f"🎉 BAŞARILI! Sekme {tab_index + 1}: {person_data['first_name']} için randevu alındı!\n"
                                f"📅 Tarih: {slots[0].get('date', 'Bilinmiyor')}\n"
                                f"⏰ Saat: {slots[0].get('time', 'Bilinmiyor')}"
                            )
                    else:
                        self.results[tab_index] = {
                            'success': False,
                            'person': f"{person_data['first_name']} {person_data['last_name']}",
                            'message': 'Mevcut slot bulunamadı',
                            'tab': tab_index + 1
                        }
                else:
                    self.results[tab_index] = {
                        'success': False,
                        'person': f"{person_data['first_name']} {person_data['last_name']}",
                        'message': 'VFS login başarısız',
                        'tab': tab_index + 1
                    }
                
                # Sonraki sekme için 20 saniye bekle (SMS karışmasın)
                if tab_index < 2:  # Son sekmede bekleme yok
                    logger.info(f"⏰ Sonraki sekme için {self.tab_delay} saniye bekleniyor...")
                    if chat_id:
                        await self.send_telegram_message(
                            chat_id,
                            f"⏰ SMS karışmaması için {self.tab_delay} saniye bekleniyor..."
                        )
                    await asyncio.sleep(self.tab_delay)
            
            # Sonuçları raporla
            await self.report_final_results(chat_id)
            
        except Exception as e:
            logger.error(f"❌ Multi-tab işlem hatası: {e}")
            if chat_id:
                await self.send_telegram_message(chat_id, f"❌ Hata: {str(e)}")
    
    async def perform_vfs_login(self, tab_number, chat_id=None):
        """VFS login işlemi (SMS ile)"""
        try:
            logger.info(f"🔐 Sekme {tab_number} - VFS login başlatılıyor...")
            
            # Email gir
            email_field = WebDriverWait(self.browser, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='mat_username'], input[type='email'], #mat_username"))
            )
            
            email_field.clear()
            # Human-like typing
            for char in self.vfs_credentials['email']:
                email_field.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            logger.info(f"📧 Sekme {tab_number} - Email girildi: {self.vfs_credentials['email']}")
            
            # Şifre gir
            password_field = self.browser.find_element(By.CSS_SELECTOR, "input[name='mat_password'], input[type='password'], #mat_password")
            password_field.clear()
            for char in self.vfs_credentials['password']:
                password_field.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            logger.info(f"🔑 Sekme {tab_number} - Şifre girildi")
            
            # Login butonu
            login_button = self.browser.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit'], .login-btn")
            login_button.click()
            
            logger.info(f"🔄 Sekme {tab_number} - Login butonuna tıklandı")
            time.sleep(5)
            
            # SMS doğrulama kontrolü
            current_url = self.browser.current_url.lower()
            page_source = self.browser.page_source.lower()
            
            sms_indicators = ['verify', 'verification', 'code', 'otp', 'sms', 'doğrulama', 'kod']
            needs_sms = any(indicator in current_url or indicator in page_source for indicator in sms_indicators)
            
            if needs_sms:
                logger.info(f"📱 Sekme {tab_number} - SMS doğrulama gerekli")
                if chat_id:
                    await self.send_telegram_message(
                        chat_id,
                        f"📱 Sekme {tab_number} - SMS doğrulama kodu gerekli, otomatik alınıyor..."
                    )
                
                # SMS kodu al
                sms_code = await self.get_sms_code_for_tab(tab_number, chat_id)
                
                if sms_code:
                    # SMS kod alanını bul
                    code_selectors = [
                        "input[name*='code']",
                        "input[name*='otp']",
                        "input[name*='verify']",
                        "input[id*='code']",
                        "input[placeholder*='code']",
                        "input[type='tel']",
                        "input[type='text'][maxlength='6']"
                    ]
                    
                    code_field = None
                    for selector in code_selectors:
                        try:
                            field = self.browser.find_element(By.CSS_SELECTOR, selector)
                            if field.is_displayed() and field.is_enabled():
                                code_field = field
                                break
                        except:
                            continue
                    
                    if code_field:
                        code_field.clear()
                        # Human-like SMS kod girişi
                        for digit in sms_code:
                            code_field.send_keys(digit)
                            time.sleep(random.uniform(0.1, 0.3))
                        
                        # Submit butonu
                        submit_selectors = [
                            "button[type='submit']",
                            "input[type='submit']",
                            ".verify-btn",
                            ".submit-btn"
                        ]
                        
                        for selector in submit_selectors:
                            try:
                                submit_button = self.browser.find_element(By.CSS_SELECTOR, selector)
                                if submit_button.is_displayed():
                                    submit_button.click()
                                    break
                            except:
                                continue
                        else:
                            # Enter tuşu dene
                            code_field.send_keys(Keys.ENTER)
                        
                        time.sleep(5)
                        logger.info(f"✅ Sekme {tab_number} - SMS kodu girildi: {sms_code}")
                        
                        if chat_id:
                            await self.send_telegram_message(
                                chat_id,
                                f"✅ Sekme {tab_number} - SMS kodu başarıyla girildi"
                            )
                    else:
                        logger.error(f"❌ Sekme {tab_number} - SMS kod giriş alanı bulunamadı")
                        return False
                else:
                    logger.error(f"❌ Sekme {tab_number} - SMS kodu alınamadı")
                    return False
            
            # Login başarı kontrolü
            time.sleep(3)
            current_url = self.browser.current_url.lower()
            
            success_indicators = ['dashboard', 'appointment', 'book', 'profile', 'welcome']
            login_successful = any(indicator in current_url for indicator in success_indicators)
            
            if login_successful:
                logger.info(f"✅ Sekme {tab_number} - VFS login başarılı!")
                return True
            else:
                logger.error(f"❌ Sekme {tab_number} - VFS login başarısız")
                return False
                
        except Exception as e:
            logger.error(f"❌ Sekme {tab_number} VFS login hatası: {e}")
            return False
    
    async def get_sms_code_for_tab(self, tab_number, chat_id=None):
        """Belirli sekme için SMS kodu al"""
        try:
            logger.info(f"📱 Sekme {tab_number} için SMS kodu bekleniyor...")
            
            if chat_id:
                await self.send_telegram_message(
                    chat_id,
                    f"📱 Sekme {tab_number} - SMS kodu bekleniyor... (Telefon: {self.vfs_credentials['phone']})"
                )
            
            # SMS handler'dan kod al
            start_time = time.time()
            
            while time.time() - start_time < self.sms_timeout:
                try:
                    # Async SMS alma
                    import concurrent.futures
                    
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(self.sms_handler.get_verification_code, 60)
                        
                        try:
                            code = future.result(timeout=65)
                            
                            if code and self.validate_sms_code(code):
                                logger.info(f"✅ Sekme {tab_number} için SMS kodu alındı: {code}")
                                return code
                            elif code:
                                logger.warning(f"⚠️ Sekme {tab_number} - Geçersiz SMS kodu: {code}")
                        except:
                            pass
                    
                    # 30 saniye bekle ve tekrar dene
                    await asyncio.sleep(30)
                    
                except Exception as e:
                    logger.error(f"SMS alma hatası: {e}")
                    await asyncio.sleep(10)
            
            logger.error(f"❌ Sekme {tab_number} - SMS kodu zaman aşımı")
            return None
            
        except Exception as e:
            logger.error(f"❌ SMS kod alma genel hatası: {e}")
            return None
    
    def validate_sms_code(self, code):
        """SMS kod doğrulama"""
        if not code or not isinstance(code, str):
            return False
        if not code.isdigit():
            return False
        if len(code) < 4 or len(code) > 8:
            return False
        return True
    
    async def search_appointments(self, tab_number, chat_id=None):
        """Randevu arama"""
        try:
            logger.info(f"🔍 Sekme {tab_number} - Randevu aranıyor...")
            
            # Appointment sayfasına git
            self.browser.get("https://visa.vfsglobal.com/bgr/tr/appointment")
            time.sleep(3)
            
            # Vize türü seç
            try:
                visa_select = self.browser.find_element(By.CSS_SELECTOR, "select[name*='visa'], #visa-type")
                select = Select(visa_select)
                select.select_by_value("tourist")
                time.sleep(2)
                logger.info(f"📋 Sekme {tab_number} - Vize türü seçildi: Tourist")
            except:
                pass
            
            # Lokasyon seç
            try:
                location_select = self.browser.find_element(By.CSS_SELECTOR, "select[name*='location'], #location")
                select = Select(location_select)
                select.select_by_value("sofia")
                time.sleep(2)
                logger.info(f"📍 Sekme {tab_number} - Lokasyon seçildi: Sofia")
            except:
                pass
            
            # Mevcut slotları ara
            available_slots = []
            
            slot_selectors = [
                ".appointment-slot.available",
                ".calendar-day.available",
                ".slot-available",
                "[data-available='true']",
                ".time-slot:not(.disabled)"
            ]
            
            for selector in slot_selectors:
                try:
                    slots = self.browser.find_elements(By.CSS_SELECTOR, selector)
                    for slot in slots:
                        if slot.is_displayed() and slot.is_enabled():
                            slot_info = {
                                'element': slot,
                                'text': slot.text.strip(),
                                'date': slot.get_attribute('data-date') or 'Unknown',
                                'time': slot.get_attribute('data-time') or 'Unknown'
                            }
                            available_slots.append(slot_info)
                            logger.info(f"📅 Sekme {tab_number} - Slot bulundu: {slot_info['text']}")
                except:
                    continue
            
            if available_slots:
                logger.info(f"✅ Sekme {tab_number} - {len(available_slots)} slot bulundu")
                if chat_id:
                    await self.send_telegram_message(
                        chat_id,
                        f"✅ Sekme {tab_number} - {len(available_slots)} mevcut slot bulundu!"
                    )
            else:
                logger.info(f"❌ Sekme {tab_number} - Mevcut slot yok")
                if chat_id:
                    await self.send_telegram_message(
                        chat_id,
                        f"❌ Sekme {tab_number} - Mevcut slot bulunamadı"
                    )
            
            return available_slots
            
        except Exception as e:
            logger.error(f"❌ Sekme {tab_number} randevu arama hatası: {e}")
            return []
    
    async def book_appointment(self, tab_number, person_data, slot, chat_id=None):
        """Randevu rezervasyonu"""
        try:
            logger.info(f"📝 Sekme {tab_number} - Randevu rezervasyonu: {person_data['first_name']}")
            
            # Slot'a tıkla
            slot['element'].click()
            time.sleep(3)
            
            # Form doldur
            await self.fill_appointment_form(tab_number, person_data, chat_id)
            
            # Submit
            try:
                submit_button = self.browser.find_element(By.CSS_SELECTOR, "button[type='submit'], .submit-btn, .book-btn")
                submit_button.click()
                time.sleep(5)
                logger.info(f"🔄 Sekme {tab_number} - Rezervasyon gönderildi")
            except:
                pass
            
            # Başarı kontrolü
            current_url = self.browser.current_url.lower()
            page_source = self.browser.page_source.lower()
            
            success_indicators = ['success', 'confirmed', 'booked', 'thank']
            booking_successful = any(indicator in current_url or indicator in page_source for indicator in success_indicators)
            
            if booking_successful:
                logger.info(f"🎉 Sekme {tab_number} - Rezervasyon başarılı!")
                return True
            else:
                logger.error(f"❌ Sekme {tab_number} - Rezervasyon başarısız")
                return False
                
        except Exception as e:
            logger.error(f"❌ Sekme {tab_number} rezervasyon hatası: {e}")
            return False
    
    async def fill_appointment_form(self, tab_number, person_data, chat_id=None):
        """Randevu formu doldur"""
        try:
            logger.info(f"📝 Sekme {tab_number} - Form dolduruluyor: {person_data['first_name']}")
            
            # Form alanları
            form_fields = {
                'first_name': ['input[name*="first"]', '#firstName'],
                'last_name': ['input[name*="last"]', '#lastName'],
                'passport_number': ['input[name*="passport"]', '#passport'],
                'birth_date': ['input[name*="birth"]', '#birthDate']
            }
            
            # Alanları doldur
            for field_name, selectors in form_fields.items():
                if field_name in person_data:
                    for selector in selectors:
                        try:
                            field = self.browser.find_element(By.CSS_SELECTOR, selector)
                            if field.is_displayed():
                                field.clear()
                                # Human-like typing
                                for char in str(person_data[field_name]):
                                    field.send_keys(char)
                                    time.sleep(random.uniform(0.05, 0.1))
                                logger.info(f"✅ Sekme {tab_number} - {field_name} dolduruldu")
                                break
                        except:
                            continue
            
            # Checkbox'lar
            try:
                checkboxes = self.browser.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
                for checkbox in checkboxes:
                    if not checkbox.is_selected():
                        checkbox.click()
                        time.sleep(0.5)
            except:
                pass
            
            logger.info(f"✅ Sekme {tab_number} - Form doldurma tamamlandı")
            
        except Exception as e:
            logger.error(f"❌ Sekme {tab_number} form doldurma hatası: {e}")
    
    async def report_final_results(self, chat_id=None):
        """Final sonuçları raporla"""
        try:
            logger.info("📊 Final sonuçlar rapor ediliyor...")
            
            successful_bookings = 0
            failed_bookings = 0
            
            report = "📊 **VFS 3 Sekme Sonuç Raporu**\n\n"
            
            for tab_index, result in self.results.items():
                tab_num = tab_index + 1
                person = result['person']
                success = result['success']
                
                if success:
                    successful_bookings += 1
                    slot = result.get('slot', {})
                    report += f"✅ **Sekme {tab_num} - {person}**: BAŞARILI!\n"
                    report += f"   📅 Tarih: {slot.get('date', 'Bilinmiyor')}\n"
                    report += f"   ⏰ Saat: {slot.get('time', 'Bilinmiyor')}\n\n"
                else:
                    failed_bookings += 1
                    message = result.get('message', 'Bilinmeyen hata')
                    report += f"❌ **Sekme {tab_num} - {person}**: BAŞARISIZ\n"
                    report += f"   📝 Sebep: {message}\n\n"
            
            report += f"📈 **Özet:**\n"
            report += f"✅ Başarılı: {successful_bookings}/3\n"
            report += f"❌ Başarısız: {failed_bookings}/3\n"
            report += f"📱 SMS Yöntemi: {self.sms_handler.method if self.sms_handler else 'Manuel'}\n"
            report += f"⏰ Tamamlanma: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            logger.info(f"📊 Final rapor: {successful_bookings}/3 başarılı")
            
            if chat_id:
                await self.send_telegram_message(chat_id, report)
            
        except Exception as e:
            logger.error(f"❌ Rapor hatası: {e}")
    
    async def send_telegram_message(self, chat_id, message):
        """Telegram mesaj gönder"""
        try:
            if self.telegram_bot:
                await self.telegram_bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='Markdown'
                )
        except Exception as e:
            logger.error(f"Telegram mesaj hatası: {e}")
    
    def update_credentials(self, email, password, phone):
        """VFS kimlik bilgilerini güncelle"""
        self.vfs_credentials['email'] = email
        self.vfs_credentials['password'] = password
        self.vfs_credentials['phone'] = phone
        logger.info("✅ VFS kimlik bilgileri güncellendi")
    
    def update_persons_data(self, persons_list):
        """Kişi bilgilerini güncelle"""
        if len(persons_list) >= 3:
            self.persons_data = persons_list[:3]
            logger.info("✅ 3 kişi bilgisi güncellendi")
    
    def cleanup(self):
        """Temizlik işlemleri"""
        try:
            if self.browser:
                self.browser.quit()
                logger.info("🔄 Edge tarayıcı kapatıldı")
        except:
            pass
    
    async def run_full_automation(self, chat_id=None):
        """Tam otomasyonu çalıştır"""
        success = False
        
        try:
            logger.info("🚀 VFS Edge 3 Sekme Otomasyonu başlatılıyor...")
            
            if chat_id:
                await self.send_telegram_message(
                    chat_id,
                    "🚀 **VFS 3 Gizli Edge Sekme Otomasyonu**\n\n"
                    f"👥 3 kişi: {', '.join([p['first_name'] for p in self.persons_data])}\n"
                    f"📧 VFS Hesap: {self.vfs_credentials['email']}\n"
                    f"📱 SMS: {self.vfs_credentials['phone']}\n"
                    f"⏰ Sekme gecikmesi: {self.tab_delay}s\n\n"
                    "Başlatılıyor..."
                )
            
            # 1. Edge browser setup
            if not self.setup_edge_browser():
                raise Exception("Edge browser kurulumu başarısız")
            
            # 2. 3 gizli sekme oluştur
            if not self.create_three_tabs():
                raise Exception("3 sekme oluşturma başarısız")
            
            # 3. Tüm sekmeleri işle
            await self.process_all_tabs(chat_id)
            
            # 4. Sonuçları değerlendir
            successful_count = sum(1 for result in self.results.values() if result['success'])
            
            if successful_count > 0:
                success = True
                logger.info(f"🎉 Otomasyon tamamlandı! {successful_count}/3 başarılı")
            else:
                logger.info("❌ Hiçbir sekme için randevu alınamadı")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Tam otomasyon hatası: {e}")
            if chat_id:
                await self.send_telegram_message(chat_id, f"❌ Otomasyon hatası: {str(e)}")
            return False
        finally:
            # Temizlik
            time.sleep(5)  # Son durumu gör
            self.cleanup()

# Telegram Bot entegrasyonu için wrapper
class VFSEdgeTelegramIntegration:
    """Telegram bot ile Edge multi-tab entegrasyonu"""
    
    def __init__(self, telegram_bot, config):
        self.telegram_bot = telegram_bot
        self.config = config
        self.edge_bot = VFSEdgeMultiTabBot(telegram_bot)
        
    async def setup_and_run(self, chat_id):
        """Kurulum ve çalıştırma"""
        try:
            # VFS kimlik bilgilerini al
            vfs_email = self.config.get('user_credentials', {}).get('email', '')
            vfs_password = self.config.get('user_credentials', {}).get('password', '')
            sms_phone = self.config.get('sms_config', {}).get('phone_number', '')
            
            if not all([vfs_email, vfs_password, sms_phone]):
                await self.telegram_bot.send_message(
                    chat_id,
                    "❌ **Eksik Bilgiler!**\n\n"
                    "Lütfen önce şunları ayarlayın:\n"
                    "• VFS email/şifre (/config)\n"
                    "• SMS telefon numarası (/sms)\n"
                    "• 3 kişi bilgileri"
                )
                return False
            
            # Edge bot'u yapılandır
            self.edge_bot.update_credentials(vfs_email, vfs_password, sms_phone)
            
            # SMS handler kurulum
            sms_config = self.config.get('sms_config', {})
            if not self.edge_bot.setup_sms_handler(sms_config):
                await self.telegram_bot.send_message(
                    chat_id,
                    "⚠️ SMS handler kurulamadı, manuel giriş kullanılacak"
                )
            
            # 3 kişi bilgilerini kontrol et
            persons_data = self.config.get('persons_data', [])
            if len(persons_data) < 3:
                # Varsayılan 3 kişi kullan
                await self.telegram_bot.send_message(
                    chat_id,
                    "ℹ️ Varsayılan 3 kişi bilgisi kullanılıyor\n"
                    "(Mehmet, Fatma, Ali)"
                )
            else:
                self.edge_bot.update_persons_data(persons_data)
            
            # Otomasyonu çalıştır
            success = await self.edge_bot.run_full_automation(chat_id)
            
            return success
            
        except Exception as e:
            await self.telegram_bot.send_message(
                chat_id,
                f"❌ Edge otomasyon hatası: {str(e)}"
            )
            return False

# Test fonksiyonu
def test_edge_automation():
    """Edge otomasyonu test"""
    import asyncio
    
    async def test_run():
        # Test konfigürasyonu
        edge_bot = VFSEdgeMultiTabBot()
        
        # Test kimlik bilgileri
        edge_bot.update_credentials(
            email="test@example.com",
            password="test-password",
            phone="+90555XXXXXXX"
        )
        
        # SMS handler (manuel test için)
        sms_config = {
            "sms_method": "manual",
            "phone_number": "+90555XXXXXXX"
        }
        edge_bot.setup_sms_handler(sms_config)
        
        # Test çalıştır
        success = await edge_bot.run_full_automation()
        
        if success:
            print("🎉 Edge 3 sekme test başarılı!")
        else:
            print("❌ Edge 3 sekme test başarısız!")
    
    # Test çalıştır
    asyncio.run(test_run())

if __name__ == "__main__":
    print("🌐 VFS Edge 3 Gizli Sekme Bot Test")
    print("=" * 50)
    print("⚠️ Bu bir test scriptidir!")
    print("🔧 Gerçek kullanım için Telegram bot ile entegre edin")
    print("")
    
    # Kullanıcı onayı
    confirm = input("Edge 3 sekme testini çalıştırmak istiyor musunuz? (y/N): ")
    
    if confirm.lower() == 'y':
        try:
            test_edge_automation()
        except KeyboardInterrupt:
            print("\n🛑 Test kullanıcı tarafından durduruldu")
        except Exception as e:
            print(f"\n❌ Test hatası: {e}")
    else:
        print("Test iptal edildi.")

"""
🌐 VFS EDGE 3 GİZLİ SEKME BOT - ÖZELLİKLER

✅ **ANA ÖZELLİKLER:**
• 3 gizli Edge sekmesi (InPrivate mode)
• Aynı VFS hesabı (email/şifre/telefon)
• 3 farklı kişi bilgisi
• Sekmeler arası 20 saniye delay
• SMS karışmasını önler
• Otomatik SMS kod alma
• Human-like davranış simülasyonu

✅ **GÜVENLİK:**
• Gizli mod (InPrivate browsing)
• Anti-detection teknikleri
• WebDriver maskeleme
• Human typing simulation
• Random delays

✅ **SÜREÇ:**
1. 3 gizli Edge sekmesi aç
2. Sekme 1: Mehmet için login + SMS + randevu
3. 20 saniye bekle (SMS karışmasın)
4. Sekme 2: Fatma için login + SMS + randevu  
5. 20 saniye bekle
6. Sekme 3: Ali için login + SMS + randevu
7. Sonuçları raporla

✅ **TELEGRAM ENTEGRASYONU:**
• Real-time progress updates
• SMS durum bildirimleri
• Başarı/başarısızlık raporları
• Error handling
• Final özet raporu

✅ **KULLANIM:**
python vfs_telegram_bot.py
/start → /config → /sms → /search_multi

✅ **AVANTAJLAR:**
• 3 kat daha fazla şans
• SMS karışması yok
• Gizli mod güvenlik
• Paralel işlem avantajı
• Otomatik SMS handling

⚠️ **DİKKAT:**
• Aynı VFS hesabı kullanır
• SMS telefon numarası aynı
• Edge browser gerekli
• 20 saniye delay zorunlu
• Eğitim amaçlıdır
"""