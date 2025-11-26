# NeuroMesh 🧠✨

> Search for 3D models like you search on Google - just type what you want or upload a picture!

![Screenshot of NeuroMesh](screenshots/main.png)

## What is this?

Ever tried to find a specific 3D model in a huge library? It's painful. You have to scroll through hundreds of files or remember exact names.

**NeuroMesh solves this.** Just type "modern chair" or upload a photo, and it finds matching 3D models instantly. It uses AI to actually *understand* what you're looking for.

### The Cool Part

- 🔍 **Search by text**: "red car", "office chair", "modern lamp"
- 📸 **Search by image**: Upload a photo and find similar 3D models
- 🎯 **Actually works**: ~1,750 models indexed, more being added
- ⚡ **Fast**: Results in under a second
- 🎨 **Beautiful UI**: Dark galaxy theme with 3D previews

![Search Interface](screenshots/search.png)

---

## How It Works

Think of it like this:
1. We have a bunch of 3D models (chairs, cars, lamps, etc.)
2. We take pictures of them from different angles
3. We use AI (CLIP by OpenAI) to understand what's in each picture
4. When you search, the AI finds models that match your description

No manual tagging, no complicated categories - just smart AI matching.

![3D Model Viewer](screenshots/3d-viewer.png)

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

```bash
cd frontend
npm install
```

### 2. Start Everything

```bash
./start.sh
```

This starts both the backend (Python/Flask) and frontend (React).

### 3. Open Your Browser

Go to **http://localhost:3000** and start searching!

![Analytics Dashboard](screenshots/analytics.png)

---

## Features

### Text Search
Type what you're looking for:
- "chair" → finds chairs
- "airplane" → finds airplanes  
- "modern furniture" → finds furniture

### Image Search
Upload a photo and find similar 3D models. Great for:
- Finding CAD models from product photos
- Matching design references
- Reverse 3D search

### Category Filter
Filter results by specific categories:
- Only show chairs, tables, lamps, etc.
- 40+ categories available
- Better accuracy when you know what you want

### Real-Time Analytics
Every search shows:
- Response time
- Match quality score
- Category consistency
- Model complexity stats

### Interactive 3D Viewer
- Rotate and zoom 3D models
- View from any angle
- Smooth animations
- Loads actual mesh geometry

---

## The Tech Stack

Built with modern tools:

**Backend:**
- Python 3.10
- Flask (REST API)
- CLIP (OpenAI's vision AI)
- ChromaDB (vector database)
- PyRender + Trimesh (3D processing)

**Frontend:**
- React 18
- Material-UI
- Three.js (3D viewer)
- Axios

**Data:**
- ModelNet40 dataset
- 1,750+ models indexed
- 40 object categories

---

## Project Structure

```
NeuroMesh/
├── backend/              # Flask API server
│   ├── api.py           # Main API endpoints
│   └── convert_off_to_obj.py
│
├── frontend/            # React web app
│   ├── src/
│   │   ├── App.js              # Main app
│   │   ├── ImageUpload.js      # Image search
│   │   ├── SearchAnalytics.js  # Analytics display
│   │   ├── MeshViewer3D.js     # 3D viewer
│   │   └── Starfield.js        # Background
│   └── public/
│
├── src/                 # Core Python modules
│   ├── ai.py           # CLIP embeddings & ChromaDB
│   ├── renderer.py     # 3D rendering
│   ├── geometry.py     # Mesh processing
│   └── data_loader.py
│
├── data/
│   ├── raw/            # Original 3D models
│   └── renders_large/  # Generated 2D images
│
└── chroma_data/        # Vector database
```

---

## How to Add More Models

Want to add your own 3D models?

1. Put `.off` files in `data/raw/ModelNet40/[category]/train/`
2. Run the processor:

```bash
python3 process_large_dataset.py
```

It will:
- Render images from your 3D models
- Generate AI embeddings
- Add them to the searchable database

---

## Screenshots

### Main Search Interface
![Main Interface](screenshots/main.png)
*Clean, minimal search with category filtering*

### Text Search Results
![Text Search](screenshots/text-search.png)
*Search "airplane" - gets 3 airplane models with analytics*

### Image Search
![Image Search](screenshots/image-search.png)
*Upload a photo to find similar 3D models*

### 3D Model Viewer
![3D Viewer](screenshots/3d-viewer.png)
*Interactive 3D preview with rotation and zoom*

### Analytics Dashboard
![Analytics](screenshots/analytics.png)
*Real-time performance metrics for each search*

---

## How Accurate Is It?

Pretty good! Here's what I've tested:

| Search | Results | Accuracy |
|--------|---------|----------|
| "airplane" | 3 airplanes | ✅ 100% |
| "chair" | 1 chair, 2 stools | ⚠️ 66% (similar items) |
| "car" | 3 cars | ✅ 100% |
| "lamp" | 2 lamps, 1 other | ⚠️ 66% |

**Using category filter:** 90-100% accuracy

**Why not perfect?**
- Some objects look similar (chair vs stool)
- Single-angle rendering has limits
- Need more training data for some categories

---

## Future Improvements

Ideas for making this even better:

- [ ] Multi-view embeddings (6 angles → 1 embedding)
- [ ] Support more file formats (.STL, .FBX, .STEP)
- [ ] Point cloud search
- [ ] 3D shape completion (fix broken meshes)
- [ ] Text-to-3D generation
- [ ] Export/download functionality
- [ ] User collections and favorites
- [ ] API rate limiting and authentication

---

## Why I Built This

I wanted to learn:
- How CLIP works with 3D data
- Vector databases and semantic search
- Building a full-stack ML application
- 3D processing and rendering

And honestly? Searching for 3D models sucks. This makes it better.

---

## Performance

**Current Stats:**
- 1,750 models indexed
- ~400ms average search time
- 512-dimensional embeddings
- ~200MB database size

**Tested on:** MacBook (M1/M2 should be fast, Intel will be slower)

---

## Troubleshooting

**Search returns wrong results?**
- Use the category filter
- Try more specific queries
- Upload an image instead

**3D model not loading?**
- Check browser console (F12)
- Make sure backend is running
- Try refreshing the page

**Backend won't start?**
- Check if port 5001 is free: `lsof -i :5001`
- Install dependencies: `pip install -r requirements.txt`

**Frontend won't start?**
- Check if port 3000 is free: `lsof -i :3000`
- Install dependencies: `cd frontend && npm install`

---

## Contributing

Want to make this better? Cool! Here's how:

1. Fork the repo
2. Make your changes
3. Test it works
4. Submit a PR

Ideas welcome! Open an issue if you have suggestions.

---

## License

MIT License - use it however you want!

---

## Acknowledgments

Built with:
- [CLIP](https://github.com/openai/CLIP) by OpenAI
- [ModelNet40](https://modelnet.cs.princeton.edu/) dataset
- [ChromaDB](https://www.trychroma.com/) for vector search
- [Three.js](https://threejs.org/) for 3D rendering
- [Material-UI](https://mui.com/) for the beautiful interface

---

## Contact

Questions? Issues? Just want to chat about 3D AI?

Open an issue or reach out!

---

**Made with ☕ and lots of debugging**

*P.S. Yes, the galaxy background is just for fun. It looks cool though, right?* ✨
