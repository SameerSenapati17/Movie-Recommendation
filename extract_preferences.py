"""
Extract all unique genres, actors, directors, and keywords from the dataset
for user preference selection
"""
import pandas as pd
import ast
import json
from collections import Counter

print("Loading datasets...")
movies = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

# Merge datasets
movies = movies.merge(credits, on='title')

print(f"Total movies: {len(movies)}")

# Extract unique values
def extract_names(column, key='name', limit=None):
    """Extract unique names from JSON column"""
    all_items = []
    for item in movies[column].dropna():
        try:
            parsed = ast.literal_eval(item)
            if limit:
                parsed = parsed[:limit]
            for entry in parsed:
                if key in entry:
                    all_items.append(entry[key])
        except:
            pass
    return Counter(all_items)

print("\nExtracting genres...")
genres = extract_names('genres')
print(f"Found {len(genres)} unique genres")

print("\nExtracting keywords...")
keywords = extract_names('keywords')
print(f"Found {len(keywords)} unique keywords")

print("\nExtracting actors (top 10 from each movie)...")
actors = extract_names('cast', limit=10)
print(f"Found {len(actors)} unique actors")

print("\nExtracting directors...")
directors = []
for crew in movies['crew'].dropna():
    try:
        parsed = ast.literal_eval(crew)
        for person in parsed:
            if person.get('job') == 'Director':
                directors.append(person['name'])
    except:
        pass
directors = Counter(directors)
print(f"Found {len(directors)} unique directors")

# Get top items
preferences = {
    'genres': [{'name': name, 'count': count} for name, count in genres.most_common()],
    'keywords': [{'name': name, 'count': count} for name, count in keywords.most_common(100)],  # Top 100 keywords
    'actors': [{'name': name, 'count': count} for name, count in actors.most_common(200)],  # Top 200 actors
    'directors': [{'name': name, 'count': count} for name, count in directors.most_common(100)]  # Top 100 directors
}

# Extract additional attributes
print("\nExtracting additional attributes...")

# Languages
languages = []
for lang in movies['spoken_languages'].dropna():
    try:
        parsed = ast.literal_eval(lang)
        for entry in parsed:
            if 'name' in entry:
                languages.append(entry['name'])
    except:
        pass
languages = Counter(languages)

# Production companies
companies = extract_names('production_companies')

preferences['languages'] = [{'name': name, 'count': count} for name, count in languages.most_common(50)]
preferences['production_companies'] = [{'name': name, 'count': count} for name, count in companies.most_common(50)]

# Get year range
movies['year'] = pd.to_datetime(movies['release_date'], errors='coerce').dt.year
year_min = int(movies['year'].min())
year_max = int(movies['year'].max())
preferences['year_range'] = {'min': year_min, 'max': year_max}

# Get rating range
preferences['rating_range'] = {
    'min': float(movies['vote_average'].min()),
    'max': float(movies['vote_average'].max())
}

# Save to JSON
print("\nSaving preferences to JSON...")
with open('model/preferences.json', 'w', encoding='utf-8') as f:
    json.dump(preferences, f, indent=2, ensure_ascii=False)

print("\n✓ Preferences extracted successfully!")
print(f"\nSummary:")
print(f"  - Genres: {len(preferences['genres'])}")
print(f"  - Keywords: {len(preferences['keywords'])}")
print(f"  - Actors: {len(preferences['actors'])}")
print(f"  - Directors: {len(preferences['directors'])}")
print(f"  - Languages: {len(preferences['languages'])}")
print(f"  - Production Companies: {len(preferences['production_companies'])}")
print(f"  - Year Range: {year_min} - {year_max}")
print(f"  - Rating Range: {preferences['rating_range']['min']:.1f} - {preferences['rating_range']['max']:.1f}")

print("\nTop 10 Genres:")
for genre in preferences['genres'][:10]:
    print(f"  - {genre['name']}: {genre['count']} movies")

print("\nTop 10 Actors:")
for actor in preferences['actors'][:10]:
    print(f"  - {actor['name']}: {actor['count']} movies")

print("\nTop 10 Directors:")
for director in preferences['directors'][:10]:
    print(f"  - {director['name']}: {director['count']} movies")

print("\nFile saved: model/preferences.json")
