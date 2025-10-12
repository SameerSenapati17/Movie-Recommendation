// API Configuration
const API_URL = 'http://localhost:8000';

// State
let currentStep = 1;
const totalSteps = 4;
let preferences = {
    genres: [],
    actors: [],
    directors: [],
    keywords: [],
    minYear: null,
    maxYear: null,
    minRating: null
};

let allPreferences = null;
let filteredActors = [];
let filteredDirectors = [];

// DOM Elements
const elements = {
    progressFill: document.getElementById('progressFill'),
    prevBtn: document.getElementById('prevBtn'),
    nextBtn: document.getElementById('nextBtn'),
    submitBtn: document.getElementById('submitBtn'),
    selectedCount: document.getElementById('selectedCount'),
    genresGrid: document.getElementById('genresGrid'),
    actorsGrid: document.getElementById('actorsGrid'),
    directorsGrid: document.getElementById('directorsGrid'),
    actorSearch: document.getElementById('actorSearch'),
    directorSearch: document.getElementById('directorSearch'),
    minYear: document.getElementById('minYear'),
    maxYear: document.getElementById('maxYear'),
    minRating: document.getElementById('minRating'),
    ratingValue: document.getElementById('ratingValue'),
    loadingSection: document.getElementById('loadingSection'),
    resultsSection: document.getElementById('resultsSection'),
    resultsGrid: document.getElementById('resultsGrid'),
    matchCount: document.getElementById('matchCount'),
    errorToast: document.getElementById('errorToast'),
    errorMessage: document.getElementById('errorMessage')
};

// Initialize
async function init() {
    await loadPreferences();
    setupEventListeners();
    updateProgress();
}

// Load available preferences from API
async function loadPreferences() {
    try {
        const response = await fetch(`${API_URL}/preferences`);
        if (!response.ok) throw new Error('Failed to load preferences');
        
        allPreferences = await response.json();
        
        // Populate grids
        populateGenres();
        populateActors();
        populateDirectors();
        
        // Set year range
        elements.minYear.min = allPreferences.year_range.min;
        elements.minYear.max = allPreferences.year_range.max;
        elements.maxYear.min = allPreferences.year_range.min;
        elements.maxYear.max = allPreferences.year_range.max;
        elements.minYear.placeholder = allPreferences.year_range.min;
        elements.maxYear.placeholder = allPreferences.year_range.max;
        
    } catch (error) {
        console.error('Error loading preferences:', error);
        showError('Failed to load preferences. Please refresh the page.');
    }
}

// Populate genres grid
function populateGenres() {
    elements.genresGrid.innerHTML = allPreferences.genres.map(genre => {
        const genreName = genre.name.replace(/'/g, "\\'");
        return `
            <div class="selection-item" data-value="${escapeHtml(genre.name)}" onclick="toggleSelection('genres', '${genreName}', this)">
                <span>${escapeHtml(genre.name)}</span>
                <span class="selection-item-count">${genre.count} movies</span>
            </div>
        `;
    }).join('');
}

// Populate actors grid
function populateActors() {
    filteredActors = allPreferences.actors;
    renderActors();
}

function renderActors(searchTerm = '') {
    const actors = searchTerm 
        ? filteredActors.filter(a => a.name.toLowerCase().includes(searchTerm.toLowerCase()))
        : filteredActors.slice(0, 50); // Show top 50 initially
    
    elements.actorsGrid.innerHTML = actors.map(actor => `
        <div class="selection-item" data-value="${actor.name}" onclick="toggleSelection('actors', '${escapeHtml(actor.name)}', this)">
            <span>${escapeHtml(actor.name)}</span>
            <span class="selection-item-count">${actor.count} movies</span>
        </div>
    `).join('');
}

// Populate directors grid
function populateDirectors() {
    filteredDirectors = allPreferences.directors;
    renderDirectors();
}

function renderDirectors(searchTerm = '') {
    const directors = searchTerm 
        ? filteredDirectors.filter(d => d.name.toLowerCase().includes(searchTerm.toLowerCase()))
        : filteredDirectors.slice(0, 50); // Show top 50 initially
    
    elements.directorsGrid.innerHTML = directors.map(director => `
        <div class="selection-item" data-value="${director.name}" onclick="toggleSelection('directors', '${escapeHtml(director.name)}', this)">
            <span>${escapeHtml(director.name)}</span>
            <span class="selection-item-count">${director.count} movies</span>
        </div>
    `).join('');
}

// Toggle selection
function toggleSelection(category, value, element) {
    // Ensure category exists
    if (!preferences[category]) {
        preferences[category] = [];
    }
    
    const index = preferences[category].indexOf(value);
    
    if (index > -1) {
        // Remove from selection
        preferences[category].splice(index, 1);
        element.classList.remove('selected');
        console.log(`Removed ${value} from ${category}. Total: ${preferences[category].length}`);
    } else {
        // Add to selection
        preferences[category].push(value);
        element.classList.add('selected');
        console.log(`Added ${value} to ${category}. Total: ${preferences[category].length}`);
    }
    
    updateSelectedCount();
    
    // Debug: Show current selections
    console.log('Current preferences:', preferences);
}

// Setup event listeners
function setupEventListeners() {
    // Prevent form submission
    document.getElementById('preferenceForm').addEventListener('submit', (e) => {
        e.preventDefault();
        submitPreferences(e);
    });
    
    // Navigation buttons
    elements.prevBtn.addEventListener('click', previousStep);
    elements.nextBtn.addEventListener('click', nextStep);
    elements.submitBtn.addEventListener('click', (e) => {
        e.preventDefault();
        submitPreferences(e);
    });
    
    // Search inputs
    elements.actorSearch.addEventListener('input', (e) => {
        renderActors(e.target.value);
    });
    
    elements.directorSearch.addEventListener('input', (e) => {
        renderDirectors(e.target.value);
    });
    
    // Rating slider
    elements.minRating.addEventListener('input', (e) => {
        elements.ratingValue.textContent = parseFloat(e.target.value).toFixed(1);
    });
    
    // Year inputs
    elements.minYear.addEventListener('change', (e) => {
        preferences.minYear = e.target.value ? parseInt(e.target.value) : null;
    });
    
    elements.maxYear.addEventListener('change', (e) => {
        preferences.maxYear = e.target.value ? parseInt(e.target.value) : null;
    });
}

// Navigation
function nextStep() {
    // Validate current step
    if (currentStep === 1 && preferences.genres.length === 0) {
        showError('Please select at least one genre');
        return;
    }
    
    if (currentStep < totalSteps) {
        currentStep++;
        showStep(currentStep);
        updateProgress();
        updateButtons();
    }
}

function previousStep() {
    if (currentStep > 1) {
        currentStep--;
        showStep(currentStep);
        updateProgress();
        updateButtons();
    }
}

function showStep(step) {
    document.querySelectorAll('.form-step').forEach(el => {
        el.classList.remove('active');
    });
    document.querySelector(`[data-step="${step}"]`).classList.add('active');
}

function updateProgress() {
    const progress = (currentStep / totalSteps) * 100;
    elements.progressFill.style.width = `${progress}%`;
}

function updateButtons() {
    // Previous button
    if (currentStep === 1) {
        elements.prevBtn.classList.add('hidden');
    } else {
        elements.prevBtn.classList.remove('hidden');
    }
    
    // Next/Submit buttons
    if (currentStep === totalSteps) {
        elements.nextBtn.classList.add('hidden');
        elements.submitBtn.classList.remove('hidden');
    } else {
        elements.nextBtn.classList.remove('hidden');
        elements.submitBtn.classList.add('hidden');
    }
}

function updateSelectedCount() {
    const genreCount = preferences.genres.length;
    const actorCount = preferences.actors.length;
    const directorCount = preferences.directors.length;
    const total = genreCount + actorCount + directorCount;
    
    let text = `${total} preference${total !== 1 ? 's' : ''} selected`;
    
    if (genreCount > 0 || actorCount > 0 || directorCount > 0) {
        const parts = [];
        if (genreCount > 0) parts.push(`${genreCount} genre${genreCount !== 1 ? 's' : ''}`);
        if (actorCount > 0) parts.push(`${actorCount} actor${actorCount !== 1 ? 's' : ''}`);
        if (directorCount > 0) parts.push(`${directorCount} director${directorCount !== 1 ? 's' : ''}`);
        text += ` (${parts.join(', ')})`;
    }
    
    elements.selectedCount.textContent = text;
}

// Submit preferences
async function submitPreferences(e) {
    e.preventDefault();
    
    // Get filter values
    preferences.minRating = parseFloat(elements.minRating.value) || null;
    
    // Debug log
    console.log('Submitting preferences:', preferences);
    
    // Validate
    if (preferences.genres.length === 0) {
        showError('Please select at least one genre');
        console.error('Validation failed: No genres selected');
        return;
    }
    
    // Show loading
    elements.loadingSection.classList.remove('hidden');
    document.querySelector('.preference-form-section').style.display = 'none';
    
    // Hide onboarding hero
    const onboardingHero = document.querySelector('.onboarding-hero');
    if (onboardingHero) {
        onboardingHero.style.display = 'none';
    }
    
    try {
        const response = await fetch(`${API_URL}/recommend/preferences`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                preferences: {
                    genres: preferences.genres,
                    actors: preferences.actors,
                    directors: preferences.directors,
                    keywords: preferences.keywords,
                    min_year: preferences.minYear,
                    max_year: preferences.maxYear,
                    min_rating: preferences.minRating
                },
                limit: 20
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to get recommendations');
        }
        
        const data = await response.json();
        console.log('Received data from API:', data);
        
        // Small delay for better UX
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        displayResults(data);
    } catch (error) {
        console.error('Error getting recommendations:', error);
        showError(`Failed to get recommendations: ${error.message}`);
        elements.loadingSection.classList.add('hidden');
        
        // Show form again
        const formSection = document.querySelector('.preference-form-section');
        if (formSection) {
            formSection.style.display = 'block';
        }
        
        const onboardingHero = document.querySelector('.onboarding-hero');
        if (onboardingHero) {
            onboardingHero.style.display = 'block';
        }
    }
}

// Display results
function displayResults(data) {
    console.log('Displaying results:', data);
    
    // Hide loading
    elements.loadingSection.classList.add('hidden');
    
    // Keep form section hidden - use important styles
    const formSection = document.querySelector('.preference-form-section');
    if (formSection) {
        formSection.style.display = 'none';
        formSection.style.visibility = 'hidden';
    }
    
    // Hide onboarding hero
    const onboardingHero = document.querySelector('.onboarding-hero');
    if (onboardingHero) {
        onboardingHero.style.display = 'none';
        onboardingHero.style.visibility = 'hidden';
    }
    
    if (data.recommendations.length === 0) {
        elements.matchCount.textContent = 'No movies found. Try adjusting your preferences.';
        elements.resultsGrid.innerHTML = '<p style="text-align: center; color: var(--text-muted); padding: 40px;">No matches found</p>';
    } else {
        elements.matchCount.textContent = `Found ${data.total_matches} movies matching your taste`;
        
        elements.resultsGrid.innerHTML = data.recommendations.map((movie, index) => `
            <div class="movie-card" style="animation-delay: ${index * 0.05}s">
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
                        ${movie.year ? `<span>${movie.year}</span>` : ''}
                        ${movie.rating ? `<span>⭐ ${movie.rating.toFixed(1)}</span>` : ''}
                        ${movie.match_score ? `<span class="movie-id">Match: ${movie.match_score}</span>` : ''}
                    </div>
                    ${movie.genres && movie.genres.length > 0 ? `
                        <div style="margin-top: 8px; font-size: 12px; color: var(--text-muted);">
                            ${movie.genres.slice(0, 3).join(', ')}
                        </div>
                    ` : ''}
                </div>
            </div>
        `).join('');
    }
    
    // Show results section - make sure it's visible
    elements.resultsSection.classList.remove('hidden');
    elements.resultsSection.style.display = 'block';
    elements.resultsSection.style.visibility = 'visible';
    
    console.log('Results section should now be visible');
    
    // Scroll to results after a short delay
    setTimeout(() => {
        elements.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
    
    // Prevent any accidental page reloads
    window.onbeforeunload = function() {
        return "Are you sure you want to leave? Your recommendations will be lost.";
    };
}

// Show error
function showError(message) {
    elements.errorMessage.textContent = message;
    elements.errorToast.classList.remove('hidden');
    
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

// Start over function
function startOver() {
    // Remove the beforeunload warning
    window.onbeforeunload = null;
    // Reload the page
    location.reload();
}

// Make functions available globally
window.toggleSelection = toggleSelection;
window.startOver = startOver;

// Initialize
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
