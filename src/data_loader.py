"""
Data Loader Module for NeuroMesh
Handles downloading ModelNet10 dataset and generating test data
"""

import os
import zipfile
import requests
from pathlib import Path
import trimesh
import numpy as np


def download_data(data_dir: str = "data/raw") -> None:
    """
    Generate sample 3D mesh data for testing.
    Note: The original ModelNet10 dataset URLs are no longer available.
    This function creates sample valid meshes to demonstrate the pipeline.
    
    For production use, download ModelNet10 from Kaggle:
    https://www.kaggle.com/datasets/balraj98/modelnet10-princeton-3d-object-dataset
    
    Args:
        data_dir: Directory to save the sample data
    """
    data_path = Path(data_dir)
    sample_dir = data_path / "ModelNet10" / "sample" / "train"
    sample_dir.mkdir(parents=True, exist_ok=True)
    
    # Check if already generated
    existing_files = list(sample_dir.glob("*.off"))
    if len(existing_files) >= 5:
        print(f"✓ Sample data already exists at {sample_dir}")
        print(f"✓ Found {len(existing_files)} sample mesh files")
        return
    
    print(f"Generating sample 3D meshes for testing...")
    print(f"(Note: For production, download ModelNet10 from Kaggle)")
    
    # Generate 5 different valid meshes
    meshes = [
        ("cube_001.off", trimesh.creation.box(extents=[1, 1, 1])),
        ("sphere_001.off", trimesh.creation.icosphere(subdivisions=2)),
        ("cylinder_001.off", trimesh.creation.cylinder(radius=0.5, height=2)),
        ("cone_001.off", trimesh.creation.cone(radius=0.5, height=1.5)),
        ("capsule_001.off", trimesh.creation.capsule(radius=0.3, height=1.0)),
    ]
    
    for filename, mesh in meshes:
        file_path = sample_dir / filename
        mesh.export(file_path)
        print(f"  ✓ Created {filename} ({len(mesh.vertices)} vertices)")
    
    print(f"\n✓ Generated {len(meshes)} sample .off mesh files in {sample_dir}")
    print(f"✓ All meshes are valid and watertight for testing the pipeline")


def generate_broken_data(data_dir: str = "data/raw/broken") -> None:
    """
    Generate intentionally broken mesh files for testing validation logic.
    
    Args:
        data_dir: Directory to save broken mesh files
    """
    broken_path = Path(data_dir)
    broken_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Generating broken test meshes in {broken_path}...")
    
    # 1. Cube with missing face (non-watertight)
    print("Creating cube_missing_face.obj...")
    vertices = np.array([
        [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],  # Bottom face
        [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]   # Top face
    ])
    # Only 5 faces instead of 6 (missing one face)
    faces = np.array([
        [0, 1, 2], [0, 2, 3],  # Bottom
        [4, 5, 6], [4, 6, 7],  # Top
        [0, 1, 5], [0, 5, 4],  # Front
        [2, 3, 7], [2, 7, 6],  # Back
        [0, 3, 7], [0, 7, 4],  # Left
        # Missing right face intentionally
    ])
    mesh1 = trimesh.Trimesh(vertices=vertices, faces=faces)
    mesh1.export(broken_path / "cube_missing_face.obj")
    
    # 2. Degenerate triangles (zero area)
    print("Creating degenerate_triangles.obj...")
    vertices = np.array([
        [0, 0, 0], [1, 0, 0], [0.5, 0, 0],  # Collinear points
        [0, 1, 0], [1, 1, 0]
    ])
    faces = np.array([
        [0, 1, 2],  # Degenerate (collinear)
        [0, 3, 4],
        [1, 3, 4]
    ])
    mesh2 = trimesh.Trimesh(vertices=vertices, faces=faces)
    mesh2.export(broken_path / "degenerate_triangles.obj")
    
    # 3. Non-manifold mesh (edge shared by more than 2 faces)
    print("Creating non_manifold.obj...")
    vertices = np.array([
        [0, 0, 0], [1, 0, 0], [0.5, 1, 0],  # Triangle 1
        [0.5, -1, 0],  # Triangle 2 shares edge with Triangle 1
        [0.5, 0, 1]    # Triangle 3 also shares same edge (non-manifold)
    ])
    faces = np.array([
        [0, 1, 2],  # Top triangle
        [0, 1, 3],  # Bottom triangle
        [0, 1, 4],  # Third triangle sharing same edge (makes it non-manifold)
    ])
    mesh3 = trimesh.Trimesh(vertices=vertices, faces=faces)
    mesh3.export(broken_path / "non_manifold.obj")
    
    print(f"✓ Generated 3 broken test meshes:")
    print(f"  - cube_missing_face.obj (non-watertight)")
    print(f"  - degenerate_triangles.obj (zero-area faces)")
    print(f"  - non_manifold.obj (non-manifold edges)")


if __name__ == "__main__":
    # Test the functions
    print("=" * 60)
    print("NeuroMesh Data Loader")
    print("=" * 60)
    
    download_data()
    print()
    generate_broken_data()
    
    print("\n" + "=" * 60)
    print("Data loading complete!")
    print("=" * 60)
