# Movie Recommender FastAPI Backend

A FastAPI backend for the movie recommendation system, designed to work with a React frontend.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
venv\Scripts\activate
pip install -r requirements-api.txt
```

### 2. Run the API

```bash
run_api.bat
```

Or manually:

```bash
venv\Scripts\activate
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## 📚 API Documentation

Once running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### Root & Health

- `GET /` - API info and status
- `GET /health` - Health check

### Movies

- `GET /movies?skip=0&limit=100` - Get all movies (paginated)
- `GET /movies/search?query=avatar&limit=10` - Search movies by title
- `GET /movie/{id}` - Get specific movie by ID

### Recommendations

- `POST /recommend` - Get recommendations by movie title
  ```json
  {
    "movie_title": "Avatar"
  }
  ```
- `GET /recommend/{movie_id}?limit=5` - Get recommendations by movie ID

## 📝 Example Usage

### Get All Movies

```bash
curl http://localhost:8000/movies?limit=10
```

### Search Movies

```bash
curl http://localhost:8000/movies/search?query=batman
```

### Get Recommendations (POST)

```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{"movie_title": "Avatar"}'
```

### Get Recommendations (GET)

```bash
curl http://localhost:8000/recommend/0?limit=5
```

## 🔧 Response Examples

### Movies List Response

```json
{
  "total": 4806,
  "movies": [
    {
      "id": 0,
      "title": "Avatar",
      "movie_id": 19995
    }
  ]
}
```

### Recommendation Response

```json
{
  "query_movie": "Avatar",
  "recommendations": [
    {
      "id": 123,
      "title": "Guardians of the Galaxy",
      "movie_id": 118340
    }
  ]
}
```

## 🌐 CORS Configuration

CORS is enabled for all origins by default. For production, update the `allow_origins` in `api.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your React app URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🔄 Integration with React

### Example React Fetch

```javascript
// Get all movies
const response = await fetch("http://localhost:8000/movies?limit=100");
const data = await response.json();

// Get recommendations
const response = await fetch("http://localhost:8000/recommend", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    movie_title: "Avatar",
  }),
});
const recommendations = await response.json();
```

## 🛠️ Development

### Run with Auto-reload

```bash
uvicorn api:app --reload
```

### Run on Different Port

```bash
uvicorn api:app --port 8080
```

### Production Deployment

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📦 Model Files Required

Ensure these files exist in the `model/` directory:

- `model/movie_list.pkl` - Processed movie data (4806 movies)
- `model/similarity.pkl` - Cosine similarity matrix

If missing, run:

```bash
venv\Scripts\python.exe generate_model.py
```

## 🐛 Troubleshooting

### Models Not Loading

- Check that `model/movie_list.pkl` and `model/similarity.pkl` exist
- Run `generate_model.py` to create them

### Port Already in Use

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### CORS Issues

- Check browser console for CORS errors
- Update `allow_origins` in `api.py` to include your frontend URL

## 🎯 Algorithm

Same content-based filtering algorithm as the Streamlit app:

- **Cosine Similarity** between movie feature vectors
- Features: genres, keywords, cast (top 3), director, overview
- Returns top 5 most similar movies

## 📊 Performance

- First request: ~1-2s (loading models)
- Subsequent requests: <100ms
- Similarity matrix: ~180MB in memory
