"""
Download ModelNet40 dataset - 12,311 3D models across 40 categories
This will make the project production-ready with real-world scale
"""

import urllib.request
import zipfile
import os
from pathlib import Path
import shutil
import ssl

# Handle SSL certificate issues
ssl._create_default_https_context = ssl._create_unverified_context

def download_modelnet40():
    """Download and extract ModelNet40 dataset"""
    
    print("=" * 70)
    print("DOWNLOADING MODELNET40 DATASET")
    print("=" * 70)
    print("\nThis dataset contains:")
    print("  - 12,311 3D CAD models")
    print("  - 40 object categories")
    print("  - Real-world complexity")
    print("  - ~500MB download")
    print("\n" + "=" * 70)
    
    # URLs for ModelNet40
    url = "http://modelnet.cs.princeton.edu/ModelNet40.zip"
    
    raw_dir = Path("data/raw")
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    zip_path = raw_dir / "ModelNet40.zip"
    extract_path = raw_dir / "ModelNet40"
    
    # Download
    if not zip_path.exists():
        print(f"\n[1/3] Downloading ModelNet40 (~500MB)...")
        print(f"URL: {url}")
        
        def download_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = min(downloaded * 100.0 / total_size, 100)
            print(f"\rProgress: {percent:.1f}% ({downloaded / 1024 / 1024:.1f}MB / {total_size / 1024 / 1024:.1f}MB)", end='')
        
        urllib.request.urlretrieve(url, zip_path, download_progress)
        print("\n✓ Download complete!")
    else:
        print(f"\n[1/3] ModelNet40.zip already exists, skipping download")
    
    # Extract
    if not extract_path.exists():
        print(f"\n[2/3] Extracting dataset...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(raw_dir)
        print("✓ Extraction complete!")
    else:
        print(f"\n[2/3] ModelNet40 already extracted")
    
    # Count files
    print(f"\n[3/3] Analyzing dataset...")
    
    categories = list(extract_path.glob("*/"))
    total_models = 0
    
    print(f"\n✓ Found {len(categories)} categories:")
    for cat in sorted(categories)[:10]:  # Show first 10
        obj_files = list(cat.rglob("*.off"))
        total_models += len(obj_files)
        print(f"  - {cat.name}: {len(obj_files)} models")
    
    if len(categories) > 10:
        print(f"  ... and {len(categories) - 10} more categories")
    
    print(f"\n{'=' * 70}")
    print(f"DATASET READY!")
    print(f"{'=' * 70}")
    print(f"Total Models: {total_models}")
    print(f"Categories: {len(categories)}")
    print(f"Location: {extract_path}")
    print(f"\nNext Steps:")
    print(f"1. Run: python3 process_large_dataset.py")
    print(f"2. This will process all {total_models} models")
    print(f"3. Your search will work across 40+ categories!")
    print(f"{'=' * 70}")

if __name__ == "__main__":
    download_modelnet40()

