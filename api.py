from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pickle
import pandas as pd
import json
import ast
import requests
from typing import List, Optional, Dict
import statistics

# Try to import TextBlob, but don't fail if not available
try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False
    print("⚠ Warning: TextBlob not installed. Sentiment analysis will not be available.")
    print("  Run 'setup_sentiment.bat' to install TextBlob.")

# Initialize FastAPI app
app = FastAPI(
    title="Movie Recommender API",
    description="Content-based movie recommendation system using cosine similarity",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model data
movies_df = None
similarity_matrix = None
full_movies_df = None  # Full dataset with all attributes
preferences_data = None  # Available preferences

# TMDB Configuration
TMDB_API_KEY = "5fd684aa7ffec0db4567c813532b6f3e"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# Helper function to fetch poster URL (synchronous)
def fetch_poster_url(movie_id: int) -> Optional[str]:
    """Fetch poster URL from TMDB API with retry"""
    if not movie_id or pd.isna(movie_id):
        return None
    
    url = f"https://api.themoviedb.org/3/movie/{int(movie_id)}?api_key={TMDB_API_KEY}"
    
    # Try twice: once with SSL verification, once without
    for attempt in range(2):
        try:
            response = requests.get(url, timeout=3, verify=(attempt == 0))
            
            if response.status_code == 200:
                data = response.json()
                poster_path = data.get('poster_path')
                if poster_path:
                    return f"{TMDB_IMAGE_BASE_URL}{poster_path}"
                break
        except (requests.exceptions.SSLError, requests.exceptions.ConnectionError) as e:
            if attempt == 0:
                continue  # Try again without SSL verification
            print(f"Error fetching poster for movie {movie_id}: {str(e)}")
        except Exception as e:
            print(f"Error fetching poster for movie {movie_id}: {str(e)}")
            break
    
    return None

# Async helper to fetch multiple posters in parallel
async def fetch_posters_batch(movie_ids: List[int]) -> Dict[int, Optional[str]]:
    """Fetch multiple poster URLs in parallel"""
    import asyncio
    import aiohttp
    
    results = {}
    
    async def fetch_one(session, movie_id):
        if not movie_id or pd.isna(movie_id):
            return movie_id, None
        
        try:
            url = f"https://api.themoviedb.org/3/movie/{int(movie_id)}?api_key={TMDB_API_KEY}"
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=3)) as response:
                if response.status == 200:
                    data = await response.json()
                    poster_path = data.get('poster_path')
                    if poster_path:
                        return movie_id, f"{TMDB_IMAGE_BASE_URL}{poster_path}"
        except Exception as e:
            print(f"Error fetching poster for movie {movie_id}: {str(e)}")
        
        return movie_id, None
    
    try:
        async with aiohttp.ClientSession() as session:
            tasks = [fetch_one(session, mid) for mid in movie_ids if mid]
            results_list = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results_list:
                if isinstance(result, tuple):
                    movie_id, poster_url = result
                    results[movie_id] = poster_url
    except Exception as e:
        print(f"Error in batch poster fetch: {str(e)}")
    
    return results

# Pydantic models for request/response
class RecommendRequest(BaseModel):
    movie_title: str

class UserPreferences(BaseModel):
    genres: Optional[List[str]] = []
    actors: Optional[List[str]] = []
    directors: Optional[List[str]] = []
    keywords: Optional[List[str]] = []
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    min_rating: Optional[float] = None
    max_rating: Optional[float] = None

class PreferenceRecommendRequest(BaseModel):
    preferences: UserPreferences
    limit: Optional[int] = 10

class MovieResponse(BaseModel):
    id: int
    title: str
    movie_id: Optional[int] = None
    poster_url: Optional[str] = None

class DetailedMovieResponse(BaseModel):
    id: int
    title: str
    movie_id: Optional[int] = None
    overview: Optional[str] = None
    genres: Optional[List[str]] = []
    rating: Optional[float] = None
    year: Optional[int] = None
    match_score: Optional[float] = None
    poster_url: Optional[str] = None

class SentimentAnalysisRequest(BaseModel):
    movie_id: int

class ReviewSentiment(BaseModel):
    author: str
    content: str
    sentiment_label: str
    sentiment_score: float
    polarity: float
    subjectivity: float

class SentimentAnalysisResponse(BaseModel):
    movie_id: int
    movie_title: Optional[str] = None
    total_reviews: int
    reviews_analyzed: int
    overall_sentiment: str
    average_polarity: float
    average_subjectivity: float
    sentiment_distribution: Dict[str, int]
    reviews: List[ReviewSentiment]

class RecommendationResponse(BaseModel):
    query_movie: str
    recommendations: List[MovieResponse]

class MoviesListResponse(BaseModel):
    total: int
    movies: List[MovieResponse]

# TMDB Configuration
TMDB_API_KEY = "5fd684aa7ffec0db4567c813532b6f3e"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# Helper function to fetch poster URL
def fetch_poster_url(movie_id: int) -> Optional[str]:
    """Fetch poster URL from TMDB API"""
    if not movie_id:
        return None
    
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            poster_path = data.get('poster_path')
            if poster_path:
                return f"{TMDB_IMAGE_BASE_URL}{poster_path}"
    except:
        pass
    
    return None

# Load model data on startup
@app.on_event("startup")
async def load_models():
    global movies_df, similarity_matrix, full_movies_df, preferences_data
    try:
        movies_df = pickle.load(open('model/movie_list.pkl', 'rb'))
        similarity_matrix = pickle.load(open('model/similarity.pkl', 'rb'))
        print(f"✓ Models loaded successfully: {len(movies_df)} movies")
        
        # Load full dataset for preference-based filtering
        try:
            movies = pd.read_csv('tmdb_5000_movies.csv')
            credits = pd.read_csv('tmdb_5000_credits.csv')
            full_movies_df = movies.merge(credits, on='title')
            full_movies_df['year'] = pd.to_datetime(full_movies_df['release_date'], errors='coerce').dt.year
            print(f"✓ Full dataset loaded: {len(full_movies_df)} movies")
        except Exception as e:
            print(f"⚠ Warning: Could not load full dataset: {str(e)}")
            full_movies_df = None
        
        # Load preferences data
        try:
            with open('model/preferences.json', 'r', encoding='utf-8') as f:
                preferences_data = json.load(f)
            print(f"✓ Preferences loaded: {len(preferences_data['genres'])} genres, {len(preferences_data['actors'])} actors")
        except Exception as e:
            print(f"⚠ Warning: Could not load preferences: {str(e)}")
            preferences_data = None
            
    except Exception as e:
        print(f"✗ Error loading models: {str(e)}")
        raise

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Movie Recommender API",
        "status": "running",
        "total_movies": len(movies_df) if movies_df is not None else 0
    }

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "models_loaded": movies_df is not None and similarity_matrix is not None
    }

# Get all movies
@app.get("/movies", response_model=MoviesListResponse)
async def get_movies(skip: int = 0, limit: int = 100):
    if movies_df is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    total = len(movies_df)
    movies_subset = movies_df.iloc[skip:skip + limit]
    
    movies_list = [
        MovieResponse(
            id=int(idx),
            title=str(row['title']),
            movie_id=int(row['movie_id']) if pd.notna(row.get('movie_id')) else None
        )
        for idx, row in movies_subset.iterrows()
    ]
    
    return MoviesListResponse(total=total, movies=movies_list)

# Search movies by title
@app.get("/movies/search")
async def search_movies(query: str, limit: int = 10):
    if movies_df is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    # Case-insensitive search
    mask = movies_df['title'].str.contains(query, case=False, na=False)
    results = movies_df[mask].head(limit)
    
    # Collect movie IDs for batch poster fetching
    movie_ids_to_fetch = []
    movies_data = []
    
    for idx, row in results.iterrows():
        movie_id = int(row['movie_id']) if pd.notna(row.get('movie_id')) else None
        movies_data.append({
            'idx': int(idx),
            'title': str(row['title']),
            'movie_id': movie_id
        })
        if movie_id:
            movie_ids_to_fetch.append(movie_id)
    
    # Fetch all posters in parallel
    poster_urls = await fetch_posters_batch(movie_ids_to_fetch)
    
    # Build response with poster URLs
    movies_list = [
        MovieResponse(
            id=movie_data['idx'],
            title=movie_data['title'],
            movie_id=movie_data['movie_id'],
            poster_url=poster_urls.get(movie_data['movie_id'])
        )
        for movie_data in movies_data
    ]
    
    return {
        "query": query,
        "count": len(movies_list),
        "results": movies_list
    }

# Get specific movie by index
@app.get("/movie/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: int):
    if movies_df is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    if movie_id < 0 or movie_id >= len(movies_df):
        raise HTTPException(status_code=404, detail="Movie not found")
    
    movie = movies_df.iloc[movie_id]
    return MovieResponse(
        id=int(movie_id),
        title=str(movie['title']),
        movie_id=int(movie['movie_id']) if pd.notna(movie.get('movie_id')) else None
    )

# Get recommendations
@app.post("/recommend", response_model=RecommendationResponse)
async def recommend_movies(request: RecommendRequest):
    if movies_df is None or similarity_matrix is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    # Find movie index
    movie_matches = movies_df[movies_df['title'] == request.movie_title]
    
    if movie_matches.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Movie '{request.movie_title}' not found"
        )
    
    movie_index = movie_matches.index[0]
    
    # Calculate recommendations
    distances = sorted(
        list(enumerate(similarity_matrix[movie_index])),
        reverse=True,
        key=lambda x: x[1]
    )
    
    # Get top 5 recommendations (excluding the movie itself)
    top_movies = []
    movie_ids_to_fetch = []
    
    for i in distances[1:6]:
        idx = int(i[0])
        movie = movies_df.iloc[idx]
        movie_id = int(movie['movie_id']) if pd.notna(movie.get('movie_id')) else None
        
        top_movies.append({
            'idx': idx,
            'title': str(movie['title']),
            'movie_id': movie_id
        })
        
        if movie_id:
            movie_ids_to_fetch.append(movie_id)
    
    # Fetch all posters in parallel
    poster_urls = await fetch_posters_batch(movie_ids_to_fetch)
    
    # Build recommendations with poster URLs
    recommendations = []
    for movie_data in top_movies:
        recommendations.append(
            MovieResponse(
                id=movie_data['idx'],
                title=movie_data['title'],
                movie_id=movie_data['movie_id'],
                poster_url=poster_urls.get(movie_data['movie_id'])
            )
        )
    
    return RecommendationResponse(
        query_movie=request.movie_title,
        recommendations=recommendations
    )

# Get recommendations by movie ID
@app.get("/recommend/{movie_id}")
async def recommend_by_id(movie_id: int, limit: int = 5):
    if movies_df is None or similarity_matrix is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    if movie_id < 0 or movie_id >= len(movies_df):
        raise HTTPException(status_code=404, detail="Movie not found")
    
    # Calculate recommendations
    distances = sorted(
        list(enumerate(similarity_matrix[movie_id])),
        reverse=True,
        key=lambda x: x[1]
    )
    
    # Get top N recommendations (excluding the movie itself)
    recommendations = []
    for i in distances[1:limit + 1]:
        idx = int(i[0])  # Convert numpy.int64 to Python int
        movie = movies_df.iloc[idx]
        recommendations.append({
            "id": idx,
            "title": str(movie['title']),  # Ensure string
            "similarity_score": float(i[1]),
            "movie_id": int(movie['movie_id']) if pd.notna(movie.get('movie_id')) else None
        })
    
    query_movie = movies_df.iloc[movie_id]
    
    return {
        "query_movie": {
            "id": int(movie_id),
            "title": str(query_movie['title'])
        },
        "recommendations": recommendations
    }

# Get available preferences
@app.get("/preferences")
async def get_preferences():
    """Get all available preferences for user selection"""
    if preferences_data is None:
        raise HTTPException(status_code=503, detail="Preferences not loaded")
    
    return {
        "genres": preferences_data['genres'],
        "actors": preferences_data['actors'][:200],  # Top 200 actors
        "directors": preferences_data['directors'][:100],  # Top 100 directors
        "keywords": preferences_data['keywords'][:100],  # Top 100 keywords
        "year_range": preferences_data['year_range'],
        "rating_range": preferences_data['rating_range']
    }

# Get recommendations based on user preferences
@app.post("/recommend/preferences")
async def recommend_by_preferences(request: PreferenceRecommendRequest):
    """Get movie recommendations based on user preferences"""
    if full_movies_df is None:
        raise HTTPException(status_code=503, detail="Full dataset not loaded")
    
    prefs = request.preferences
    filtered_df = full_movies_df.copy()
    
    # Helper function to parse JSON columns
    def parse_json_column(value):
        try:
            parsed = ast.literal_eval(value)
            return [item['name'] for item in parsed if 'name' in item]
        except:
            return []
    
    # Helper function to get director from crew
    def get_director(crew):
        try:
            parsed = ast.literal_eval(crew)
            for person in parsed:
                if person.get('job') == 'Director':
                    return person['name']
        except:
            pass
        return None
    
    # Helper function to get top cast
    def get_cast(cast_str, limit=10):
        try:
            parsed = ast.literal_eval(cast_str)
            return [person['name'] for person in parsed[:limit] if 'name' in person]
        except:
            return []
    
    # Calculate match scores
    match_scores = []
    
    for idx, row in filtered_df.iterrows():
        score = 0
        matches = []
        
        # Genre matching
        if prefs.genres:
            movie_genres = parse_json_column(row['genres'])
            genre_matches = set(prefs.genres) & set(movie_genres)
            if genre_matches:
                score += len(genre_matches) * 3  # Weight: 3 points per genre
                matches.extend(list(genre_matches))
        
        # Director matching
        if prefs.directors:
            movie_director = get_director(row['crew'])
            if movie_director in prefs.directors:
                score += 5  # Weight: 5 points for director match
                matches.append(movie_director)
        
        # Actor matching
        if prefs.actors:
            movie_cast = get_cast(row['cast'])
            actor_matches = set(prefs.actors) & set(movie_cast)
            if actor_matches:
                score += len(actor_matches) * 2  # Weight: 2 points per actor
                matches.extend(list(actor_matches))
        
        # Keyword matching
        if prefs.keywords:
            movie_keywords = parse_json_column(row['keywords'])
            keyword_matches = set(prefs.keywords) & set(movie_keywords)
            if keyword_matches:
                score += len(keyword_matches)  # Weight: 1 point per keyword
        
        # Year filter
        if prefs.min_year or prefs.max_year:
            movie_year = row['year']
            if pd.notna(movie_year):
                if prefs.min_year and movie_year < prefs.min_year:
                    continue
                if prefs.max_year and movie_year > prefs.max_year:
                    continue
        
        # Rating filter
        if prefs.min_rating or prefs.max_rating:
            movie_rating = row['vote_average']
            if pd.notna(movie_rating):
                if prefs.min_rating and movie_rating < prefs.min_rating:
                    continue
                if prefs.max_rating and movie_rating > prefs.max_rating:
                    continue
        
        if score > 0:
            match_scores.append({
                'index': idx,
                'score': score,
                'title': row['title'],
                'movie_id': row['id'],
                'overview': row['overview'] if pd.notna(row['overview']) else '',
                'genres': parse_json_column(row['genres']),
                'rating': float(row['vote_average']) if pd.notna(row['vote_average']) else None,
                'year': int(row['year']) if pd.notna(row['year']) else None
            })
    
    # Sort by score and get top N
    match_scores.sort(key=lambda x: x['score'], reverse=True)
    top_matches = match_scores[:request.limit]
    
    if not top_matches:
        return {
            "total_matches": 0,
            "recommendations": [],
            "message": "No movies found matching your preferences. Try adjusting your filters."
        }
    
    recommendations = []
    for match in top_matches:
        movie_id = int(match['movie_id']) if pd.notna(match['movie_id']) else None
        poster_url = fetch_poster_url(movie_id) if movie_id else None
        
        recommendations.append(
            DetailedMovieResponse(
                id=int(match['index']),
                title=str(match['title']),
                movie_id=movie_id,
                overview=str(match['overview'])[:200] + '...' if len(match['overview']) > 200 else str(match['overview']),
                genres=match['genres'],
                rating=match['rating'],
                year=match['year'],
                match_score=float(match['score']),
                poster_url=poster_url
            )
        )
    
    return {
        "total_matches": len(match_scores),
        "recommendations": recommendations,
        "preferences_used": {
            "genres": prefs.genres,
            "actors": prefs.actors,
            "directors": prefs.directors,
            "keywords": prefs.keywords
        }
    }

# Sentiment Analysis Endpoint
@app.post("/analyze-sentiment", response_model=SentimentAnalysisResponse)
async def analyze_movie_sentiment(request: SentimentAnalysisRequest):
    """Fetch reviews from TMDB and perform sentiment analysis"""
    movie_id = request.movie_id
    
    try:
        # Check if TextBlob is available
        if not TEXTBLOB_AVAILABLE:
            raise HTTPException(
                status_code=503, 
                detail="Sentiment analysis not available. Please run: setup_sentiment.bat"
            )
        
        # Fetch movie details with retry
        movie_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}"
        
        movie_response = None
        for attempt in range(2):
            try:
                movie_response = requests.get(movie_url, timeout=10, verify=(attempt == 0))
                if movie_response.status_code == 200:
                    break
            except (requests.exceptions.SSLError, requests.exceptions.ConnectionError):
                if attempt == 0:
                    import time
                    time.sleep(0.3)
                continue
        
        if not movie_response or movie_response.status_code != 200:
            raise HTTPException(
                status_code=404,
                detail=f"Movie not found on TMDB (ID: {movie_id})"
            )
        
        movie_data = movie_response.json()
        movie_title = movie_data.get('title', 'Unknown')
        
        # Fetch reviews from TMDB with retry logic
        reviews_url = f"https://api.themoviedb.org/3/movie/{movie_id}/reviews?api_key={TMDB_API_KEY}"
        
        # Try up to 3 times with different approaches
        response = None
        last_error = None
        
        for attempt in range(3):
            try:
                if attempt == 0:
                    # First attempt: normal request
                    response = requests.get(reviews_url, timeout=10, verify=True)
                elif attempt == 1:
                    # Second attempt: with session and retry adapter
                    from requests.adapters import HTTPAdapter
                    from urllib3.util.retry import Retry
                    
                    session = requests.Session()
                    retry_strategy = Retry(
                        total=2,
                        backoff_factor=0.5,
                        status_forcelist=[500, 502, 503, 504]
                    )
                    adapter = HTTPAdapter(max_retries=retry_strategy)
                    session.mount("https://", adapter)
                    response = session.get(reviews_url, timeout=10, verify=True)
                else:
                    # Third attempt: disable SSL verification (last resort)
                    response = requests.get(reviews_url, timeout=10, verify=False)
                
                if response and response.status_code == 200:
                    break
                    
            except (requests.exceptions.SSLError, requests.exceptions.ConnectionError) as e:
                last_error = e
                print(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < 2:
                    import time
                    time.sleep(0.5)  # Wait before retry
                continue
        
        if not response or response.status_code != 200:
            if last_error:
                raise HTTPException(
                    status_code=503,
                    detail="TMDB API connection failed. This is usually temporary. Please try again in a moment."
                )
            raise HTTPException(
                status_code=404, 
                detail=f"Could not fetch reviews from TMDB. Status: {response.status_code if response else 'No response'}"
            )
        
        data = response.json()
        reviews = data.get('results', [])
        
        print(f"Fetched {len(reviews)} reviews for movie ID {movie_id}")
        
        if not reviews:
            return SentimentAnalysisResponse(
                movie_id=movie_id,
                movie_title=movie_title,
                total_reviews=0,
                reviews_analyzed=0,
                overall_sentiment="No reviews available",
                average_polarity=0.0,
                average_subjectivity=0.0,
                sentiment_distribution={"Positive": 0, "Neutral": 0, "Negative": 0},
                reviews=[]
            )
        
        # Analyze sentiment for each review
        analyzed_reviews = []
        polarities = []
        subjectivities = []
        sentiment_counts = {"Positive": 0, "Neutral": 0, "Negative": 0}
        
        for review in reviews[:10]:  # Analyze up to 10 reviews
            content = review.get('content', '')
            author = review.get('author', 'Anonymous')
            
            # Perform sentiment analysis using TextBlob
            blob = TextBlob(content)
            polarity = blob.sentiment.polarity  # -1 to 1
            subjectivity = blob.sentiment.subjectivity  # 0 to 1
            
            # Determine sentiment label
            if polarity > 0.1:
                sentiment_label = "Positive"
                sentiment_counts["Positive"] += 1
            elif polarity < -0.1:
                sentiment_label = "Negative"
                sentiment_counts["Negative"] += 1
            else:
                sentiment_label = "Neutral"
                sentiment_counts["Neutral"] += 1
            
            # Convert polarity to 0-100 scale for frontend
            sentiment_score = (polarity + 1) * 50  # Convert -1,1 to 0,100
            
            polarities.append(polarity)
            subjectivities.append(subjectivity)
            
            analyzed_reviews.append(ReviewSentiment(
                author=author,
                content=content[:300] + '...' if len(content) > 300 else content,
                sentiment_label=sentiment_label,
                sentiment_score=sentiment_score,
                polarity=polarity,
                subjectivity=subjectivity
            ))
        
        # Calculate overall sentiment
        avg_polarity = statistics.mean(polarities) if polarities else 0.0
        avg_subjectivity = statistics.mean(subjectivities) if subjectivities else 0.0
        
        if avg_polarity > 0.1:
            overall_sentiment = "Positive"
        elif avg_polarity < -0.1:
            overall_sentiment = "Negative"
        else:
            overall_sentiment = "Neutral"
        
        return SentimentAnalysisResponse(
            movie_id=movie_id,
            movie_title=movie_title,
            total_reviews=len(reviews),
            reviews_analyzed=len(analyzed_reviews),
            overall_sentiment=overall_sentiment,
            average_polarity=avg_polarity,
            average_subjectivity=avg_subjectivity,
            sentiment_distribution=sentiment_counts,
            reviews=analyzed_reviews
        )
        
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=503, 
            detail="TMDB API timeout. Please try again."
        )
    except requests.exceptions.RequestException as e:
        print(f"TMDB API error: {str(e)}")
        raise HTTPException(
            status_code=503, 
            detail=f"Failed to connect to TMDB API. Check your internet connection."
        )
    except ImportError as e:
        print(f"TextBlob import error: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="Sentiment analysis library not installed. Run: setup_sentiment.bat"
        )
    except Exception as e:
        print(f"Sentiment analysis error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500, 
            detail=f"Error analyzing sentiment: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
