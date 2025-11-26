"""
Process Large Dataset - Production Scale Pipeline
Handles thousands of 3D models with progress tracking and error handling
"""

import sys
from pathlib import Path
import time

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.renderer import render_mesh
from src.ai import load_clip_model, embed_image, get_collection, reset_collection
from src.geometry import validate

def process_large_dataset(max_per_category=50, skip_existing=True):
    """
    Process ModelNet40 dataset with production features
    
    Args:
        max_per_category: Limit models per category (None for all)
        skip_existing: Skip already processed models
    """
    print("=" * 70)
    print("PRODUCTION-SCALE PROCESSING PIPELINE")
    print("=" * 70)
    
    # Setup paths
    raw_dir = Path("data/raw/ModelNet40")
    processed_dir = Path("data/processed/ModelNet40")
    renders_dir = Path("data/renders_large")
    
    processed_dir.mkdir(parents=True, exist_ok=True)
    renders_dir.mkdir(parents=True, exist_ok=True)
    
    if not raw_dir.exists():
        print("\n❌ ModelNet40 not found!")
        print("Run: python3 download_modelnet.py first")
        return
    
    # Find all categories
    categories = sorted([d for d in raw_dir.glob("*") if d.is_dir()])
    
    print(f"\nFound {len(categories)} categories")
    print(f"Processing up to {max_per_category if max_per_category else 'ALL'} models per category")
    
    # Load CLIP model
    print("\n[STEP 1] Loading CLIP model...")
    model = load_clip_model()
    
    # Get or reset collection
    print("\n[STEP 2] Preparing database...")
    collection = get_collection()
    
    if collection.count() > 0 and not skip_existing:
        print("Resetting collection for fresh start...")
        reset_collection()
        collection = get_collection()
    
    # Process each category
    print(f"\n[STEP 3] Processing categories...")
    print("-" * 70)
    
    total_processed = 0
    total_errors = 0
    start_time = time.time()
    
    for cat_idx, category in enumerate(categories, 1):
        print(f"\n[{cat_idx}/{len(categories)}] Category: {category.name}")
        
        # Find all mesh files in category
        mesh_files = list(category.rglob("*.off"))
        
        if max_per_category:
            mesh_files = mesh_files[:max_per_category]
        
        print(f"  Found {len(mesh_files)} models")
        
        for mesh_idx, mesh_file in enumerate(mesh_files, 1):
            try:
                mesh_id = f"{category.name}_{mesh_file.stem}"
                
                # Skip if already processed
                if skip_existing:
                    try:
                        existing = collection.get(ids=[mesh_id])
                        if existing['ids']:
                            print(f"  [{mesh_idx}/{len(mesh_files)}] Skipping {mesh_file.name} (already processed)")
                            total_processed += 1
                            continue
                    except:
                        pass
                
                print(f"  [{mesh_idx}/{len(mesh_files)}] Processing {mesh_file.name}...", end=' ')
                
                # Validate
                is_valid, vertex_count, message = validate(str(mesh_file))
                
                # Render
                render_path = renders_dir / f"{mesh_id}.png"
                render_mesh(str(mesh_file), str(render_path))
                
                # Generate embedding
                embedding = embed_image(model, str(render_path))
                
                # Store in ChromaDB
                metadata = {
                    'mesh_path': str(mesh_file),
                    'image_path': str(render_path),
                    'mesh_name': mesh_file.name,
                    'vertices': vertex_count,
                    'category': category.name,
                    'file_size': mesh_file.stat().st_size,
                }
                
                collection.add(
                    embeddings=[embedding.tolist()],
                    documents=[mesh_file.name],
                    metadatas=[metadata],
                    ids=[mesh_id]
                )
                
                print(f"✓")
                total_processed += 1
                
                # Progress update every 10 models
                if total_processed % 10 == 0:
                    elapsed = time.time() - start_time
                    rate = total_processed / elapsed
                    print(f"\n  Progress: {total_processed} models, {rate:.1f} models/sec, {elapsed/60:.1f} min elapsed")
                
            except Exception as e:
                print(f"✗ Error: {str(e)}")
                total_errors += 1
                continue
    
    # Final summary
    elapsed = time.time() - start_time
    
    print("\n" + "=" * 70)
    print("PROCESSING COMPLETE")
    print("=" * 70)
    print(f"\n✓ Successfully processed: {total_processed} models")
    print(f"✗ Errors: {total_errors}")
    print(f"⏱  Total time: {elapsed/60:.1f} minutes")
    print(f"⚡ Average: {total_processed/elapsed:.1f} models/second")
    print(f"\n📊 Database Statistics:")
    print(f"  Total embeddings: {collection.count()}")
    print(f"  Categories: {len(categories)}")
    print(f"  Avg per category: {collection.count() / len(categories):.1f}")
    print("\n" + "=" * 70)
    print("🚀 YOUR SEARCH ENGINE IS NOW PRODUCTION-READY!")
    print("=" * 70)
    print(f"\nYou can now search across {collection.count()} 3D models!")
    print(f"Try searching for: airplane, chair, table, lamp, etc.")

if __name__ == "__main__":
    # Process 50 models per category (2000+ total)
    # Change to None to process ALL models (12,000+)
    process_large_dataset(max_per_category=50, skip_existing=True)

