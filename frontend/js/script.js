// Navigation and Section Management
document.addEventListener('DOMContentLoaded', function() {
    // Check authentication status on page load
    checkAuthStatus();
    
    // Setup navigation
    setupNavigation();
    
    // Load initial dashboard data
    loadDashboardData();
});

function setupNavigation() {
    // Get all nav links and sections
    const navLinks = document.querySelectorAll('.nav-links a');
    const sections = document.querySelectorAll('.dashboard-section');
    
    // Add click event to each nav link
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Remove active class from all links
            navLinks.forEach(l => l.classList.remove('active'));
            // Add active class to clicked link
            this.classList.add('active');
            
            // Get the target section from data-target or href
            const targetSection = this.getAttribute('data-target') || 
                                this.getAttribute('href').substring(1);
            
            // Hide all sections
            sections.forEach(section => {
                section.style.display = 'none';
            });
            
            // Show target section
            const targetElement = document.getElementById(targetSection);
            if (targetElement) {
                targetElement.style.display = 'block';
                
                // Load section-specific data
                loadSectionData(targetSection);
            }
            
            // Close mobile menu if open
            document.querySelector('.nav-container').classList.remove('open');
        });
    });
    
    // Set dashboard as active by default
    const defaultLink = document.querySelector('[data-target="dashboard"]') || 
                       document.querySelector('[href="#dashboard"]');
    if (defaultLink) {
        defaultLink.classList.add('active');
    }
    
    // Setup hamburger menu
    const hamburger = document.querySelector('.hamburger');
    if (hamburger) {
        hamburger.addEventListener('click', function() {
            document.querySelector('.nav-container').classList.toggle('open');
        });
    }
}

function loadSectionData(section) {
    switch(section) {
        case 'weather':
            loadWeatherData();
            break;
        case 'market-prices':
            loadMarketPrices();
            break;
        case 'government-schemes':
            loadGovernmentSchemes();
            break;
        case 'crop-recommendation':
            setupCropRecommendation();
            break;
        case 'resources':
            loadResources();
            break;
        default:
            // Dashboard data is loaded by default
            if (section === 'dashboard') {
                loadDashboardData();
            }
    }
}

// Update your navigation HTML to include data-target attributes
// Make sure your nav links look like this:
/*
<div class="nav-links">
    <a href="#dashboard" data-target="dashboard">Dashboard</a>
    <a href="#weather" data-target="weather">Weather</a>
    <a href="#market-prices" data-target="market-prices">Market Prices</a>
    <a href="#government-schemes" data-target="government-schemes">Govt Schemes</a>
    <a href="#crop-recommendation" data-target="crop-recommendation">Crop Advice</a>
    <a href="#resources" data-target="resources">Resources</a>
</div>
*/
// AI Crop Advisor Functions
function openTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab and activate button
    document.getElementById(tabName).classList.add('active');
    event.currentTarget.classList.add('active');
    
    // Load data for the tab
    if (tabName === 'seasonGuide') {
        loadSeasonGuide();
    } else if (tabName === 'marketIntel') {
        loadMarketIntelligence();
    }
}

async function loadCropInfo() {
    const cropSelect = document.getElementById('cropSelect');
    const crop = cropSelect.value;
    
    if (!crop) {
        document.getElementById('cropInfoDisplay').innerHTML = '<p>Select a crop to see detailed information</p>';
        return;
    }
    
    try {
        const response = await fetch(`/api/crop-info/${crop}`);
        const cropData = await response.json();
        
        const infoHtml = `
            <div class="info-item">
                <span class="info-label">📅 Best Season:</span>
                <span>${cropData.best_season}</span>
            </div>
            <div class="info-item">
                <span class="info-label">🌱 Sowing Time:</span>
                <span>${cropData.sowing_time}</span>
            </div>
            <div class="info-item">
                <span class="info-label">⏰ Harvest Time:</span>
                <span>${cropData.harvest_time}</span>
            </div>
            <div class="info-item">
                <span class="info-label">🏪 Best Markets:</span>
                <span>${cropData.best_markets.join(', ')}</span>
            </div>
            <div class="info-item">
                <span class="info-label">🌍 Soil Requirements:</span>
                <span>${cropData.soil_requirements}</span>
            </div>
            <div class="info-item">
                <span class="info-label">💧 Water Needs:</span>
                <span>${cropData.water_requirements}</span>
            </div>
            <div class="info-item">
                <span class="info-label">💰 Expected Profit:</span>
                <span>${cropData.profit_margin}</span>
            </div>
            <div class="info-item">
                <span class="info-label">🏛️ Government Support:</span>
                <span>${cropData.govt_support.join(', ')}</span>
            </div>
            ${cropData.pest_alerts ? `
            <div class="info-item">
                <span class="info-label">⚠️ Pest Alerts:</span>
                <span>${cropData.pest_alerts.join(', ')}</span>
            </div>
            ` : ''}
        `;
        
        document.getElementById('cropInfoDisplay').innerHTML = infoHtml;
    } catch (error) {
        document.getElementById('cropInfoDisplay').innerHTML = '<p>Error loading crop information</p>';
    }
}

function loadSeasonGuide() {
    const currentMonth = new Date().getMonth();
    const seasons = [
        { name: 'Rabi Season', months: [9, 10, 11, 0, 1, 2], crops: ['Wheat', 'Barley', 'Mustard', 'Potato'] },
        { name: 'Kharif Season', months: [6, 7, 8, 9], crops: ['Rice', 'Maize', 'Cotton', 'Soybean'] },
        { name: 'Zaid Season', months: [2, 3, 4, 5], crops: ['Watermelon', 'Cucumber', 'Bitter Gourd'] }
    ];
    
    const seasonHtml = seasons.map(season => {
        const isCurrent = season.months.includes(currentMonth);
        return `
            <div class="season-card ${isCurrent ? 'current' : ''}">
                <h4>${season.name}</h4>
                <p><strong>Best Crops:</strong></p>
                <p>${season.crops.join(', ')}</p>
                ${isCurrent ? '<div class="alert-badge">Current</div>' : ''}
            </div>
        `;
    }).join('');
    
    document.getElementById('seasonGuideDisplay').innerHTML = seasonHtml;
}

function loadMarketIntelligence() {
    const marketTips = [
        {
            crop: 'Wheat',
            advice: 'Sell in March-April when prices peak due to low supply',
            timing: 'Best selling window: Next 30 days',
            priceTrend: 'Rising'
        },
        {
            crop: 'Tomato',
            advice: 'Hold for 2 weeks - prices expected to rise 15%',
            timing: 'Peak season: Monsoon shortage',
            priceTrend: 'Volatile - monitor daily'
        },
        {
            crop: 'Potato',
            advice: 'Sell immediately - prices at yearly high',
            timing: 'Current demand high from processing units',
            priceTrend: 'At peak'
        }
    ];
    
    const marketHtml = marketTips.map(tip => `
        <div class="market-tip">
            <h5>${tip.crop} <span style="color: ${tip.priceTrend === 'Rising' ? '#28a745' : '#dc3545'}">(${tip.priceTrend})</span></h5>
            <p>${tip.advice}</p>
            <small>📅 ${tip.timing}</small>
        </div>
    `).join('');
    
    document.getElementById('marketIntelDisplay').innerHTML = marketHtml;
}
// Add these data loading functions:
function loadWeatherData() {
    fetch('/api/weather')
        .then(response => response.json())
        .then(data => {
            const weatherSection = document.getElementById('weather');
            weatherSection.innerHTML = `
                <div class="section-header">
                    <h2>Weather Information</h2>
                    <p>Real-time weather data for your farm</p>
                </div>
                <div class="weather-cards">
                    <div class="info-card">
                        <h3>🌡️ Temperature</h3>
                        <p class="value">${data.temperature}°C</p>
                    </div>
                    <div class="info-card">
                        <h3>💧 Humidity</h3>
                        <p class="value">${data.humidity}%</p>
                    </div>
                    <div class="info-card">
                        <h3>🌧️ Rainfall</h3>
                        <p class="value">${data.rainfall}</p>
                    </div>
                    <div class="info-card recommendation">
                        <h3>💡 Recommendation</h3>
                        <p>${data.recommendation}</p>
                    </div>
                </div>
            `;
        })
        .catch(error => {
            console.error('Error loading weather data:', error);
            document.getElementById('weather').innerHTML = `
                <div class="error-message">
                    <h2>Weather Information</h2>
                    <p>Failed to load weather data. Please try again later.</p>
                </div>
            `;
        });
}

function loadMarketPrices() {
    fetch('/api/market-prices')
        .then(response => response.json())
        .then(data => {
            const marketSection = document.getElementById('market-prices');
            marketSection.innerHTML = `
                <div class="section-header">
                    <h2>Market Prices</h2>
                    <p>Current market rates for agricultural produce</p>
                </div>
                <div class="market-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Crop</th>
                                <th>Price</th>
                                <th>Market</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.map(item => `
                                <tr>
                                    <td>${item.crop}</td>
                                    <td class="price">${item.price}</td>
                                    <td>${item.market}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        })
        .catch(error => {
            console.error('Error loading market prices:', error);
            document.getElementById('market-prices').innerHTML = `
                <div class="error-message">
                    <h2>Market Prices</h2>
                    <p>Failed to load market data. Please try again later.</p>
                </div>
            `;
        });
}

function loadGovernmentSchemes() {
    fetch('/api/government-schemes')
        .then(response => response.json())
        .then(data => {
            const schemesSection = document.getElementById('government-schemes');
            schemesSection.innerHTML = `
                <div class="section-header">
                    <h2>Government Schemes</h2>
                    <p>Available agricultural schemes and benefits</p>
                </div>
                <div class="schemes-grid">
                    ${data.map(scheme => `
                        <div class="scheme-card">
                            <h3>${scheme.name}</h3>
                            <p><strong>Eligibility:</strong> ${scheme.eligibility}</p>
                            <p><strong>Benefit:</strong> ${scheme.benefit}</p>
                            <a href="${scheme.link}" target="_blank" class="scheme-link">
                                Learn More →
                            </a>
                        </div>
                    `).join('')}
                </div>
            `;
        })
        .catch(error => {
            console.error('Error loading government schemes:', error);
            document.getElementById('government-schemes').innerHTML = `
                <div class="error-message">
                    <h2>Government Schemes</h2>
                    <p>Failed to load scheme information. Please try again later.</p>
                </div>
            `;
        });
}

function setupCropRecommendation() {
    const section = document.getElementById('crop-recommendation');
    section.innerHTML = `
        <div class="section-header">
            <h2>Crop Recommendation</h2>
            <p>Get personalized crop suggestions based on your farm conditions</p>
        </div>
        <div class="recommendation-form">
            <form id="cropForm">
                <div class="form-group">
                    <label for="soilType">Soil Type:</label>
                    <select id="soilType" required>
                        <option value="">Select Soil Type</option>
                        <option value="sandy">Sandy</option>
                        <option value="clay">Clay</option>
                        <option value="loamy">Loamy</option>
                        <option value="black">Black</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="location">Location:</label>
                    <input type="text" id="location" placeholder="Enter your location" required>
                </div>
                <div class="form-group">
                    <label for="season">Season:</label>
                    <select id="season" required>
                        <option value="">Select Season</option>
                        <option value="winter">Winter</option>
                        <option value="summer">Summer</option>
                        <option value="monsoon">Monsoon</option>
                    </select>
                </div>
                <button type="submit" class="btn-primary">Get Recommendation</button>
            </form>
            <div id="recommendationResult" class="result-container" style="display: none;"></div>
        </div>
    `;

    document.getElementById('cropForm').addEventListener('submit', function(e) {
        e.preventDefault();
        getCropRecommendation();
    });
}

function getCropRecommendation() {
    const soilType = document.getElementById('soilType').value;
    const location = document.getElementById('location').value;
    const season = document.getElementById('season').value;

    fetch('/api/crop-recommendation', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            soil_type: soilType,
            location: location,
            season: season
        })
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('recommendationResult');
        if (data.success) {
            resultDiv.innerHTML = `
                <div class="success-message">
                    <h3>🌱 Recommended Crops</h3>
                    <p>${data.reason}</p>
                    <div class="crops-list">
                        ${data.recommended_crops.map(crop => `
                            <span class="crop-tag">${crop}</span>
                        `).join('')}
                    </div>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="error-message">
                    <p>${data.message}</p>
                </div>
            `;
        }
        resultDiv.style.display = 'block';
    })
    .catch(error => {
        console.error('Error getting crop recommendation:', error);
        document.getElementById('recommendationResult').innerHTML = `
            <div class="error-message">
                <p>Failed to get crop recommendation. Please try again.</p>
            </div>
        `;
        document.getElementById('recommendationResult').style.display = 'block';
    });
}

function loadResources() {
    const resourcesSection = document.getElementById('resources');
    resourcesSection.innerHTML = `
        <div class="section-header">
            <h2>Agricultural Resources</h2>
            <p>Helpful resources for modern farming</p>
        </div>
        <div class="resources-grid">
            <div class="resource-card">
                <h3>📚 Farming Guides</h3>
                <p>Complete guides for different crops and farming techniques</p>
                <a href="#" class="resource-link">Access Guides</a>
            </div>
            <div class="resource-card">
                <h3>🛠️ Tools & Equipment</h3>
                <p>Information about modern farming tools and equipment</p>
                <a href="#" class="resource-link">Explore Tools</a>
            </div>
            <div class="resource-card">
                <h3>🌾 Best Practices</h3>
                <p>Sustainable and efficient farming practices</p>
                <a href="#" class="resource-link">Learn More</a>
            </div>
            <div class="resource-card">
                <h3>📞 Expert Help</h3>
                <p>Connect with agricultural experts and consultants</p>
                <a href="#" class="resource-link">Get Help</a>
            </div>
        </div>
    `;
}

// Keep your existing checkAuthStatus() and loadDashboardData() functions
// Make sure they're included in your script
// server.js (Node.js/Express backend)
const express = require('express');
const { GoogleGenerativeAI } = require('@google/generative-ai');
const app = express();

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

app.post('/api/ai-crop-advice', async (req, res) => {
    try {
        const { crop, region, issue, farmerQuery } = req.body;
        
        const model = genAI.getGenerativeModel({ model: "gemini-pro" });
        
        const prompt = `
        You are an expert agricultural advisor for Indian farmers. Provide detailed, practical advice in simple language.
        
        Farmer's Query: ${farmerQuery}
        Crop: ${crop}
        Region: ${region}
        Specific Issue: ${issue || 'General advice'}
        
        Please provide:
        1. Immediate actionable steps
        2. Long-term recommendations
        3. Organic alternatives if available
        4. Cost-effective solutions
        5. Warning signs to watch for
        
        Format the response in clear sections with emojis for better readability.
        `;
        
        const result = await model.generateContent(prompt);
        const response = await result.response;
        const text = response.text();
        
        res.json({ success: true, advice: text });
    } catch (error) {
        console.error('Gemini API error:', error);
        res.status(500).json({ success: false, error: 'Failed to get AI advice' });
    }
});

app.post('/api/ai-disease-diagnosis', async (req, res) => {
    try {
        const { crop, symptoms, images } = req.body;
        
        const model = genAI.getGenerativeModel({ model: "gemini-pro" });
        
        const prompt = `
        Diagnose this crop disease and provide treatment recommendations:
        
        Crop: ${crop}
        Symptoms: ${symptoms}
        ${images ? 'Images available for analysis' : 'No images provided'}
        
        Please provide:
        1. Likely disease identification
        2. Immediate treatment options
        3. Preventive measures
        4. Organic treatments
        5. When to consult local agricultural officer
        
        Be specific and practical for Indian farming conditions.
        `;
        
        const result = await model.generateContent(prompt);
        const response = await result.response;
        const text = response.text();
        
        res.json({ success: true, diagnosis: text });
    } catch (error) {
        console.error('Gemini API error:', error);
        res.status(500).json({ success: false, error: 'Diagnosis failed' });
    }
});

app.post('/api/ai-market-prediction', async (req, res) => {
    try {
        const { crop, region, season } = req.body;
        
        const model = genAI.getGenerativeModel({ model: "gemini-pro" });
        
        const prompt = `
        Provide market intelligence and selling advice for Indian farmers:
        
        Crop: ${crop}
        Region: ${region}
        Season: ${season}
        
        Please provide:
        1. Current market trends
        2. Price predictions for next 3 months
        3. Best time to sell
        4. Alternative markets to explore
        5. Government schemes that might help
        
        Focus on practical, actionable advice.
        `;
        
        const result = await model.generateContent(prompt);
        const response = await result.response;
        const text = response.text();
        
        res.json({ success: true, prediction: text });
    } catch (error) {
        console.error('Gemini API error:', error);
        res.status(500).json({ success: false, error: 'Prediction failed' });
    }
});

// Tab navigation function
function openTab(tabName) {
    // Hide all tab contents
    const tabContents = document.getElementsByClassName('tab-content');
    for (let i = 0; i < tabContents.length; i++) {
        tabContents[i].classList.remove('active');
    }
    
    // Remove active class from all tab buttons
    const tabButtons = document.getElementsByClassName('tab-btn');
    for (let i = 0; i < tabButtons.length; i++) {
        tabButtons[i].classList.remove('active');
    }
    
    // Show the selected tab content and activate the button
    document.getElementById(tabName).classList.add('active');
    event.currentTarget.classList.add('active');
}

// Set quick question in input
function setQuickQuestion(question) {
    document.getElementById('aiQuestionInput').value = question;
    document.getElementById('aiQuestionInput').focus();
}

// Ask AI question
async function askAIQuestion() {
    const questionInput = document.getElementById('aiQuestionInput');
    const question = questionInput.value.trim();
    
    if (!question) return;
    
    // Add user message to chat
    addAIMessage(question, true);
    questionInput.value = '';
    
    // Show loading
    document.getElementById('aiLoading').style.display = 'block';
    
    try {
        const response = await fetch('/api/ai-crop-advice', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question: question })
        });
        
        const data = await response.json();
        
        if (data.success) {
            addAIMessage(data.answer, false);
        } else {
            addAIMessage("I'm sorry, I couldn't process your question right now. Please try again later.", false);
        }
    } catch (error) {
        console.error('Error asking AI:', error);
        addAIMessage("I'm having trouble connecting to the AI service. Please check your internet connection and try again.", false);
    } finally {
        document.getElementById('aiLoading').style.display = 'none';
    }
}

// Add message to AI chat
function addAIMessage(message, isUser) {
    const chatMessages = document.getElementById('aiChatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'ai-message'}`;
    messageDiv.textContent = message;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Handle Enter key in AI chat
document.getElementById('aiQuestionInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        askAIQuestion();
    }
});

// Load crop information
async function loadCropInfo() {
    const cropSelect = document.getElementById('cropSelect');
    const cropInfoDisplay = document.getElementById('cropInfoDisplay');
    const selectedCrop = cropSelect.value;
    
    if (!selectedCrop) {
        cropInfoDisplay.innerHTML = '<p style="text-align: center; color: #666; padding: 2rem;">Select a crop to view detailed information and recommendations</p>';
        return;
    }
    
    try {
        const response = await fetch(`/api/crop-info/${selectedCrop}`);
        const data = await response.json();
        
        if (data.error) {
            cropInfoDisplay.innerHTML = `<p style="color: #dc3545; text-align: center;">${data.error}</p>`;
            return;
        }
        
        let html = `
            <div style="border-bottom: 2px solid #4a7c3f; padding-bottom: 1rem; margin-bottom: 1rem;">
                <h3 style="color: #4a7c3f; margin-bottom: 0.5rem;">${selectedCrop.charAt(0).toUpperCase() + selectedCrop.slice(1)}</h3>
            </div>
            <div class="crop-info-item">
                <strong>🌱 Best Season:</strong> ${data.best_season}
            </div>
            <div class="crop-info-item">
                <strong>📅 Sowing Time:</strong> ${data.sowing_time}
            </div>
            <div class="crop-info-item">
                <strong>⏰ Harvest Time:</strong> ${data.harvest_time}
            </div>
            <div class="crop-info-item">
                <strong>🏪 Best Markets:</strong> ${Array.isArray(data.best_markets) ? data.best_markets.join(', ') : data.best_markets}
            </div>
            <div class="crop-info-item">
                <strong>🌍 Soil Requirements:</strong> ${data.soil_requirements}
            </div>
            <div class="crop-info-item">
                <strong>💧 Water Requirements:</strong> ${data.water_requirements}
            </div>
            <div class="crop-info-item">
                <strong>🧪 Fertilizer Schedule:</strong> ${data.fertilizer_schedule}
            </div>
            <div class="crop-info-item">
                <strong>🐛 Pest Alerts:</strong> ${Array.isArray(data.pest_alerts) ? data.pest_alerts.join(', ') : data.pest_alerts}
            </div>
            <div class="crop-info-item">
                <strong>💰 Profit Margin:</strong> ${data.profit_margin}
            </div>
            <div class="crop-info-item">
                <strong>📦 Storage Tips:</strong> ${data.storage_tips}
            </div>
            <div class="crop-info-item">
                <strong>🏛️ Government Support:</strong> ${Array.isArray(data.govt_support) ? data.govt_support.join(', ') : data.govt_support}
            </div>
        `;
        
        cropInfoDisplay.innerHTML = html;
        
    } catch (error) {
        console.error('Error loading crop info:', error);
        cropInfoDisplay.innerHTML = '<p style="color: #dc3545; text-align: center;">Error loading crop information</p>';
    }
}

// Load season guide
async function loadSeasonGuide() {
    const seasonGuideDisplay = document.getElementById('seasonGuideDisplay');
    
    try {
        const response = await fetch('/api/season-guide');
        const data = await response.json();
        
        if (data.success) {
            let html = '';
            data.seasons.forEach(season => {
                const isCurrent = season.is_current ? 'current' : '';
                html += `
                    <div class="season-card ${isCurrent}">
                        <h4>${season.name}</h4>
                        <div><strong>Months:</strong> ${season.months}</div>
                        <div><strong>Best Crops:</strong> ${season.crops.join(', ')}</div>
                        <div><strong>Activities:</strong> ${season.activities}</div>
                    </div>
                `;
            });
            seasonGuideDisplay.innerHTML = html;
        } else {
            seasonGuideDisplay.innerHTML = '<p>Error loading season guide</p>';
        }
    } catch (error) {
        console.error('Error loading season guide:', error);
        seasonGuideDisplay.innerHTML = '<p>Error loading season guide</p>';
    }
}

// Load market intelligence
async function loadMarketIntel() {
    const marketIntelDisplay = document.getElementById('marketIntelDisplay');
    
    try {
        const response = await fetch('/api/market-intelligence');
        const data = await response.json();
        
        if (data.success) {
            let html = '';
            data.advice.forEach(advice => {
                const typeClass = advice.type || 'info';
                html += `
                    <div class="market-advice-item ${typeClass}">
                        <strong>${advice.crop}</strong>
                        <p>${advice.message}</p>
                        <small>${advice.recommendation}</small>
                    </div>
                `;
            });
            marketIntelDisplay.innerHTML = html;
        } else {
            marketIntelDisplay.innerHTML = '<p>Error loading market intelligence</p>';
        }
    } catch (error) {
        console.error('Error loading market intelligence:', error);
        marketIntelDisplay.innerHTML = '<p>Error loading market intelligence</p>';
    }
}