"""
Flask API Backend for NeuroMesh
Provides REST API for 3D mesh semantic search
"""

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.ai import search_meshes, search_by_image, get_collection_stats, get_all_categories, get_collection

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'NeuroMesh API'})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get collection statistics"""
    try:
        stats = get_collection_stats()
        print(f"Stats endpoint - Total embeddings: {stats.get('total_embeddings', 0)}")
        return jsonify(stats)
    except Exception as e:
        print(f"Stats error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all available categories"""
    try:
        categories = get_all_categories()
        return jsonify({'categories': categories, 'count': len(categories)})
    except Exception as e:
        print(f"Categories error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/search', methods=['POST'])
def search():
    """
    Search for meshes using natural language with real-time analytics
    Request body: {"query": "cylinder", "top_k": 3, "category_filter": "chair"}
    """
    try:
        import time
        from collections import Counter
        import numpy as np
        
        data = request.get_json()
        query = data.get('query', '')
        top_k = data.get('top_k', 3)
        category_filter = data.get('category_filter', None)
        
        print(f"Search request - Query: '{query}', top_k: {top_k}, filter: {category_filter}")
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Track search time
        start_time = time.time()
        
        # Get more results if filtering
        search_k = top_k * 3 if category_filter else top_k
        results = search_meshes(query, top_k=search_k)
        
        # Apply category filter if specified
        if category_filter:
            results = [r for r in results if r['metadata']['category'] == category_filter][:top_k]
        
        search_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Calculate analytics
        analytics = {}
        if results:
            distances = [r['distance'] for r in results]
            categories = [r['metadata']['category'] for r in results]
            vertices_list = [r['metadata'].get('vertices', 0) for r in results]
            
            # Category analysis
            category_counts = Counter(categories)
            most_common_cat, most_common_count = category_counts.most_common(1)[0]
            
            # Match quality scores
            match_scores = [max(0, 200 - d) for d in distances]
            
            analytics = {
                'search_time_ms': round(search_time, 2),
                'results_found': len(results),
                'avg_match_score': round(np.mean(match_scores), 1),
                'best_match_score': round(match_scores[0], 1),
                'worst_match_score': round(match_scores[-1], 1),
                'score_range': round(match_scores[0] - match_scores[-1], 1),
                'category_breakdown': dict(category_counts),
                'dominant_category': most_common_cat,
                'category_consistency': round((most_common_count / len(results)) * 100, 1),
                'unique_categories': len(category_counts),
                'avg_complexity': round(np.mean(vertices_list), 0) if vertices_list else 0,
                'complexity_range': f"{min(vertices_list)}-{max(vertices_list)}" if vertices_list else "0",
            }
        
        print(f"Search complete - {len(results)} results in {search_time:.2f}ms")
        
        return jsonify({
            'query': query,
            'results': results,
            'count': len(results),
            'filtered': category_filter is not None,
            'analytics': analytics
        })
    
    except Exception as e:
        print(f"Search error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/search_image', methods=['POST'])
def search_image():
    """
    Search for meshes using an uploaded image
    Request: multipart/form-data with 'image' file and optional 'top_k'
    """
    try:
        import time
        from collections import Counter
        import numpy as np
        import tempfile
        import os
        
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        # Get top_k from form data
        top_k = int(request.form.get('top_k', 3))
        
        print(f"Image search request - File: {image_file.filename}, top_k: {top_k}")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(image_file.filename)[1]) as tmp_file:
            image_file.save(tmp_file.name)
            tmp_path = tmp_file.name
        
        try:
            # Track search time
            start_time = time.time()
            
            # Search using the image
            results = search_by_image(tmp_path, top_k=top_k)
            
            search_time = (time.time() - start_time) * 1000  # Convert to ms
            
            # Calculate analytics
            analytics = {}
            if results:
                distances = [r['distance'] for r in results]
                categories = [r['metadata']['category'] for r in results]
                vertices_list = [r['metadata'].get('vertices', 0) for r in results]
                
                # Category analysis
                category_counts = Counter(categories)
                most_common_cat, most_common_count = category_counts.most_common(1)[0]
                
                # Match quality scores
                match_scores = [max(0, 200 - d) for d in distances]
                
                analytics = {
                    'search_time_ms': round(search_time, 2),
                    'results_found': len(results),
                    'avg_match_score': round(np.mean(match_scores), 1),
                    'best_match_score': round(match_scores[0], 1),
                    'worst_match_score': round(match_scores[-1], 1),
                    'score_range': round(match_scores[0] - match_scores[-1], 1),
                    'category_breakdown': dict(category_counts),
                    'dominant_category': most_common_cat,
                    'category_consistency': round((most_common_count / len(results)) * 100, 1),
                    'unique_categories': len(category_counts),
                    'avg_complexity': round(np.mean(vertices_list), 0) if vertices_list else 0,
                    'complexity_range': f"{min(vertices_list)}-{max(vertices_list)}" if vertices_list else "0",
                }
            
            print(f"Image search complete - {len(results)} results in {search_time:.2f}ms")
            
            return jsonify({
                'query': f"Image: {image_file.filename}",
                'search_type': 'image',
                'results': results,
                'count': len(results),
                'analytics': analytics
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    
    except Exception as e:
        print(f"Image search error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/image/<path:filename>', methods=['GET'])
def serve_image(filename):
    """Serve rendered images"""
    try:
        image_path = project_root / filename
        if image_path.exists():
            return send_file(str(image_path), mimetype='image/png')
        else:
            return jsonify({'error': 'Image not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/mesh/<path:filename>', methods=['GET'])
def serve_mesh(filename):
    """Serve mesh files - converts .off to .obj on-the-fly for Three.js"""
    try:
        import trimesh
        import tempfile
        
        # Handle .obj request
        if filename.endswith('.obj'):
            # Check if original .off file exists
            off_filename = filename.replace('.obj', '.off')
            off_path = project_root / off_filename
            
            if off_path.exists():
                # Convert .off to .obj on-the-fly
                mesh = trimesh.load(str(off_path))
                
                # Create temporary .obj file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.obj', delete=False) as tmp:
                    mesh.export(tmp.name, file_type='obj')
                    tmp_path = tmp.name
                
                return send_file(tmp_path, mimetype='text/plain', as_attachment=False)
            
            # Check if .obj already exists
            obj_path = project_root / filename
            if obj_path.exists():
                return send_file(str(obj_path), mimetype='text/plain')
        
        # Handle .off file directly
        mesh_path = project_root / filename
        if mesh_path.exists():
            return send_file(str(mesh_path))
        
        return jsonify({'error': 'Mesh not found'}), 404
        
    except Exception as e:
        print(f"Error serving mesh {filename}: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("=" * 70)
    print("NEUROMESH API SERVER")
    print("=" * 70)
    print("\nStarting Flask API server...")
    print("API will be available at: http://localhost:5001")
    print("\nEndpoints:")
    print("  GET  /api/health         - Health check")
    print("  GET  /api/stats          - Collection statistics")
    print("  POST /api/search         - Search meshes by text")
    print("  POST /api/search_image   - Search meshes by image")
    print("  GET  /api/image/<path>   - Serve images")
    print("  GET  /api/mesh/<path>    - Serve mesh files")
    print("\n" + "=" * 70)
    
    app.run(host='0.0.0.0', port=5001, debug=True)

