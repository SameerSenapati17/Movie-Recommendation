# movie-recommender-system-tmdb-dataset
A content based movie recommender system using cosine similarity

## Setup Instructions

### 1. Virtual Environment
A virtual environment has been created with all required dependencies.

### 2. Activate the Environment
Run the activation script:
```bash
activate.bat
```

Or manually activate:
```bash
venv\Scripts\activate
```

### 3. Run the Application
After activating the environment:
```bash
streamlit run app.py
```

Or use the quick run script:
```bash
run_app.bat
```

### 4. Dependencies Installed
- streamlit - Web framework for the app
- requests - API calls to TMDB
- pandas - Data manipulation
- numpy - Numerical operations
- scikit-learn - Machine learning (cosine similarity)

### Note
Make sure you have the `model` folder with:
- `movie_list.pkl` - Preprocessed movie data
- `similarity.pkl` - Cosine similarity matrix

These files should be generated from the Jupyter notebook (`notebook86c26b4f17.ipynb`).
