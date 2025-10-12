@echo off
echo ========================================
echo FIX: Remove Large Files and Push Again
echo ========================================
echo.

echo Step 1: Remove Git history...
rmdir /s /q .git

echo.
echo Step 2: Create .gitignore for large files...
echo # Large model files (too big for GitHub) > .gitignore
echo model/*.pkl >> .gitignore
echo.>> .gitignore
echo # Virtual environment >> .gitignore
echo venv/ >> .gitignore
echo __pycache__/ >> .gitignore
echo *.pyc >> .gitignore
echo .env >> .gitignore
echo .DS_Store >> .gitignore
echo.>> .gitignore
echo # Note: Run generate_model.py to create model files >> .gitignore

echo.
echo Step 3: Initialize new Git repository...
git init

echo.
echo Step 4: Add all files (excluding large .pkl files)...
git add .

echo.
echo Step 5: Create commit...
git commit -m "Initial commit: Movie Recommender System (without large model files)"

echo.
echo Step 6: Add your GitHub remote...
git remote add origin https://github.com/KkaushikK18/Movie-Recommendation.git

echo.
echo Step 7: Push to GitHub...
git branch -M main
git push -u origin main --force

echo.
echo ========================================
echo Done! Your code is now on GitHub!
echo ========================================
echo.
echo NOTE: Model files (.pkl) are NOT uploaded.
echo Users need to run: python generate_model.py
echo.
pause
