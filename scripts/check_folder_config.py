#!/usr/bin/env python3
"""
Complete Folder Configuration Check
Verifies all folders have proper __init__.py and config files
"""

from pathlib import Path


def check_folder_config():
    print("\n" + "="*70)
    print("📁 COMPREHENSIVE FOLDER CONFIGURATION CHECK")
    print("="*70)

    checks = {
        'Core Folders': {
            'config/': 'Configuration package',
            'src/': 'Source code',
            'alpaca_bot_squad/': 'Bot squad',
            'data/': 'Data storage',
            'logs/': 'Log files',
            'scripts/': 'Utility scripts',
            'docs/': 'Documentation'
        },
        'Python Packages (need __init__.py)': {
            'config/__init__.py': '✅ Configured',
            'src/__init__.py': '✅ Configured',
            'src/agent/__init__.py': '✅ Configured',
            'src/data/__init__.py': '✅ Configured',
            'src/trading/__init__.py': '✅ Configured',
            'src/models/__init__.py': '✅ Configured',
            'src/analysis/__init__.py': '✅ Configured',
            'src/database/__init__.py': '✅ Configured',
            'src/utils/__init__.py': '✅ Configured',
            'alpaca_bot_squad/__init__.py': '✅ Configured',
        },
        'Configuration Files': {
            'config/settings.py': '✅ API keys, trading params',
            'config/logging_config.py': '✅ Logging setup',
            'config/bot_configs.py': '✅ Bot templates',
            'config/api_keys.py': '✅ API key templates',
            'alpaca_bot_squad/bot_config.py': '✅ Bot squad settings',
            '.env': '🔑 Environment variables (API keys)'
        },
        'Data Folders': {
            'data/cache/': 'Market data cache',
            'data/processed/': 'Processed datasets',
            'data/raw/': 'Raw data',
            'logs/': 'Application logs'
        }
    }

    all_ok = True

    for category, items in checks.items():
        print(f"\n{'='*70}")
        print(f"📂 {category}")
        print(f"{'='*70}")

        for path, description in items.items():
            full_path = Path(path)
            exists = full_path.exists()

            if exists:
                if full_path.is_file():
                    size = full_path.stat().st_size
                    status = "✅ OK" if size > 0 else "⚠️  Empty"
                else:
                    status = "✅ OK"
                print(f"{status:8} {path:40} {description}")
            else:
                print(f"❌ MISSING {path:40} {description}")
                all_ok = False

    # Check for critical empty files
    print(f"\n{'='*70}")
    print("🔍 CRITICAL FILES CHECK")
    print(f"{'='*70}")

    critical_files = [
        'config/__init__.py',
        'alpaca_bot_squad/__init__.py',
        'alpaca_bot_squad/bot_config.py',
        '.env'
    ]

    for file_path in critical_files:
        path = Path(file_path)
        if path.exists():
            size = path.stat().st_size
            if size == 0 and file_path != '.env':  # .env might be minimal
                print(f"⚠️  {file_path:40} Empty (should have content)")
            else:
                print(f"✅ {file_path:40} {size:,} bytes")
        else:
            print(f"❌ {file_path:40} Missing")
            all_ok = False

    print("\n" + "="*70)
    if all_ok:
        print("✅ ALL FOLDERS PROPERLY CONFIGURED")
    else:
        print("⚠️  SOME CONFIGURATIONS MISSING - SEE ABOVE")
    print("="*70 + "\n")

    return all_ok

if __name__ == "__main__":
    check_folder_config()
