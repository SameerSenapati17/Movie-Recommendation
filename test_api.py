"""
Test script for the Movie Recommender API
Run this after starting the API server
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_root():
    print("\n1. Testing root endpoint...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_health():
    print("\n2. Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_get_movies():
    print("\n3. Testing get movies (first 5)...")
    response = requests.get(f"{BASE_URL}/movies?limit=5")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total movies: {data['total']}")
    print(f"First 5 movies:")
    for movie in data['movies']:
        print(f"  - {movie['title']} (ID: {movie['id']})")

def test_search_movies():
    print("\n4. Testing movie search...")
    query = "avatar"
    response = requests.get(f"{BASE_URL}/movies/search?query={query}&limit=5")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Search query: '{data['query']}'")
    print(f"Results found: {data['count']}")
    for movie in data['results']:
        print(f"  - {movie['title']} (ID: {movie['id']})")

def test_get_movie():
    print("\n5. Testing get specific movie...")
    movie_id = 0
    response = requests.get(f"{BASE_URL}/movie/{movie_id}")
    print(f"Status: {response.status_code}")
    movie = response.json()
    print(f"Movie: {movie['title']} (ID: {movie['id']})")

def test_recommend_post():
    print("\n6. Testing recommendations (POST)...")
    movie_title = "Avatar"
    response = requests.post(
        f"{BASE_URL}/recommend",
        json={"movie_title": movie_title}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Query movie: {data['query_movie']}")
    print(f"Recommendations:")
    for i, movie in enumerate(data['recommendations'], 1):
        print(f"  {i}. {movie['title']} (ID: {movie['id']})")

def test_recommend_get():
    print("\n7. Testing recommendations (GET by ID)...")
    movie_id = 0
    response = requests.get(f"{BASE_URL}/recommend/{movie_id}?limit=5")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Query movie: {data['query_movie']['title']}")
    print(f"Recommendations:")
    for i, movie in enumerate(data['recommendations'], 1):
        score = movie.get('similarity_score', 0)
        print(f"  {i}. {movie['title']} (Score: {score:.4f})")

def test_error_handling():
    print("\n8. Testing error handling...")
    
    # Test non-existent movie
    response = requests.post(
        f"{BASE_URL}/recommend",
        json={"movie_title": "NonExistentMovie12345"}
    )
    print(f"Non-existent movie - Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.json()['detail']}")
    
    # Test invalid movie ID
    response = requests.get(f"{BASE_URL}/movie/999999")
    print(f"Invalid movie ID - Status: {response.status_code}")
    if response.status_code != 200:
        print(f"Error: {response.json()['detail']}")

if __name__ == "__main__":
    print("=" * 60)
    print("Movie Recommender API Test Suite")
    print("=" * 60)
    print(f"Testing API at: {BASE_URL}")
    print("Make sure the API server is running!")
    print("=" * 60)
    
    try:
        test_root()
        test_health()
        test_get_movies()
        test_search_movies()
        test_get_movie()
        test_recommend_post()
        test_recommend_get()
        test_error_handling()
        
        print("\n" + "=" * 60)
        print("✓ All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to API server")
        print("Make sure the API is running: run_api.bat")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
