"""
Convert .OFF files to .OBJ for better web compatibility
OBJ files work better with Three.js OBJLoader
"""

import trimesh
from pathlib import Path

def convert_off_to_obj(off_path, obj_path):
    """Convert a single .OFF file to .OBJ format"""
    try:
        mesh = trimesh.load(off_path)
        mesh.export(obj_path)
        return True
    except Exception as e:
        print(f"Error converting {off_path}: {e}")
        return False

def batch_convert(input_dir, output_dir):
    """Convert all .OFF files in a directory to .OBJ"""
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    off_files = list(input_path.rglob("*.off"))
    print(f"Found {len(off_files)} .OFF files to convert")
    
    success = 0
    for off_file in off_files:
        # Preserve directory structure
        relative_path = off_file.relative_to(input_path)
        obj_file = output_path / relative_path.with_suffix('.obj')
        obj_file.parent.mkdir(parents=True, exist_ok=True)
        
        if convert_off_to_obj(str(off_file), str(obj_file)):
            success += 1
            if success % 10 == 0:
                print(f"Converted {success}/{len(off_files)}")
    
    print(f"✓ Successfully converted {success}/{len(off_files)} files")

if __name__ == "__main__":
    # Convert processed meshes
    batch_convert("data/processed", "data/processed_obj")

