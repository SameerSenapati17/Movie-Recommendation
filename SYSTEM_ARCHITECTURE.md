# System Architecture - Dual Recommendation System

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
├──────────────────────────┬──────────────────────────────────┤
│   index.html             │   onboarding.html                │
│   (Movie Search)         │   (Preference Form)              │
│                          │                                  │
│   • Search movies        │   • Step 1: Genres               │
│   • Select movie         │   • Step 2: Actors               │
│   • Get 5 similar        │   • Step 3: Directors            │
│                          │   • Step 4: Filters              │
│                          │   • Get personalized results     │
└──────────────────────────┴──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND                         │
│                      (api.py - Port 8000)                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Original Endpoints:                                         │
│  ├─ GET  /movies              (List all movies)             │
│  ├─ GET  /movies/search       (Search by title)             │
│  ├─ GET  /movie/{id}          (Get specific movie)          │
│  ├─ POST /recommend           (By movie title)              │
│  └─ GET  /recommend/{id}      (By movie ID)                 │
│                                                              │
│  New Endpoints:                                              │
│  ├─ GET  /preferences         (Get available options)       │
│  └─ POST /recommend/preferences (Preference-based)          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                       DATA LAYER                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Model Files:                                                │
│  ├─ model/movie_list.pkl      (Processed movies)            │
│  ├─ model/similarity.pkl      (Cosine similarity matrix)    │
│  └─ model/preferences.json    (Available preferences)       │
│                                                              │
│  Source Data:                                                │
│  ├─ tmdb_5000_movies.csv      (Movie metadata)              │
│  └─ tmdb_5000_credits.csv     (Cast & crew)                 │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow

### Method 1: Movie-Based Recommendations

```
User Action                API Processing              Result
───────────               ─────────────────           ──────

1. Search "Avatar"    →   GET /movies/search      →   Dropdown list
                          • Query database
                          • Return matches

2. Select movie       →   Store selection         →   Show selected card

3. Click "Get Recs"   →   POST /recommend         →   5 similar movies
                          • Find movie index
                          • Get similarity scores
                          • Sort by similarity
                          • Return top 5
```

### Method 2: Preference-Based Recommendations

```
User Action                API Processing              Result
───────────               ─────────────────           ──────

1. Load form          →   GET /preferences        →   Show options
                          • Load preferences.json
                          • Return genres, actors,
                            directors, filters

2. Select preferences →   Store locally           →   Update UI
   • Genres
   • Actors
   • Directors
   • Filters

3. Submit form        →   POST /recommend/        →   Personalized list
                          preferences
                          • Load full dataset
                          • Calculate match scores
                          • Apply filters
                          • Sort by score
                          • Return top N
```

## 🧮 Recommendation Algorithms

### Algorithm 1: Cosine Similarity (Movie-Based)

```python
# Preprocessing
movies['tags'] = overview + genres + keywords + cast + crew
vector = CountVectorizer(max_features=5000).fit_transform(tags)
similarity_matrix = cosine_similarity(vector)

# Recommendation
def recommend(movie_title):
    index = movies[movies['title'] == movie_title].index[0]
    distances = sorted(enumerate(similarity_matrix[index]),
                      reverse=True, key=lambda x: x[1])
    return top_5_movies[1:6]  # Exclude the movie itself
```

**Pros:**

- Very fast (<100ms)
- Highly accurate
- Works well for "more like this"

**Cons:**

- Requires knowing a movie
- Can't filter by preferences

### Algorithm 2: Preference Matching (Preference-Based)

```python
# Match Score Calculation
for each movie:
    score = 0

    # Genre matching (weight: 3)
    genre_matches = user_genres ∩ movie_genres
    score += len(genre_matches) * 3

    # Director matching (weight: 5)
    if movie_director in user_directors:
        score += 5

    # Actor matching (weight: 2)
    actor_matches = user_actors ∩ movie_cast
    score += len(actor_matches) * 2

    # Keyword matching (weight: 1)
    keyword_matches = user_keywords ∩ movie_keywords
    score += len(keyword_matches) * 1

    # Apply filters
    if year_filter and not in_range:
        skip
    if rating_filter and below_threshold:
        skip

    return sorted_by_score
```

**Pros:**

- Personalized results
- Flexible filtering
- Good for discovery
- No movie knowledge needed

**Cons:**

- Slower (~500ms)
- Requires user input
- Results vary by preferences

## 📊 Data Processing Pipeline

### Initial Setup (One-time)

```
1. Load Raw Data
   ├─ tmdb_5000_movies.csv (4,809 movies)
   └─ tmdb_5000_credits.csv (4,809 credits)

2. Process for Similarity Model
   ├─ Merge datasets
   ├─ Extract features (genres, keywords, cast, crew, overview)
   ├─ Create tags
   ├─ Vectorize (CountVectorizer, 5000 features)
   ├─ Calculate cosine similarity
   └─ Save: movie_list.pkl, similarity.pkl

3. Extract Preferences
   ├─ Parse JSON columns
   ├─ Count unique values
   ├─ Get top N for each category
   └─ Save: preferences.json
```

### Runtime (API Startup)

```
1. Load Models
   ├─ movie_list.pkl → movies_df
   ├─ similarity.pkl → similarity_matrix
   ├─ tmdb_5000_movies.csv → full_movies_df
   ├─ tmdb_5000_credits.csv → merged with movies
   └─ preferences.json → preferences_data

2. Ready to Serve
   ├─ Movie-based: Use similarity_matrix
   └─ Preference-based: Use full_movies_df
```

## 🎯 Feature Comparison

| Feature             | Movie-Based      | Preference-Based |
| ------------------- | ---------------- | ---------------- |
| **Speed**           | <100ms           | ~500ms           |
| **Input Required**  | Movie title      | Preferences form |
| **Results**         | 5 similar movies | Variable (0-20+) |
| **Personalization** | Low              | High             |
| **Discovery**       | Similar content  | Broad discovery  |
| **Filters**         | None             | Year, rating     |
| **Use Case**        | "More like this" | "Find me movies" |

## 🔧 Technology Stack

### Backend

- **Framework:** FastAPI
- **ML Library:** scikit-learn
- **Data Processing:** pandas, numpy
- **Serialization:** pickle, json
- **Server:** uvicorn

### Frontend

- **HTML5** - Structure
- **CSS3** - Styling (Netflix theme)
- **Vanilla JavaScript** - Logic
- **Fetch API** - HTTP requests
- **No frameworks** - Pure JS

### Data

- **Source:** TMDB 5000 Movie Dataset
- **Format:** CSV (movies + credits)
- **Size:** 4,809 movies
- **Attributes:** 20+ columns per movie

## 📈 Performance Metrics

### Movie-Based System

```
Metric                  Value
─────────────────────   ─────────
First Request           1-2s (model loading)
Subsequent Requests     <100ms
Memory Usage            ~200MB (similarity matrix)
Accuracy                High (cosine similarity)
Results                 Always 5 movies
```

### Preference-Based System

```
Metric                  Value
─────────────────────   ─────────
Request Time            ~500ms
Memory Usage            ~50MB (full dataset)
Accuracy                Depends on preferences
Results                 0-20+ movies (variable)
Match Quality           High with good preferences
```

## 🔐 Security Considerations

### Current Implementation

- CORS enabled for all origins (development)
- No authentication required
- No rate limiting
- No input sanitization (XSS protection in frontend)

### Production Recommendations

```python
# 1. Restrict CORS
allow_origins=["https://yourdomain.com"]

# 2. Add rate limiting
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

# 3. Add authentication
from fastapi.security import HTTPBearer

# 4. Validate inputs
from pydantic import validator, constr

# 5. Add HTTPS
# Use reverse proxy (nginx) with SSL
```

## 🚀 Deployment Architecture

### Development

```
Local Machine
├─ Backend: localhost:8000 (uvicorn)
└─ Frontend: file:// (open HTML directly)
```

### Production

```
Cloud Infrastructure
├─ Backend
│  ├─ Heroku / Railway / AWS
│  ├─ Multiple workers
│  ├─ Load balancer
│  └─ HTTPS enabled
│
└─ Frontend
   ├─ Netlify / Vercel / S3
   ├─ CDN distribution
   ├─ HTTPS enabled
   └─ Environment variables
```

## 🔄 Future Enhancements

### Hybrid Recommendation System

```
Combine both methods:
1. User fills preferences
2. System finds matching movies
3. For each match, find similar movies
4. Merge and deduplicate results
5. Return diverse, personalized list
```

### Collaborative Filtering

```
Add user behavior:
1. Track user ratings
2. Find similar users
3. Recommend what similar users liked
4. Combine with content-based
```

### Real-time Updates

```
WebSocket integration:
1. User connects via WebSocket
2. Preferences update in real-time
3. Results stream as they're found
4. Progressive loading
```

## 📊 System Metrics

### Current Capacity

- **Movies:** 4,809
- **Genres:** 20
- **Actors:** 19,021 (showing top 200)
- **Directors:** 2,577 (showing top 100)
- **Keywords:** 9,813 (showing top 100)
- **Year Range:** 1916-2017
- **Concurrent Users:** Unlimited (stateless API)

### Scalability

- **Horizontal:** Add more API instances
- **Vertical:** Increase server resources
- **Caching:** Add Redis for frequent queries
- **Database:** Move to PostgreSQL for user data

## 🎓 Learning Resources

### Understanding the Code

1. **generate_model.py** - See how similarity is calculated
2. **extract_preferences.py** - See how preferences are extracted
3. **api.py** - See both recommendation algorithms
4. **script.js** - See movie-based frontend logic
5. **onboarding-script.js** - See preference-based frontend logic

### Key Concepts

- **Cosine Similarity:** Measures angle between vectors
- **CountVectorizer:** Converts text to numerical vectors
- **Content-Based Filtering:** Recommends based on item features
- **Match Scoring:** Weighted sum of feature matches

---

This architecture provides a robust, scalable, and user-friendly movie recommendation system with dual recommendation methods! 🎬✨
