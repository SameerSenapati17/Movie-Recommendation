// API Configuration
const API_URL = 'http://localhost:8000';

// State Management
let selectedMovie = null;
let searchTimeout = null;

// DOM Elements
const elements = {
    apiStatus: document.getElementById('apiStatus'),
    searchInput: document.getElementById('searchInput'),
    clearSearch: document.getElementById('clearSearch'),
    searchResults: document.getElementById('searchResults'),
    selectedSection: document.getElementById('selectedSection'),
    selectedMovieTitle: document.getElementById('selectedMovieTitle'),
    getRecommendationsBtn: document.getElementById('getRecommendationsBtn'),
    loadingSection: document.getElementById('loadingSection'),
    recommendationsSection: document.getElementById('recommendationsSection'),
    recommendationsGrid: document.getElementById('recommendationsGrid'),
    errorToast: document.getElementById('errorToast'),
    errorMessage: document.getElementById('errorMessage')
};

// Initialize App
async function init() {
    await checkAPIConnection();
    setupEventListeners();
}

// Check API Connection
async function checkAPIConnection() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        
        if (data.models_loaded) {
            updateAPIStatus('connected', 'Connected');
            elements.searchInput.disabled = false;
        } else {
            throw new Error('Models not loaded');
        }
    } catch (error) {
        updateAPIStatus('error', 'Connection Failed');
        showError('Unable to connect to API. Make sure the backend is running.');
        elements.searchInput.disabled = true;
    }
}

// Update API Status Indicator
function updateAPIStatus(status, text) {
    elements.apiStatus.className = `status-indicator ${status}`;
    elements.apiStatus.querySelector('.status-text').textContent = text;
}

// Setup Event Listeners
function setupEventListeners() {
    // Search Input
    elements.searchInput.addEventListener('input', handleSearchInput);
    
    // Clear Search
    elements.clearSearch.addEventListener('click', clearSearch);
    
    // Get Recommendations Button
    elements.getRecommendationsBtn.addEventListener('click', getRecommendations);
    
    // Close search results when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.search-container')) {
            hideSearchResults();
        }
    });
}

// Handle Search Input
function handleSearchInput(e) {
    const query = e.target.value.trim();
    
    // Show/hide clear button
    if (query) {
        elements.clearSearch.classList.remove('hidden');
    } else {
        elements.clearSearch.classList.add('hidden');
        hideSearchResults();
        return;
    }
    
    // Debounce search
    clearTimeout(searchTimeout);
    
    if (query.length < 2) {
        hideSearchResults();
        return;
    }
    
    searchTimeout = setTimeout(() => searchMovies(query), 300);
}

// Search Movies
async function searchMovies(query) {
    try {
        const response = await fetch(
            `${API_URL}/movies/search?query=${encodeURIComponent(query)}&limit=10`
        );
        
        if (!response.ok) throw new Error('Search failed');
        
        const data = await response.json();
        displaySearchResults(data.results);
    } catch (error) {
        console.error('Search error:', error);
        showError('Failed to search movies');
    }
}

// Display Search Results
function displaySearchResults(results) {
    if (results.length === 0) {
        elements.searchResults.innerHTML = `
            <div class="search-no-results">
                <p>No movies found</p>
            </div>
        `;
        elements.searchResults.classList.remove('hidden');
        return;
    }
    
    elements.searchResults.innerHTML = results.map(movie => `
        <div class="search-result-item" onclick="selectMovie(${movie.id}, '${escapeHtml(movie.title)}')">
            ${escapeHtml(movie.title)}
        </div>
    `).join('');
    
    elements.searchResults.classList.remove('hidden');
}

// Hide Search Results
function hideSearchResults() {
    elements.searchResults.classList.add('hidden');
}

// Clear Search
function clearSearch() {
    elements.searchInput.value = '';
    elements.clearSearch.classList.add('hidden');
    hideSearchResults();
}

// Select Movie
function selectMovie(id, title) {
    selectedMovie = { id, title };
    
    // Update UI
    elements.selectedMovieTitle.textContent = title;
    elements.searchInput.value = title;
    
    // Show selected section
    elements.selectedSection.classList.remove('hidden');
    
    // Hide search results and recommendations
    hideSearchResults();
    elements.recommendationsSection.classList.add('hidden');
    
    // Smooth scroll to selected movie
    elements.selectedSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// Get Recommendations
async function getRecommendations() {
    if (!selectedMovie) return;
    
    // Show loading
    elements.loadingSection.classList.remove('hidden');
    elements.recommendationsSection.classList.add('hidden');
    elements.getRecommendationsBtn.disabled = true;
    
    // Scroll to loading section
    elements.loadingSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
    
    try {
        const response = await fetch(`${API_URL}/recommend`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ movie_title: selectedMovie.title })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to get recommendations');
        }
        
        const data = await response.json();
        
        // Small delay for better UX
        await new Promise(resolve => setTimeout(resolve, 800));
        
        // Display featured movie (the one user searched for) and recommendations
        displayFeaturedMovie(selectedMovie);
        displayRecommendations(data.recommendations);
    } catch (error) {
        console.error('Recommendation error:', error);
        showError(error.message);
        elements.loadingSection.classList.add('hidden');
    } finally {
        elements.getRecommendationsBtn.disabled = false;
    }
}

// Display Featured Movie (the searched movie)
async function displayFeaturedMovie(movie) {
    const featuredSection = document.getElementById('featuredMovieSection');
    const featuredCard = document.getElementById('featuredMovieCard');
    
    if (!featuredSection || !featuredCard) {
        // Elements don't exist, create them
        const recommendationsSection = elements.recommendationsSection;
        const newSection = document.createElement('section');
        newSection.id = 'featuredMovieSection';
        newSection.className = 'featured-movie-section';
        newSection.innerHTML = `
            <div class="container">
                <div class="section-header">
                    <h2 class="section-title">Your Selected Movie</h2>
                    <p class="section-subtitle">The movie you searched for</p>
                </div>
                <div id="featuredMovieCard" class="featured-movie-container"></div>
            </div>
        `;
        recommendationsSection.parentNode.insertBefore(newSection, recommendationsSection);
    }
    
    // Fetch movie details including poster
    let movieDetails = { ...movie };
    
    // Try to get full movie details with poster from the API
    try {
        // First, search to get the exact match with movie_id
        const searchResponse = await fetch(`${API_URL}/movies/search?query=${encodeURIComponent(movie.title)}&limit=5`);
        if (searchResponse.ok) {
            const searchData = await searchResponse.json();
            if (searchData.results && searchData.results.length > 0) {
                // Find exact match or use first result
                const exactMatch = searchData.results.find(m => m.title.toLowerCase() === movie.title.toLowerCase());
                const matchedMovie = exactMatch || searchData.results[0];
                
                // Now get the full movie details with poster
                if (matchedMovie.id !== undefined) {
                    try {
                        const movieResponse = await fetch(`${API_URL}/movie/${matchedMovie.id}`);
                        if (movieResponse.ok) {
                            const fullMovieData = await movieResponse.json();
                            movieDetails = { ...matchedMovie, ...fullMovieData };
                            
                            // If still no poster_url, try to fetch it directly from TMDB
                            if (!movieDetails.poster_url && movieDetails.movie_id) {
                                const tmdbResponse = await fetch(`https://api.themoviedb.org/3/movie/${movieDetails.movie_id}?api_key=5fd684aa7ffec0db4567c813532b6f3e`);
                                if (tmdbResponse.ok) {
                                    const tmdbData = await tmdbResponse.json();
                                    if (tmdbData.poster_path) {
                                        movieDetails.poster_url = `https://image.tmdb.org/t/p/w500${tmdbData.poster_path}`;
                                    }
                                }
                            }
                        }
                    } catch (err) {
                        console.error('Error fetching full movie details:', err);
                    }
                }
            }
        }
    } catch (error) {
        console.error('Error fetching movie details:', error);
    }
    
    console.log('Featured movie details:', movieDetails);
    
    const featuredCardElement = document.getElementById('featuredMovieCard');
    featuredCardElement.innerHTML = `
        <div class="featured-movie-card">
            <div class="movie-poster featured-poster">
                ${movieDetails.poster_url ? `
                    <img src="${movieDetails.poster_url}" alt="${escapeHtml(movieDetails.title)}" class="poster-image" 
                         onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                    <div class="poster-placeholder" style="display: none;">
                        <svg width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <rect x="2" y="2" width="20" height="20" rx="2.18" ry="2.18"></rect>
                            <line x1="7" y1="2" x2="7" y2="22"></line>
                            <line x1="17" y1="2" x2="17" y2="22"></line>
                            <line x1="2" y1="12" x2="22" y2="12"></line>
                            <line x1="2" y1="7" x2="7" y2="7"></line>
                            <line x1="2" y1="17" x2="7" y2="17"></line>
                            <line x1="17" y1="17" x2="22" y2="17"></line>
                            <line x1="17" y1="7" x2="22" y2="7"></line>
                        </svg>
                    </div>
                ` : `
                    <div class="poster-placeholder">
                        <svg width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <rect x="2" y="2" width="20" height="20" rx="2.18" ry="2.18"></rect>
                            <line x1="7" y1="2" x2="7" y2="22"></line>
                            <line x1="17" y1="2" x2="17" y2="22"></line>
                            <line x1="2" y1="12" x2="22" y2="12"></line>
                            <line x1="2" y1="7" x2="7" y2="7"></line>
                            <line x1="2" y1="17" x2="7" y2="17"></line>
                            <line x1="17" y1="17" x2="22" y2="17"></line>
                            <line x1="17" y1="7" x2="22" y2="7"></line>
                        </svg>
                    </div>
                `}
            </div>
            <div class="featured-movie-info">
                <div class="featured-badge">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                    </svg>
                    Your Selection
                </div>
                <h2 class="featured-movie-title">${escapeHtml(movieDetails.title)}</h2>
                ${movieDetails.movie_id ? `
                    <div class="featured-movie-actions">
                        <button class="btn-primary" onclick="analyzeSentiment(${movieDetails.movie_id}, '${escapeHtml(movieDetails.title)}')">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"></circle>
                                <path d="M8 14s1.5 2 4 2 4-2 4-2"></path>
                                <line x1="9" y1="9" x2="9.01" y2="9"></line>
                                <line x1="15" y1="9" x2="15.01" y2="9"></line>
                            </svg>
                            Analyze Reviews
                        </button>
                    </div>
                ` : ''}
            </div>
        </div>
    `;
    
    document.getElementById('featuredMovieSection').classList.remove('hidden');
}

// Display Recommendations
function displayRecommendations(recommendations) {
    // Hide loading
    elements.loadingSection.classList.add('hidden');
    
    // Generate movie cards
    elements.recommendationsGrid.innerHTML = recommendations.map((movie, index) => `
        <div class="movie-card" style="animation-delay: ${index * 0.1}s">
            <div class="movie-poster">
                <div class="movie-rank">${index + 1}</div>
                ${movie.poster_url ? `
                    <img src="${movie.poster_url}" alt="${escapeHtml(movie.title)}" class="poster-image" 
                         onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                    <div class="poster-placeholder" style="display: none;">
                        <svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <rect x="2" y="2" width="20" height="20" rx="2.18" ry="2.18"></rect>
                            <line x1="7" y1="2" x2="7" y2="22"></line>
                            <line x1="17" y1="2" x2="17" y2="22"></line>
                            <line x1="2" y1="12" x2="22" y2="12"></line>
                            <line x1="2" y1="7" x2="7" y2="7"></line>
                            <line x1="2" y1="17" x2="7" y2="17"></line>
                            <line x1="17" y1="17" x2="22" y2="17"></line>
                            <line x1="17" y1="7" x2="22" y2="7"></line>
                        </svg>
                    </div>
                ` : `
                    <div class="poster-placeholder">
                        <svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                            <rect x="2" y="2" width="20" height="20" rx="2.18" ry="2.18"></rect>
                            <line x1="7" y1="2" x2="7" y2="22"></line>
                            <line x1="17" y1="2" x2="17" y2="22"></line>
                            <line x1="2" y1="12" x2="22" y2="12"></line>
                            <line x1="2" y1="7" x2="7" y2="7"></line>
                            <line x1="2" y1="17" x2="7" y2="17"></line>
                            <line x1="17" y1="17" x2="22" y2="17"></line>
                            <line x1="17" y1="7" x2="22" y2="7"></line>
                        </svg>
                    </div>
                `}
            </div>
            <div class="movie-info">
                <h3 class="movie-title">${escapeHtml(movie.title)}</h3>
                <div class="movie-meta">
                    ${movie.movie_id ? `<span class="movie-id">ID: ${movie.movie_id}</span>` : ''}
                </div>
            </div>
            ${movie.movie_id ? `
                <div class="movie-card-actions">
                    <button class="btn-sentiment" onclick="analyzeSentiment(${movie.movie_id}, '${escapeHtml(movie.title)}')">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="12" cy="12" r="10"></circle>
                            <path d="M8 14s1.5 2 4 2 4-2 4-2"></path>
                            <line x1="9" y1="9" x2="9.01" y2="9"></line>
                            <line x1="15" y1="9" x2="15.01" y2="9"></line>
                        </svg>
                        Analyze Reviews
                    </button>
                </div>
            ` : ''}
        </div>
    `).join('');
    
    // Show recommendations section
    elements.recommendationsSection.classList.remove('hidden');
    
    // Scroll to recommendations
    setTimeout(() => {
        elements.recommendationsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
}

// Sentiment Analysis Functions
let sentimentChart = null;

async function analyzeSentiment(movieId, movieTitle) {
    // Show modal
    const modal = document.getElementById('sentimentModal');
    const loading = document.getElementById('sentimentLoading');
    const results = document.getElementById('sentimentResults');
    const titleElement = document.getElementById('sentimentMovieTitle');
    
    modal.classList.remove('hidden');
    loading.classList.remove('hidden');
    results.classList.add('hidden');
    titleElement.textContent = `${movieTitle} - Reviews & Sentiment`;
    
    try {
        const response = await fetch(`${API_URL}/analyze-sentiment`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ movie_id: movieId })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            const errorMessage = errorData.detail || 'Failed to analyze sentiment';
            
            if (response.status === 503) {
                throw new Error('Sentiment analysis service unavailable. Please run setup_sentiment.bat');
            } else if (response.status === 404) {
                throw new Error('No reviews available for this movie on TMDB');
            } else {
                throw new Error(errorMessage);
            }
        }
        
        const data = await response.json();
        displaySentimentResults(data);
    } catch (error) {
        console.error('Sentiment analysis error:', error);
        showError(error.message || 'Failed to analyze reviews. Please try again.');
        closeSentimentModal();
    }
}

function displaySentimentResults(data) {
    const loading = document.getElementById('sentimentLoading');
    const results = document.getElementById('sentimentResults');
    
    loading.classList.add('hidden');
    results.classList.remove('hidden');
    
    // Update overall sentiment
    const emoji = document.getElementById('sentimentEmoji');
    const label = document.getElementById('sentimentLabel');
    const reviewCount = document.getElementById('reviewCount');
    
    const sentimentEmojis = {
        'Positive': '😊',
        'Negative': '😞',
        'Neutral': '😐'
    };
    
    emoji.textContent = sentimentEmojis[data.overall_sentiment] || '😐';
    label.textContent = data.overall_sentiment;
    label.className = `sentiment-label ${data.overall_sentiment.toLowerCase()}`;
    reviewCount.textContent = `${data.reviews_analyzed} of ${data.total_reviews} reviews analyzed`;
    
    // Update sentiment scores
    const polarityBar = document.getElementById('polarityBar');
    const polarityValue = document.getElementById('polarityValue');
    const subjectivityBar = document.getElementById('subjectivityBar');
    const subjectivityValue = document.getElementById('subjectivityValue');
    
    const polarityPercent = ((data.average_polarity + 1) * 50).toFixed(1);
    const subjectivityPercent = (data.average_subjectivity * 100).toFixed(1);
    
    setTimeout(() => {
        polarityBar.style.width = `${polarityPercent}%`;
        subjectivityBar.style.width = `${subjectivityPercent}%`;
    }, 100);
    
    polarityValue.textContent = `${polarityPercent}%`;
    subjectivityValue.textContent = `${subjectivityPercent}%`;
    
    // Create sentiment distribution chart
    createSentimentChart(data.sentiment_distribution);
    
    // Display individual reviews
    const reviewsList = document.getElementById('reviewsList');
    reviewsList.innerHTML = data.reviews.map((review, index) => `
        <div class="review-card ${review.sentiment_label.toLowerCase()}" style="animation-delay: ${index * 0.1}s">
            <div class="review-header">
                <span class="review-author">${escapeHtml(review.author)}</span>
                <span class="review-sentiment ${review.sentiment_label.toLowerCase()}">
                    ${sentimentEmojis[review.sentiment_label]} ${review.sentiment_label}
                </span>
            </div>
            <div class="review-content">${escapeHtml(review.content)}</div>
            <div class="review-score">
                Sentiment Score: ${review.sentiment_score.toFixed(1)}% | 
                Polarity: ${review.polarity.toFixed(2)} | 
                Subjectivity: ${review.subjectivity.toFixed(2)}
            </div>
        </div>
    `).join('');
}

function createSentimentChart(distribution) {
    const ctx = document.getElementById('sentimentChart');
    
    // Destroy existing chart if it exists
    if (sentimentChart) {
        sentimentChart.destroy();
    }
    
    sentimentChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Positive', 'Neutral', 'Negative'],
            datasets: [{
                data: [
                    distribution.Positive,
                    distribution.Neutral,
                    distribution.Negative
                ],
                backgroundColor: [
                    '#46D369',
                    '#FFA500',
                    '#E50914'
                ],
                borderColor: '#1A1A1A',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#FFFFFF',
                        font: {
                            size: 14,
                            weight: '600'
                        },
                        padding: 20
                    }
                },
                tooltip: {
                    backgroundColor: '#0A0A0A',
                    titleColor: '#FFFFFF',
                    bodyColor: '#B3B3B3',
                    borderColor: '#2A2A2A',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: true
                }
            }
        }
    });
}

function closeSentimentModal() {
    const modal = document.getElementById('sentimentModal');
    modal.classList.add('hidden');
    
    // Destroy chart when closing
    if (sentimentChart) {
        sentimentChart.destroy();
        sentimentChart = null;
    }
}

// Make functions available globally
window.analyzeSentiment = analyzeSentiment;
window.closeSentimentModal = closeSentimentModal;

// Show Error Toast
function showError(message) {
    elements.errorMessage.textContent = message;
    elements.errorToast.classList.remove('hidden');
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        elements.errorToast.classList.add('hidden');
    }, 5000);
}

// Utility: Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Make selectMovie available globally
window.selectMovie = selectMovie;

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
