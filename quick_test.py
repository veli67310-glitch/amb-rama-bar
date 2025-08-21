#!/usr/bin/env python3
"""
VFS Bot Hızlı Test - Windows Uyumlu
Unicode karakterler olmadan sadece temel fonksiyon testleri
"""

import sys
import os

def test_imports():
    """Temel import testleri"""
    print("[TEST] Import testleri baslatiliyor...")
    
    test_modules = [
        'json', 'logging', 'time', 'datetime', 'subprocess',
        'selenium', 'requests', 'asyncio'
    ]
    
    failed = []
    
    for module in test_modules:
        try:
            __import__(module)
            print(f"[OK] {module}")
        except ImportError as e:
            print(f"[HATA] {module}: {e}")
            failed.append(module)
    
    if not failed:
        print("[BASARILI] Tum temel moduller yuklendi!")
        return True
    else:
        print(f"[HATA] Eksik moduller: {failed}")
        return False

def test_config():
    """Konfigürasyon dosyası testi"""
    print("\n[TEST] Konfigürasyon testi...")
    
    config_file = "vfs_telegram_config.json"
    
    if os.path.exists(config_file):
        try:
            import json
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print("[OK] Konfigürasyon dosyası geçerli")
            
            # Temel alanları kontrol et
            required_fields = ['telegram', 'user_credentials', 'sms_config']
            missing = []
            
            for field in required_fields:
                if field not in config:
                    missing.append(field)
            
            if missing:
                print(f"[UYARI] Eksik alanlar: {missing}")
            else:
                print("[OK] Tum temel alanlar mevcut")
            
            return True
        except Exception as e:
            print(f"[HATA] Konfigürasyon hatasi: {e}")
            return False
    else:
        print("[HATA] Konfigürasyon dosyası bulunamadi")
        return False

def test_files():
    """Dosya varlık testi"""
    print("\n[TEST] Dosya testi...")
    
    required_files = [
        'vfs_telegram_bot.py',
        'vfsedge.py', 
        'sms_auto_handler.py',
        'vfs_sms_integration.py',
        'requirements.txt'
    ]
    
    missing = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"[OK] {file}")
        else:
            print(f"[HATA] {file} bulunamadi")
            missing.append(file)
    
    if not missing:
        print("[BASARILI] Tum dosyalar mevcut!")
        return True
    else:
        print(f"[HATA] Eksik dosyalar: {missing}")
        return False

def main():
    """Ana test fonksiyonu"""
    print("=" * 50)
    print("VFS BOT HIZLI TEST")
    print("=" * 50)
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {sys.platform}")
    print("=" * 50)
    
    # Testleri çalıştır
    import_ok = test_imports()
    config_ok = test_config()
    files_ok = test_files()
    
    print("\n" + "=" * 50)
    print("TEST SONUCLARI")
    print("=" * 50)
    print(f"Import Testleri: {'BASARILI' if import_ok else 'BASARISIZ'}")
    print(f"Konfigürasyon: {'BASARILI' if config_ok else 'BASARISIZ'}")  
    print(f"Dosya Kontrolu: {'BASARILI' if files_ok else 'BASARISIZ'}")
    
    overall_success = import_ok and config_ok and files_ok
    print(f"GENEL DURUM: {'HAZIR' if overall_success else 'SORUNLAR VAR'}")
    
    if overall_success:
        print("\n[BILGI] Sistem hazir! Botlari calistirabilirsiniz.")
        print("[BILGI] Kullanim: python vfs_telegram_bot.py")
    else:
        print("\n[UYARI] Sorunlari cozun ve tekrar test edin.")
        print("[BILGI] Eksik paketler icin: pip install -r requirements.txt")
    
    print("=" * 50)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[HATA] Test hatasi: {e}")
    
    try:
        input("\nEnter tusuna basin...")
    except EOFError:
        pass