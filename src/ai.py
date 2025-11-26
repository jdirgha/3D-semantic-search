"""
AI/ML Module for NeuroMesh
CLIP embeddings and ChromaDB vector store for semantic 3D search
"""

import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from PIL import Image
import json


# Global model instance (lazy loaded)
_clip_model = None
_chroma_client = None
_collection = None


def load_clip_model(model_name: str = "clip-ViT-B-32") -> SentenceTransformer:
    """
    Load the CLIP model for image and text embeddings.
    
    Args:
        model_name: Name of the CLIP model to load
    
    Returns:
        Loaded SentenceTransformer model
    """
    global _clip_model
    
    if _clip_model is None:
        print(f"Loading CLIP model: {model_name}...")
        _clip_model = SentenceTransformer(model_name)
        print(f"✓ Model loaded successfully")
    
    return _clip_model


def get_chroma_client():
    """Get or create ChromaDB client with persistent storage."""
    global _chroma_client
    
    if _chroma_client is None:
        # Use absolute path to ensure consistency across different working directories
        chroma_path = Path(__file__).parent.parent / "chroma_data"
        chroma_path.mkdir(exist_ok=True)
        
        print(f"ChromaDB path: {chroma_path}")
        
        _chroma_client = chromadb.PersistentClient(
            path=str(chroma_path),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
    
    return _chroma_client


def get_collection(collection_name: str = "mesh_embeddings"):
    """Get or create the mesh embeddings collection."""
    global _collection
    
    # Always get fresh collection reference to avoid stale UUID issues
    client = get_chroma_client()
    
    # Try to get existing collection, or create new one
    try:
        _collection = client.get_collection(name=collection_name)
        print(f"✓ Loaded existing collection: {collection_name}")
    except:
        _collection = client.create_collection(
            name=collection_name,
            metadata={"description": "3D mesh embeddings using CLIP"}
        )
        print(f"✓ Created new collection: {collection_name}")
    
    return _collection


def embed_image(model: SentenceTransformer, image_path: str) -> np.ndarray:
    """
    Generate CLIP embedding for an image.
    
    Args:
        model: Loaded CLIP model
        image_path: Path to the image file
    
    Returns:
        Embedding vector (512-dimensional)
    """
    try:
        img = Image.open(image_path)
        embedding = model.encode(img, convert_to_numpy=True)
        return embedding
    except Exception as e:
        raise RuntimeError(f"Failed to embed image {image_path}: {str(e)}")


def embed_text(model: SentenceTransformer, text: str) -> np.ndarray:
    """
    Generate CLIP embedding for text.
    
    Args:
        model: Loaded CLIP model
        text: Text query
    
    Returns:
        Embedding vector (512-dimensional)
    """
    try:
        embedding = model.encode(text, convert_to_numpy=True)
        return embedding
    except Exception as e:
        raise RuntimeError(f"Failed to embed text '{text}': {str(e)}")


def embed_multiview(model: SentenceTransformer, image_paths: list) -> np.ndarray:
    """
    Generate average CLIP embedding from multiple views of the same object.
    
    Args:
        model: Loaded CLIP model
        image_paths: List of paths to rendered views
    
    Returns:
        Averaged embedding vector (512-dimensional)
    """
    try:
        embeddings = []
        for img_path in image_paths:
            embedding = embed_image(model, img_path)
            embeddings.append(embedding)
        
        # Average all embeddings
        avg_embedding = np.mean(embeddings, axis=0)
        
        # Normalize to unit vector
        avg_embedding = avg_embedding / np.linalg.norm(avg_embedding)
        
        return avg_embedding
    except Exception as e:
        raise RuntimeError(f"Failed to create multi-view embedding: {str(e)}")


def embed_multiview_images(model: SentenceTransformer, image_paths: list) -> np.ndarray:
    """
    Generate averaged CLIP embedding from multiple views of the same object.
    
    Args:
        model: Loaded CLIP model
        image_paths: List of paths to rendered images (multiple views)
    
    Returns:
        Averaged embedding vector (512-dimensional)
    """
    try:
        embeddings = []
        for img_path in image_paths:
            embedding = embed_image(model, img_path)
            embeddings.append(embedding)
        
        # Average embeddings across all views
        avg_embedding = np.mean(embeddings, axis=0)
        
        # Normalize the averaged embedding
        avg_embedding = avg_embedding / np.linalg.norm(avg_embedding)
        
        return avg_embedding
    except Exception as e:
        raise RuntimeError(f"Failed to create multi-view embedding: {str(e)}")


def embed_and_store(mesh_path: str, image_path: str, metadata: dict = None) -> str:
    """
    Generate embedding for a mesh image and store in ChromaDB.
    
    Args:
        mesh_path: Path to the original mesh file
        image_path: Path to the rendered image
        metadata: Additional metadata (vertices, faces, etc.)
    
    Returns:
        Document ID in ChromaDB
    """
    try:
        # Load model and collection
        model = load_clip_model()
        collection = get_collection()
        
        # Generate embedding
        embedding = embed_image(model, image_path)
        
        # Prepare metadata
        if metadata is None:
            metadata = {}
        
        metadata.update({
            'mesh_path': str(mesh_path),
            'image_path': str(image_path),
            'mesh_name': Path(mesh_path).name
        })
        
        # Generate unique ID
        doc_id = Path(mesh_path).stem
        
        # Store in ChromaDB
        collection.add(
            embeddings=[embedding.tolist()],
            metadatas=[metadata],
            ids=[doc_id]
        )
        
        return doc_id
        
    except Exception as e:
        raise RuntimeError(f"Failed to store embedding for {mesh_path}: {str(e)}")


def preprocess_query(query: str) -> str:
    """
    Preprocess and enhance query for better search results.
    
    Args:
        query: Raw user query
    
    Returns:
        Enhanced query string
    """
    # Remove extra whitespace
    query = ' '.join(query.split())
    
    # Remove articles for consistency
    for article in ['a ', 'an ', 'the ']:
        if query.lower().startswith(article):
            query = query[len(article):]
    
    # Handle common synonyms (improve matching)
    synonyms = {
        'couch': 'sofa',
        'desk': 'table',
        'airplane': 'aircraft',
        'plane': 'aircraft',
        'tv': 'monitor',
        'television': 'monitor',
    }
    query_lower = query.lower()
    for old, new in synonyms.items():
        if old in query_lower:
            query = query.replace(old, new).replace(old.capitalize(), new.capitalize())
    
    # Add context for single-word queries to improve matching
    words = query.split()
    if len(words) == 1:
        query = f"a 3D model of a {query}"
    elif len(words) == 2 and words[0].lower() in ['modern', 'simple', 'complex', 'large', 'small', 'red', 'blue', 'wooden', 'metal']:
        # Adjective + noun: "modern chair" → "a modern 3D model of a chair"
        query = f"a {words[0]} 3D model of a {words[1]}"
    
    return query


def embed_and_store_multiview(mesh_path: str, image_paths: list, metadata: dict = None) -> str:
    """
    Generate multi-view embedding for a mesh and store in ChromaDB.
    
    Args:
        mesh_path: Path to the original mesh file
        image_paths: List of paths to rendered images from multiple views
        metadata: Additional metadata (vertices, faces, etc.)
    
    Returns:
        Document ID in ChromaDB
    """
    try:
        # Load model and collection
        model = load_clip_model()
        collection = get_collection()
        
        # Generate multi-view embedding
        embedding = embed_multiview_images(model, image_paths)
        
        # Prepare metadata
        if metadata is None:
            metadata = {}
        
        metadata.update({
            'mesh_path': str(mesh_path),
            'image_path': str(image_paths[0]),  # Store first view as primary
            'mesh_name': Path(mesh_path).name,
            'num_views': len(image_paths)
        })
        
        # Generate unique ID
        doc_id = Path(mesh_path).stem
        
        # Store in ChromaDB
        collection.add(
            embeddings=[embedding.tolist()],
            metadatas=[metadata],
            ids=[doc_id]
        )
        
        return doc_id
        
    except Exception as e:
        raise RuntimeError(f"Failed to store multi-view embedding for {mesh_path}: {str(e)}")


def search_meshes(query: str, top_k: int = 5) -> list:
    """
    Search for meshes using natural language query.
    
    Args:
        query: Text description of desired mesh (e.g., "a round table")
        top_k: Number of results to return
    
    Returns:
        List of dictionaries with mesh info and similarity scores
    """
    try:
        # Load model and collection
        model = load_clip_model()
        collection = get_collection()
        
        # Disable preprocessing - it was hurting accuracy
        # original_query = query
        # query = preprocess_query(query)
        # print(f"Query preprocessing: '{original_query}' → '{query}'")
        
        # Generate query embedding
        query_embedding = embed_text(model, query)
        
        # Search in ChromaDB
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                result = {
                    'id': results['ids'][0][i],
                    'mesh_path': results['metadatas'][0][i].get('mesh_path', ''),
                    'image_path': results['metadatas'][0][i].get('image_path', ''),
                    'mesh_name': results['metadatas'][0][i].get('mesh_name', ''),
                    'distance': results['distances'][0][i],
                    'metadata': results['metadatas'][0][i]
                }
                formatted_results.append(result)
        
        return formatted_results
        
    except Exception as e:
        raise RuntimeError(f"Failed to search for '{query}': {str(e)}")


def search_by_image(image_path: str, top_k: int = 5) -> list:
    """
    Search for similar meshes using an uploaded image.
    
    Args:
        image_path: Path to the query image
        top_k: Number of results to return
    
    Returns:
        List of dictionaries with mesh info and similarity scores
    """
    try:
        # Load model and collection
        model = load_clip_model()
        collection = get_collection()
        
        # Generate image embedding
        query_embedding = embed_image(model, image_path)
        
        # Search in ChromaDB
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                result = {
                    'id': results['ids'][0][i],
                    'mesh_path': results['metadatas'][0][i].get('mesh_path', ''),
                    'image_path': results['metadatas'][0][i].get('image_path', ''),
                    'mesh_name': results['metadatas'][0][i].get('mesh_name', ''),
                    'distance': results['distances'][0][i],
                    'metadata': results['metadatas'][0][i]
                }
                formatted_results.append(result)
        
        return formatted_results
        
    except Exception as e:
        raise RuntimeError(f"Failed to search by image: {str(e)}")


def get_collection_stats() -> dict:
    """Get statistics about the embeddings collection."""
    try:
        collection = get_collection()
        count = collection.count()
        
        return {
            'total_embeddings': count,
            'collection_name': collection.name,
            'metadata': collection.metadata
        }
    except Exception as e:
        return {'error': str(e)}


def get_all_categories() -> list:
    """Get list of all unique categories in the database."""
    try:
        collection = get_collection()
        all_data = collection.get()
        
        categories = set()
        for metadata in all_data['metadatas']:
            if 'category' in metadata:
                categories.add(metadata['category'])
        
        return sorted(list(categories))
    except Exception as e:
        print(f"Error getting categories: {str(e)}")
        return []


def reset_collection():
    """Reset the embeddings collection (delete all data)."""
    global _collection
    
    try:
        client = get_chroma_client()
        client.delete_collection(name="mesh_embeddings")
        _collection = None
        print("✓ Collection reset successfully")
    except Exception as e:
        print(f"Failed to reset collection: {str(e)}")


if __name__ == "__main__":
    # Test the AI module
    print("=" * 70)
    print("NEUROMESH AI MODULE TEST")
    print("=" * 70)
    
    # Test 1: Load model
    print("\n[TEST 1] Loading CLIP model...")
    model = load_clip_model()
    print(f"Model loaded: {type(model)}")
    
    # Test 2: Check for rendered images
    renders_dir = Path("data/renders")
    if renders_dir.exists():
        images = list(renders_dir.glob("*.png"))
        
        if images:
            print(f"\n[TEST 2] Found {len(images)} rendered images")
            
            # Test embedding
            test_image = images[0]
            print(f"\n[TEST 3] Generating embedding for {test_image.name}...")
            embedding = embed_image(model, str(test_image))
            print(f"Embedding shape: {embedding.shape}")
            print(f"Embedding sample: {embedding[:5]}")
            
            # Test storage
            print(f"\n[TEST 4] Storing in ChromaDB...")
            doc_id = embed_and_store(
                mesh_path=f"data/processed/test/{test_image.stem}.off",
                image_path=str(test_image),
                metadata={'vertices': 100, 'test': True}
            )
            print(f"Stored with ID: {doc_id}")
            
            # Test search
            print(f"\n[TEST 5] Testing semantic search...")
            results = search_meshes("a geometric shape", top_k=3)
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['mesh_name']} (distance: {result['distance']:.4f})")
            
            # Stats
            print(f"\n[TEST 6] Collection statistics...")
            stats = get_collection_stats()
            print(f"Total embeddings: {stats['total_embeddings']}")
        else:
            print("\nNo rendered images found. Run renderer first.")
    else:
        print("\nNo renders directory found. Run Phase 1 and renderer first.")
    
    print("\n" + "=" * 70)
