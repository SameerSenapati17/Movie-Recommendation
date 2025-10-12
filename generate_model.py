import pandas as pd
import numpy as np
import pickle
import ast
import os
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

print("Loading datasets...")
movies = pd.read_csv('tmdb_5000_movies.csv')
credits = pd.read_csv('tmdb_5000_credits.csv')

print(f"Movies shape: {movies.shape}")
print(f"Credits shape: {credits.shape}")

# Merge datasets
print("Merging datasets...")
movies = movies.merge(credits, on='title')

# Select relevant columns
movies = movies[['movie_id', 'title', 'overview', 'genres', 'keywords', 'cast', 'crew']]

print(f"Merged dataset shape: {movies.shape}")

# Drop null values
print("Cleaning data...")
movies.dropna(inplace=True)

print(f"After dropping nulls: {movies.shape}")

# Helper function to convert JSON strings to lists
def convert(text):
    L = []
    for i in ast.literal_eval(text):
        L.append(i['name'])
    return L

# Convert genres and keywords
print("Processing genres and keywords...")
movies['genres'] = movies['genres'].apply(convert)
movies['keywords'] = movies['keywords'].apply(convert)

# Function to get top 3 cast members
def convert_cast(text):
    L = []
    counter = 0
    for i in ast.literal_eval(text):
        if counter < 3:
            L.append(i['name'])
        counter += 1
    return L

print("Processing cast...")
movies['cast'] = movies['cast'].apply(convert_cast)

# Function to get director
def fetch_director(text):
    L = []
    for i in ast.literal_eval(text):
        if i['job'] == 'Director':
            L.append(i['name'])
    return L

print("Processing crew (director)...")
movies['crew'] = movies['crew'].apply(fetch_director)

# Convert overview to list of words
print("Processing overview...")
movies['overview'] = movies['overview'].apply(lambda x: x.split())

# Remove spaces from names
def collapse(L):
    L1 = []
    for i in L:
        L1.append(i.replace(" ", ""))
    return L1

print("Removing spaces from names...")
movies['cast'] = movies['cast'].apply(collapse)
movies['crew'] = movies['crew'].apply(collapse)
movies['genres'] = movies['genres'].apply(collapse)
movies['keywords'] = movies['keywords'].apply(collapse)

# Create tags column
print("Creating tags...")
movies['tags'] = movies['overview'] + movies['genres'] + movies['keywords'] + movies['cast'] + movies['crew']

# Create new dataframe
new = movies[['movie_id', 'title', 'tags']]

# Convert tags list to string
new['tags'] = new['tags'].apply(lambda x: " ".join(x))

# Convert to lowercase
new['tags'] = new['tags'].apply(lambda x: x.lower())

print("Vectorizing text...")
cv = CountVectorizer(max_features=5000, stop_words='english')
vector = cv.fit_transform(new['tags']).toarray()

print(f"Vector shape: {vector.shape}")

# Calculate cosine similarity
print("Calculating cosine similarity...")
similarity = cosine_similarity(vector)

print(f"Similarity matrix shape: {similarity.shape}")

# Create model directory
print("Creating model directory...")
os.makedirs('model', exist_ok=True)

# Save the processed data and similarity matrix
print("Saving model files...")
pickle.dump(new, open('model/movie_list.pkl', 'wb'))
pickle.dump(similarity, open('model/similarity.pkl', 'wb'))

print("\n✓ Model files generated successfully!")
print("  - model/movie_list.pkl")
print("  - model/similarity.pkl")
print("\nYou can now run the Streamlit app with: streamlit run app.py")
