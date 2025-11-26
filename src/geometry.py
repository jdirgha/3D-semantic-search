"""
Geometry Validation Module for NeuroMesh
Validates 3D mesh files using Trimesh
"""

import trimesh
from pathlib import Path
from typing import Tuple


def validate(file_path: str) -> Tuple[bool, int, str]:
    """
    Validate a 3D mesh file for geometric integrity.
    
    Args:
        file_path: Path to the mesh file (.off, .obj, .stl, etc.)
    
    Returns:
        Tuple of (is_valid, vertex_count, error_message)
        - is_valid: True if mesh is watertight and valid
        - vertex_count: Number of vertices in the mesh
        - error_message: Description of validation result or error
    """
    try:
        # Load the mesh
        mesh = trimesh.load(file_path, force='mesh')
        
        # Get basic stats
        vertex_count = len(mesh.vertices)
        face_count = len(mesh.faces)
        
        # Check if mesh is empty
        if vertex_count == 0 or face_count == 0:
            return False, vertex_count, "Empty mesh (no vertices or faces)"
        
        # Check for watertight (closed surface)
        is_watertight = mesh.is_watertight
        
        # Additional checks
        issues = []
        
        # Check for degenerate faces
        if hasattr(mesh, 'area_faces'):
            zero_area_faces = (mesh.area_faces < 1e-10).sum()
            if zero_area_faces > 0:
                issues.append(f"{zero_area_faces} degenerate faces")
        
        # Check for duplicate vertices
        if hasattr(mesh, 'merge_vertices'):
            original_verts = len(mesh.vertices)
            mesh_copy = mesh.copy()
            mesh_copy.merge_vertices()
            duplicate_verts = original_verts - len(mesh_copy.vertices)
            if duplicate_verts > 0:
                issues.append(f"{duplicate_verts} duplicate vertices")
        
        # Build result message
        if is_watertight and not issues:
            message = f"Valid watertight mesh: {vertex_count} vertices, {face_count} faces"
            return True, vertex_count, message
        elif is_watertight and issues:
            message = f"Watertight but has issues: {', '.join(issues)}"
            return True, vertex_count, message
        else:
            reason = "Not watertight"
            if issues:
                reason += f" and has issues: {', '.join(issues)}"
            message = f"{reason} ({vertex_count} vertices, {face_count} faces)"
            return False, vertex_count, message
            
    except Exception as e:
        # Handle loading errors
        error_msg = f"Failed to load mesh: {str(e)}"
        return False, 0, error_msg


def validate_batch(file_paths: list) -> dict:
    """
    Validate multiple mesh files and return summary statistics.
    
    Args:
        file_paths: List of paths to mesh files
    
    Returns:
        Dictionary with validation results and statistics
    """
    results = {
        'total': len(file_paths),
        'valid': 0,
        'invalid': 0,
        'errors': 0,
        'details': []
    }
    
    for file_path in file_paths:
        is_valid, vertex_count, message = validate(file_path)
        
        result_entry = {
            'file': str(file_path),
            'valid': is_valid,
            'vertices': vertex_count,
            'message': message
        }
        results['details'].append(result_entry)
        
        if vertex_count == 0 and not is_valid:
            results['errors'] += 1
        elif is_valid:
            results['valid'] += 1
        else:
            results['invalid'] += 1
    
    return results


if __name__ == "__main__":
    # Test the validation function
    import sys
    
    if len(sys.argv) > 1:
        # Validate a specific file
        file_path = sys.argv[1]
        print(f"Validating: {file_path}")
        is_valid, vertex_count, message = validate(file_path)
        print(f"Valid: {is_valid}")
        print(f"Vertices: {vertex_count}")
        print(f"Message: {message}")
    else:
        # Test with broken data if available
        broken_dir = Path("data/raw/broken")
        if broken_dir.exists():
            print("Testing validation on broken meshes:")
            print("=" * 60)
            for obj_file in broken_dir.glob("*.obj"):
                is_valid, vertex_count, message = validate(str(obj_file))
                print(f"\n{obj_file.name}:")
                print(f"  Valid: {is_valid}")
                print(f"  Vertices: {vertex_count}")
                print(f"  Message: {message}")
        else:
            print("No test data found. Run data_loader.py first.")
