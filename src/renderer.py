"""
3D Mesh Renderer Module for NeuroMesh
Generates 2D image snapshots of 3D meshes using PyRender (offscreen)
"""

import trimesh
import pyrender
import numpy as np
from pathlib import Path
from PIL import Image
import os


def render_mesh(mesh_path: str, output_path: str, resolution: tuple = (224, 224)) -> str:
    """
    Render a 3D mesh to a 2D image using offscreen rendering.
    
    Args:
        mesh_path: Path to the mesh file (.off, .obj, .stl, etc.)
        output_path: Path to save the rendered PNG image
        resolution: Output image resolution (width, height)
    
    Returns:
        Path to the saved image file
    """
    try:
        # Load the mesh
        mesh = trimesh.load(mesh_path)
        
        # Convert to pyrender mesh
        mesh_pr = pyrender.Mesh.from_trimesh(mesh)
        
        # Create scene
        scene = pyrender.Scene(ambient_light=[0.3, 0.3, 0.3])
        scene.add(mesh_pr)
        
        # Calculate camera position based on mesh bounds
        bounds = mesh.bounds
        center = mesh.centroid
        extents = bounds[1] - bounds[0]
        scale = np.linalg.norm(extents)
        
        # Adaptive camera positioning based on object dimensions
        width = extents[0]
        height = extents[2]  # Z is typically height
        depth = extents[1]
        
        # Determine optimal camera angle based on object shape
        aspect_ratio = height / max(width, depth) if max(width, depth) > 0 else 1.0
        
        if aspect_ratio > 1.8:  # Tall object (lamp, person, bottle)
            elevation = np.pi / 6  # 30 degrees - lower angle to see full height
            camera_distance = scale * 2.8
        elif aspect_ratio < 0.5:  # Flat object (table, desk, plate)
            elevation = np.pi / 3  # 60 degrees - higher angle to see flat surface
            camera_distance = scale * 2.3
        else:  # Regular object (chair, car, etc.)
            elevation = np.pi / 4  # 45 degrees - balanced view
            camera_distance = scale * 2.5
        
        # Azimuth angle for good 3/4 perspective
        azimuth = np.pi / 4  # 45 degrees
        
        camera_x = center[0] + camera_distance * np.cos(elevation) * np.cos(azimuth)
        camera_y = center[1] + camera_distance * np.cos(elevation) * np.sin(azimuth)
        camera_z = center[2] + camera_distance * np.sin(elevation)
        
        # Create look-at matrix to point camera at mesh center
        camera_pos = np.array([camera_x, camera_y, camera_z])
        forward = center - camera_pos
        forward = forward / np.linalg.norm(forward)
        
        # Calculate right and up vectors
        world_up = np.array([0.0, 0.0, 1.0])
        right = np.cross(forward, world_up)
        right = right / np.linalg.norm(right)
        up = np.cross(right, forward)
        
        # Create camera pose matrix
        camera_pose = np.eye(4)
        camera_pose[:3, 0] = right
        camera_pose[:3, 1] = up
        camera_pose[:3, 2] = -forward  # OpenGL uses -Z as forward
        camera_pose[:3, 3] = camera_pos
        
        # Add camera
        camera = pyrender.PerspectiveCamera(yfov=np.pi / 3.0)
        scene.add(camera, pose=camera_pose)
        
        # Add directional light for better depth perception
        light = pyrender.DirectionalLight(color=[1.0, 1.0, 1.0], intensity=3.0)
        light_pose = np.array([
            [1.0, 0.0, 0.0, center[0] + scale],
            [0.0, 1.0, 0.0, center[1] + scale],
            [0.0, 0.0, 1.0, center[2] + scale],
            [0.0, 0.0, 0.0, 1.0]
        ])
        scene.add(light, pose=light_pose)
        
        # Render using offscreen renderer
        renderer = pyrender.OffscreenRenderer(resolution[0], resolution[1])
        color, depth = renderer.render(scene)
        renderer.delete()
        
        # Save image
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        img = Image.fromarray(color)
        img.save(output_path)
        
        return str(output_path)
        
    except Exception as e:
        raise RuntimeError(f"Failed to render mesh {mesh_path}: {str(e)}")


def render_multiple_views(mesh_path: str, output_dir: str, num_views: int = 3) -> list:
    """
    Render a mesh from multiple camera angles.
    
    Args:
        mesh_path: Path to the mesh file
        output_dir: Directory to save rendered images
        num_views: Number of different views to render
    
    Returns:
        List of paths to rendered images
    """
    try:
        # Load the mesh
        mesh = trimesh.load(mesh_path)
        mesh_pr = pyrender.Mesh.from_trimesh(mesh)
        
        # Create scene
        scene = pyrender.Scene(ambient_light=[0.3, 0.3, 0.3])
        scene.add(mesh_pr)
        
        # Calculate mesh properties
        bounds = mesh.bounds
        center = mesh.centroid
        scale = np.linalg.norm(bounds[1] - bounds[0])
        camera_distance = scale * 2.0
        
        # Add light
        light = pyrender.DirectionalLight(color=[1.0, 1.0, 1.0], intensity=3.0)
        light_pose = np.array([
            [1.0, 0.0, 0.0, center[0] + scale],
            [0.0, 1.0, 0.0, center[1] + scale],
            [0.0, 0.0, 1.0, center[2] + scale],
            [0.0, 0.0, 0.0, 1.0]
        ])
        scene.add(light, pose=light_pose)
        
        # Adaptive elevation based on object dimensions
        extents = bounds[1] - bounds[0]
        height = extents[2]
        width_depth = max(extents[0], extents[1])
        aspect_ratio = height / width_depth if width_depth > 0 else 1.0
        
        # Adjust base elevation for object type
        if aspect_ratio > 1.8:
            base_elevation = np.pi / 6  # Tall objects
        elif aspect_ratio < 0.5:
            base_elevation = np.pi / 3  # Flat objects
        else:
            base_elevation = np.pi / 4  # Regular objects
        
        # Define 6 camera angles for comprehensive coverage
        angles = [
            (base_elevation, 0),                    # Front
            (base_elevation, np.pi/2),              # Right side
            (base_elevation, np.pi),                # Back
            (base_elevation, 3*np.pi/2),            # Left side
            (base_elevation + np.pi/12, np.pi/4),   # Front-right elevated
            (base_elevation + np.pi/12, 5*np.pi/4), # Back-left elevated
        ][:num_views]
        
        output_paths = []
        renderer = pyrender.OffscreenRenderer(224, 224)
        
        for i, (elevation, azimuth) in enumerate(angles):
            # Calculate camera position using spherical coordinates
            camera_x = center[0] + camera_distance * np.cos(elevation) * np.cos(azimuth)
            camera_y = center[1] + camera_distance * np.cos(elevation) * np.sin(azimuth)
            camera_z = center[2] + camera_distance * np.sin(elevation)
            
            # Create look-at matrix to point camera at mesh center
            camera_pos = np.array([camera_x, camera_y, camera_z])
            forward = center - camera_pos
            forward = forward / np.linalg.norm(forward)
            
            # Calculate right and up vectors for proper camera orientation
            world_up = np.array([0.0, 0.0, 1.0])
            right = np.cross(forward, world_up)
            if np.linalg.norm(right) > 0:
                right = right / np.linalg.norm(right)
            else:
                # If looking straight up/down, use a different reference
                right = np.array([1.0, 0.0, 0.0])
            up = np.cross(right, forward)
            
            # Create camera pose matrix with proper orientation
            camera_pose = np.eye(4)
            camera_pose[:3, 0] = right
            camera_pose[:3, 1] = up
            camera_pose[:3, 2] = -forward  # OpenGL uses -Z as forward
            camera_pose[:3, 3] = camera_pos
            
            # Add camera
            camera = pyrender.PerspectiveCamera(yfov=np.pi / 3.0)
            camera_node = scene.add(camera, pose=camera_pose)
            
            # Render
            color, depth = renderer.render(scene)
            
            # Save image
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            mesh_name = Path(mesh_path).stem
            output_path = output_dir / f"{mesh_name}_view{i}.png"
            
            img = Image.fromarray(color)
            img.save(output_path)
            output_paths.append(str(output_path))
            
            # Remove camera for next iteration
            scene.remove_node(camera_node)
        
        renderer.delete()
        return output_paths
        
    except Exception as e:
        raise RuntimeError(f"Failed to render multiple views of {mesh_path}: {str(e)}")


if __name__ == "__main__":
    # Test the renderer
    import sys
    
    if len(sys.argv) > 1:
        # Render a specific mesh
        mesh_path = sys.argv[1]
        output_path = sys.argv[2] if len(sys.argv) > 2 else "test_render.png"
        
        print(f"Rendering: {mesh_path}")
        result = render_mesh(mesh_path, output_path)
        print(f"Saved to: {result}")
    else:
        # Test with processed meshes
        processed_dir = Path("data/processed")
        renders_dir = Path("data/renders")
        renders_dir.mkdir(exist_ok=True)
        
        mesh_files = list(processed_dir.rglob("*.off"))
        if mesh_files:
            print(f"Testing renderer with {len(mesh_files)} meshes...")
            for mesh_file in mesh_files[:3]:  # Test first 3
                output_path = renders_dir / f"{mesh_file.stem}.png"
                print(f"\nRendering {mesh_file.name}...")
                render_mesh(str(mesh_file), str(output_path))
                print(f"  ✓ Saved to {output_path}")
        else:
            print("No processed meshes found. Run Phase 1 first.")
