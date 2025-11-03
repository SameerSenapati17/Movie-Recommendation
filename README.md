# 🎬 CineMatch - Complete Movie Recommender System

A full-stack movie recommendation system with FastAPI backend and stunning Netflix-inspired frontend.

## 🌟 What's Included

### Backend (FastAPI)
- RESTful API with 7 endpoints
- Content-based filtering algorithm
- Cosine similarity recommendations
- 4,806 movies from TMDB dataset
- Auto-generated API documentation

### Frontend (HTML/CSS/JS)
- Netflix-inspired black & red theme
- Real-time search with autocomplete
- Smooth animations and transitions
- Fully responsive design
- Modern glassmorphism effects

## 🚀 Quick Start (2 Steps!)

### Step 1: Start the Backend
```bash
run_api.bat
```
✓ API running at `http://localhost:8000`

### Step 2: Open the Website
```bash
open_website.bat
```
Or simply double-click `index.html`

**That's it!** Start searching for movies and getting recommendations! 🎉

## 📁 Project Structure

```
movie-recommender-system-tmdb-dataset/
│
├── Backend (FastAPI)
│   ├── api.py                      # FastAPI application
│   ├── requirements-api.txt        # Backend dependencies
│   ├── run_api.bat                # Start API server
│   └── test_api.py                # API tests
│
├── Frontend (Website)
│   ├── index.html                 # Main HTML
│   ├── styles.css                 # Netflix-themed CSS
│   ├── script.js                  # JavaScript logic
│   └── open_website.bat          # Quick launcher
│
├── Models
│   ├── model/movie_list.pkl      # Movie data (4,806 movies)
│   └── model/similarity.pkl      # Similarity matrix
│
├── Documentation
│   ├── API_README.md             # API documentation
│   ├── WEBSITE_GUIDE.md          # Frontend guide
│   ├── REACT_INTEGRATION.md      # React integration
│   ├── FASTAPI_MIGRATION.md      # Migration guide
│   └── COMPLETE_PROJECT_README.md # This file
│
└── Legacy (Streamlit)
    ├── app.py                     # Original Streamlit app
    ├── app_no_posters.py         # Simple version
    └── run_app.bat               # Run Streamlit
```

## 🎯 Features

### Backend Features
✓ **7 RESTful Endpoints**
- Get all movies (paginated)
- Search movies by title
- Get specific movie details
- Get recommendations by title
- Get recommendations by ID
- Health check
- API info

✓ **Smart Algorithm**
- Content-based filtering
- Cosine similarity
- Features: genres, keywords, cast, director, overview
- Top 5 recommendations

✓ **Production Ready**
- CORS enabled
- Error handling
- Type validation (Pydantic)
- Auto documentation (Swagger/ReDoc)
- Fast performance (<100ms)

### Frontend Features
✓ **Beautiful UI**
- Netflix-inspired design
- Black & red color scheme
- Modern animations
- Glassmorphism effects
- Smooth transitions

✓ **Smart Search**
- Real-time autocomplete
- Debounced API calls
- Instant results
- Clear button

✓ **Great UX**
- Loading spinners
- Error messages
- Smooth scrolling
- Hover effects
- Responsive design

✓ **Mobile Friendly**
- Responsive grid
- Touch optimized
- Mobile-first design
- Adaptive layout

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/movies` | Get all movies (paginated) |
| GET | `/movies/search?query={q}` | Search movies |
| GET | `/movie/{id}` | Get specific movie |
| POST | `/recommend` | Get recommendations by title |
| GET | `/recommend/{id}` | Get recommendations by ID |

### Example API Calls

**Search Movies:**
```bash
curl http://localhost:8000/movies/search?query=avatar
```

**Get Recommendations:**
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{"movie_title": "Avatar"}'
```

## 🎨 Website Screenshots

### Hero Section
- Large title with gradient effect
- Subtitle with movie count
- Status indicator

### Search
- Real-time autocomplete dropdown
- Smooth animations
- Clear button

### Selected Movie
- Movie card with poster placeholder
- Title display
- "Get Recommendations" button

### Recommendations
- Grid of 5 movie cards
- Numbered rankings (1-5)
- Hover effects with lift and glow
- Staggered animations

## 🔧 Setup & Installation

### Prerequisites
- Python 3.8+
- Virtual environment (included)
- Modern web browser

### First Time Setup

1. **Install Backend Dependencies**
```bash
setup_api.bat
```

2. **Verify Models Exist**
Check that these files exist:
- `model/movie_list.pkl`
- `model/similarity.pkl`

If missing, run:
```bash
venv\Scripts\activate
python generate_model.py
```

3. **Start the API**
```bash
run_api.bat
```

4. **Open Website**
```bash
open_website.bat
```

## 🧪 Testing

### Test the API
```bash
venv\Scripts\activate
python test_api.py
```

Expected output:
```
✓ All tests completed!
```

### Test the Website
1. Open `index.html` in browser
2. Check status indicator (should be green)
3. Search for "avatar"
4. Select a movie
5. Click "Get Recommendations"
6. Verify 5 movies appear

### Test in Browser DevTools
- Open Console (F12)
- Check for errors
- Monitor Network tab
- Test responsive design

## 🎯 Usage Guide

### For End Users

1. **Search for a Movie**
   - Type movie name in search box
   - Wait for autocomplete results
   - Click on a movie from dropdown

2. **Get Recommendations**
   - Selected movie appears in card
   - Click "Get Recommendations" button
   - Wait for loading animation
   - View 5 recommended movies

3. **Explore Results**
   - Hover over movie cards
   - See rankings (1-5)
   - Note movie IDs

### For Developers

**Modify API URL:**
Edit `script.js`:
```javascript
const API_URL = 'http://localhost:8000';
```

**Change Colors:**
Edit `styles.css`:
```css
:root {
    --primary-red: #E50914;
    --bg-black: #0A0A0A;
}
```

**Add Features:**
- Check `WEBSITE_GUIDE.md` for customization
- See `API_README.md` for backend changes
- Read `REACT_INTEGRATION.md` for React version

## 🚀 Deployment

### Backend Deployment

**Heroku:**
```bash
# Create Procfile
echo "web: uvicorn api:app --host 0.0.0.0 --port $PORT" > Procfile

# Deploy
heroku create your-app-name
git push heroku main
```

**Railway/Render:**
- Connect GitHub repo
- Set start command: `uvicorn api:app --host 0.0.0.0 --port $PORT`
- Deploy

### Frontend Deployment

**Netlify:**
1. Drag and drop `index.html`, `styles.css`, `script.js`
2. Update API_URL in `script.js` to backend URL
3. Deploy

**Vercel:**
```bash
npm i -g vercel
vercel
```

**GitHub Pages:**
```bash
git checkout -b gh-pages
git push origin gh-pages
```

## 📈 Performance

### Backend
- **First request**: ~1-2s (model loading)
- **Subsequent requests**: <100ms
- **Memory usage**: ~200MB (similarity matrix)
- **Concurrent requests**: Supports multiple users

### Frontend
- **Page load**: <1s
- **Search response**: <300ms
- **Recommendation display**: <1s
- **Animations**: 60fps

## 🐛 Troubleshooting

### API Won't Start
```bash
# Check port 8000
netstat -ano | findstr :8000

# Verify models exist
dir model\*.pkl

# Regenerate models if needed
python generate_model.py
```

### Website Not Connecting
1. Verify API is running: `http://localhost:8000/health`
2. Check browser console for errors
3. Verify API_URL in `script.js`
4. Try different browser

### Search Not Working
1. Check API status indicator (should be green)
2. Open browser console (F12)
3. Test API directly: `http://localhost:8000/docs`
4. Verify network requests in DevTools

### Styling Issues
1. Clear browser cache (Ctrl+F5)
2. Check `styles.css` is loaded
3. Verify Google Fonts loading
4. Try incognito mode

## 🎓 Learning Resources

### API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Guide**: API_README.md

### Frontend Guide
- **Website Guide**: WEBSITE_GUIDE.md
- **Customization**: Edit CSS variables
- **JavaScript**: Check `script.js` comments

### React Version
- **Integration Guide**: REACT_INTEGRATION.md
- **Components**: Pre-built React components
- **API Service**: Ready-to-use API wrapper

## 🔄 Version History

### v2.0 - Full Stack Website (Current)
- ✓ FastAPI backend
- ✓ Netflix-inspired frontend
- ✓ Real-time search
- ✓ Smooth animations
- ✓ Fully responsive

### v1.0 - Streamlit App (Legacy)
- ✓ Simple web interface
- ✓ Basic recommendations
- ✓ Poster fetching

## 🎯 Future Enhancements

### Planned Features
- [ ] Movie posters from TMDB API
- [ ] User authentication
- [ ] Favorites/watchlist
- [ ] Movie details modal
- [ ] Ratings and reviews
- [ ] Genre filters
- [ ] Advanced search
- [ ] Movie trailers
- [ ] Social sharing
- [ ] Recommendation history

### Technical Improvements
- [ ] Redis caching
- [ ] Database integration
- [ ] Rate limiting
- [ ] API versioning
- [ ] WebSocket support
- [ ] Progressive Web App
- [ ] Service worker
- [ ] Offline support

## 🤝 Contributing

Want to improve CineMatch?

1. Fork the repository
2. Create feature branch
3. Make your changes
4. Test thoroughly
5. Submit pull request

## 📝 License

This project is open source and available for educational purposes.

## 🙏 Credits

- **Dataset**: TMDB 5000 Movie Dataset
- **Algorithm**: Content-based filtering with cosine similarity
- **Design**: Netflix-inspired UI
- **Font**: Inter by Rasmus Andersson
- **Framework**: FastAPI by Sebastián Ramírez

## 📞 Support

### Documentation
- API_README.md - Backend documentation
- WEBSITE_GUIDE.md - Frontend guide
- REACT_INTEGRATION.md - React version
- FASTAPI_MIGRATION.md - Migration details

### Quick Links
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Website: index.html

## 🎉 You're All Set!

Your complete movie recommender system is ready to use!

**Start the backend:**
```bash
run_api.bat
```

**Open the website:**
```bash
open_website.bat
```

**Enjoy recommending movies!** 🎬✨

---

Made with ❤️ for movie lovers everywhere
#   M o v i e - R e c o m m e n d a t i o n  
 #   M o v i e - R e c o m m e n d a t i o n  
 