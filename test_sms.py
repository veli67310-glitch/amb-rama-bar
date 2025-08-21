#!/usr/bin/env python3
"""
SMS Test Scripti
SMS alma yöntemlerini test eder
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sms_auto_handler import SMSCodeHandler
import json

def load_config():
    """Config dosyasını yükle"""
    try:
        with open('vfs_telegram_config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Config dosyası bulunamadı!")
        return None

def test_sms_handler():
    """SMS handler'ı test et"""
    config = load_config()
    if not config:
        return False
    
    sms_config = config.get('sms_config', {})
    
    print("🧪 SMS Handler Test Başlatılıyor...")
    print(f"📱 Yöntem: {sms_config.get('sms_method', 'manual')}")
    print(f"📞 Telefon: {sms_config.get('phone_number', 'Belirtilmemiş')}")
    print("=" * 50)
    
    # SMS handler oluştur
    handler = SMSCodeHandler(sms_config)
    
    # Test kodu al
    print("📱 SMS doğrulama kodu test ediliyor...")
    print("💡 Test SMS'i gönderebilir veya manuel kod girebilirsiniz")
    
    code = handler.get_verification_code(timeout=60)
    
    if code:
        print(f"✅ Test başarılı! Alınan kod: {code}")
        return True
    else:
        print("❌ Test başarısız - kod alınamadı")
        return False

if __name__ == "__main__":
    success = test_sms_handler()
    if success:
        print("\n🎉 SMS sistemi çalışıyor!")
    else:
        print("\n🔧 SMS sistemi yapılandırması gerekli")