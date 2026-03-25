#!/usr/bin/env python3
"""
Setup & Installation Helper Script
Checks environment and installs dependencies
"""

import subprocess
import sys
import os

def check_python_version():
    """Verify Python 3.8+"""
    print("Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        print(f"   Current: {sys.version_info.major}.{sys.version_info.minor}")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}")

def install_dependencies():
    """Install required packages"""
    print("\nInstalling dependencies...")
    
    requirements = [
        'numpy>=1.21.0',
        'pandas>=1.3.0',
        'matplotlib>=3.4.0',
        'scikit-learn>=0.24.0',
        'xgboost>=1.5.0',
        'rasterio>=1.2.0',
        'scipy>=1.7.0',
        'shapely>=1.7.0',
        'geopandas>=0.9.0'
    ]
    
    for req in requirements:
        print(f"  Installing {req}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', req])
    
    print("✓ Dependencies installed")

def setup_gee():
    """Setup Google Earth Engine"""
    print("\nSetting up Google Earth Engine...")
    
    try:
        import ee
        print("✓ earthengine-api found")
    except ImportError:
        print("  Installing earthengine-api...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'earthengine-api'])
    
    print("\n❗ Manual step required:")
    print("  Run: python -m earthengine authenticate")
    print("  Complete OAuth flow in browser")

def create_directories():
    """Create project structure"""
    print("\nCreating project structure...")
    
    dirs = [
        'data',
        'outputs/maps',
        'outputs/results',
        'notebooks'
    ]
    
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"  ✓ {d}/")

def check_imports():
    """Verify all imports work"""
    print("\nVerifying imports...")
    
    modules = ['numpy', 'pandas', 'matplotlib', 'sklearn', 'xgboost', 'rasterio']
    
    for mod in modules:
        try:
            __import__(mod)
            print(f"  ✓ {mod}")
        except ImportError:
            print(f"  ❌ {mod} - not installed")

def main():
    print("\n" + "="*50)
    print("GROUNDWATER DETECTION - SETUP WIZARD")
    print("="*50 + "\n")
    
    check_python_version()
    
    if input("\nInstall Python dependencies? (y/n): ").lower() == 'y':
        install_dependencies()
    
    if input("\nSetup Google Earth Engine? (y/n): ").lower() == 'y':
        setup_gee()
    
    create_directories()
    check_imports()
    
    print("\n" + "="*50)
    print("✓ SETUP COMPLETE")
    print("="*50)
    print("\nNext steps:")
    print("1. Run Python pipeline:  cd python && python main.py")
    print("2. Or open Jupyter:      jupyter notebook notebooks/analysis.ipynb")
    print("3. Or use GEE:           https://code.earthengine.google.com/")
    print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()
