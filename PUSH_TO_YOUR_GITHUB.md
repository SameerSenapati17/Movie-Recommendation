# Push to Your Own GitHub Repository

## 🎯 Quick Guide: Remove Old Git History & Push to Your Repo

### Method 1: Remove Git History & Start Fresh (Recommended)

This completely removes the old repository connection and starts fresh.

```bash
# 1. Navigate to your project folder
cd movie-recommender-system-tmdb-dataset

# 2. Remove the old Git repository
rmdir /s /q .git

# 3. Initialize a new Git repository
git init

# 4. Add all files
git add .

# 5. Create your first commit
git commit -m "Initial commit: Movie Recommender System with FastAPI & Sentiment Analysis"

# 6. Create a new repository on GitHub (via website)
# Go to: https://github.com/new
# Name it: movie-recommender-system
# Don't initialize with README (you already have files)

# 7. Add your GitHub repository as remote
git remote add origin https://github.com/YOUR_USERNAME/movie-recommender-system.git

# 8. Push to your repository
git branch -M main
git push -u origin main
```

---

### Method 2: Change Remote URL (Keep History)

If you want to keep the commit history but change the remote:

```bash
# 1. Check current remote
git remote -v

# 2. Remove old remote
git remote remove origin

# 3. Add your new remote
git remote add origin https://github.com/YOUR_USERNAME/movie-recommender-system.git

# 4. Push to your repository
git branch -M main
git push -u origin main
```

---

## 📝 Step-by-Step Instructions

### Step 1: Create New GitHub Repository

1. Go to https://github.com/new
2. Repository name: `movie-recommender-system`
3. Description: "AI-powered movie recommender with FastAPI backend, sentiment analysis, and Netflix-inspired UI"
4. Choose: Public or Private
5. **DON'T** check "Initialize with README"
6. Click "Create repository"

### Step 2: Remove Old Git Connection

Open Command Prompt in your project folder:

```bash
cd C:\Users\18kau\Desktop\movie\movie-recommender-system-tmdb-dataset
```

Remove old Git history:

```bash
rmdir /s /q .git
```

### Step 3: Initialize New Repository

```bash
git init
git add .
git commit -m "Initial commit: Complete movie recommender system

Features:
- FastAPI backend with 7+ endpoints
- Movie-based recommendations (cosine similarity)
- Preference-based recommendations (user preferences)
- Real-time sentiment analysis (TextBlob + TMDB reviews)
- Movie poster fetching from TMDB API
- Netflix-inspired responsive UI
- Dual recommendation methods
- Interactive sentiment charts (Chart.js)
- 4,806 movies from TMDB dataset"
```

### Step 4: Connect to Your GitHub

Replace `YOUR_USERNAME` with your actual GitHub username:

```bash
git remote add origin https://github.com/YOUR_USERNAME/movie-recommender-system.git
git branch -M main
git push -u origin main
```

---

## 🔐 Authentication

### If Using HTTPS:

You'll need a Personal Access Token (PAT):

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `repo` (full control)
4. Generate and copy the token
5. Use token as password when pushing

### If Using SSH:

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add to SSH agent
ssh-add ~/.ssh/id_ed25519

# Copy public key
type %USERPROFILE%\.ssh\id_ed25519.pub

# Add to GitHub: https://github.com/settings/keys
```

Then use SSH URL:
```bash
git remote add origin git@github.com:YOUR_USERNAME/movie-recommender-system.git
```

---

## 📦 What Will Be Pushed

Your repository will include:

### Backend:
- `api.py` - FastAPI application
- `generate_model.py` - Model generation
- `extract_preferences.py` - Preference extraction
- `requirements-api.txt` - Dependencies

### Frontend:
- `index.html` - Main movie search page
- `onboarding.html` - Preference-based page
- `styles.css` - Netflix-themed CSS
- `script.js` - Main JavaScript
- `onboarding-script.js` - Onboarding logic

### Models:
- `model/movie_list.pkl` - Processed movies
- `model/similarity.pkl` - Similarity matrix
- `model/preferences.json` - Available preferences

### Documentation:
- `README.md` - Project overview
- `API_README.md` - API documentation
- `SENTIMENT_ANALYSIS_GUIDE.md` - Sentiment feature guide
- `DUAL_RECOMMENDATION_GUIDE.md` - Dual system guide
- And many more guides!

### Scripts:
- `run_api.bat` - Start API
- `setup_api.bat` - Install dependencies
- `setup_sentiment.bat` - Setup sentiment analysis
- `install_aiohttp.bat` - Install aiohttp

---

## ⚠️ Important Notes

### Large Files:

GitHub has a 100MB file size limit. Check your model files:

```bash
dir model /s
```

If `similarity.pkl` is > 100MB, you have options:

**Option 1: Use Git LFS (Large File Storage)**
```bash
git lfs install
git lfs track "*.pkl"
git add .gitattributes
git add model/*.pkl
git commit -m "Add large model files with LFS"
git push
```

**Option 2: Add to .gitignore**
```bash
echo model/*.pkl >> .gitignore
echo # Run generate_model.py to create these files >> .gitignore
git add .gitignore
git commit -m "Ignore large model files"
```

Then add instructions in README for users to generate models.

### Sensitive Data:

Make sure to check for:
- ❌ API keys (already in code, but consider moving to .env)
- ❌ Personal information
- ❌ Passwords or tokens

---

## 🎨 Customize Your Repository

### Update README.md:

Add your name and information:

```markdown
# Movie Recommender System

Built by: [Your Name]
GitHub: [@your_username](https://github.com/your_username)

## Features
- AI-powered movie recommendations
- Sentiment analysis of reviews
- Netflix-inspired UI
- FastAPI backend
- 4,806 movies

## Quick Start
...
```

### Add a .gitignore:

```bash
# Create .gitignore
echo venv/ > .gitignore
echo __pycache__/ >> .gitignore
echo *.pyc >> .gitignore
echo .env >> .gitignore
echo .DS_Store >> .gitignore

git add .gitignore
git commit -m "Add .gitignore"
git push
```

---

## 🚀 After Pushing

### Add Topics (Tags):

On your GitHub repository page, click "Add topics":
- `movie-recommender`
- `fastapi`
- `machine-learning`
- `sentiment-analysis`
- `python`
- `react`
- `tmdb-api`
- `recommendation-system`
- `content-based-filtering`

### Add Description:

"AI-powered movie recommendation system with sentiment analysis, FastAPI backend, and Netflix-inspired UI"

### Enable GitHub Pages (Optional):

If you want to host the frontend:
1. Go to Settings → Pages
2. Source: Deploy from branch
3. Branch: main, folder: / (root)
4. Save

---

## 📊 Repository Structure

```
movie-recommender-system/
├── .git/                    # Git repository
├── .gitignore              # Ignored files
├── model/                  # Model files
│   ├── movie_list.pkl
│   ├── similarity.pkl
│   └── preferences.json
├── venv/                   # Virtual environment (ignored)
├── api.py                  # FastAPI backend
├── index.html              # Main frontend
├── onboarding.html         # Preference form
├── styles.css              # Styling
├── script.js               # JavaScript
├── requirements-api.txt    # Dependencies
├── README.md               # Documentation
└── ... (other files)
```

---

## ✅ Verification

After pushing, verify:

1. **Check GitHub**: Visit your repository URL
2. **Clone test**: Try cloning in a different folder
   ```bash
   git clone https://github.com/YOUR_USERNAME/movie-recommender-system.git
   ```
3. **Check files**: Make sure all files are there
4. **Test setup**: Follow your own README to set up

---

## 🎉 You're Done!

Your movie recommender system is now on your GitHub!

Share it:
- Add to your portfolio
- Share on LinkedIn
- Tweet about it
- Add to your resume

---

## 🆘 Troubleshooting

### Error: "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/movie-recommender-system.git
```

### Error: "failed to push some refs"
```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Error: "file too large"
```bash
# Use Git LFS or add to .gitignore
git lfs install
git lfs track "*.pkl"
git add .gitattributes
git commit -m "Track large files with LFS"
git push
```

### Error: "authentication failed"
- Use Personal Access Token instead of password
- Or set up SSH keys

---

## 📚 Resources

- Git Documentation: https://git-scm.com/doc
- GitHub Guides: https://guides.github.com/
- Git LFS: https://git-lfs.github.com/
- SSH Keys: https://docs.github.com/en/authentication

---

**Good luck with your repository!** 🎬✨
