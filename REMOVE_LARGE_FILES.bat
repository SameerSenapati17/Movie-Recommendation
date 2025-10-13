@echo off
echo ========================================
echo Remove Large Files from Git History
echo ========================================
echo.
echo This will permanently remove large files from ALL commits
echo WARNING: This rewrites Git history!
echo.
pause

cd movie-recommender-system-tmdb-dataset

echo Removing similarity.pkl from Git history...
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch model/similarity.pkl" --prune-empty --tag-name-filter cat -- --all

echo.
echo Removing CSV files from Git history...
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch tmdb_5000_credits.csv tmdb_5000_movies.csv" --prune-empty --tag-name-filter cat -- --all

echo.
echo Cleaning up...
git reflog expire --expire=now --all
git gc --prune=now --aggressive

echo.
echo ========================================
echo Done! Now force push with:
echo git push origin main --force
echo ========================================
pause
