# app.py
import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import (
    Flask, g, request, jsonify, session, send_from_directory, current_app
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
import google.generativeai as genai
import os





# -------------------------
# App config
# -------------------------
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'agriculture_management_secret_key_2004')
app.config['DATABASE_PATH'] = os.path.join(os.path.dirname(__file__), 'agriculture_management.db')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# In production set SESSION_COOKIE_SECURE = True (requires HTTPS)
app.config['SESSION_COOKIE_SECURE'] = False

CORS(app, supports_credentials=True)  # allow cross-origin calls (adjust origins in prod)

# -------------------------
# Database helpers
# -------------------------
def get_db_connection():
    """
    Return a sqlite3 connection stored in flask.g for the request.
    Uses check_same_thread=False so it can be used with threads in dev server.
    """
    if 'db' not in g:
        conn = sqlite3.connect(app.config['DATABASE_PATH'], check_same_thread=False)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db

@app.teardown_appcontext
def close_db_connection(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# -------------------------
# Utility Decorators
# -------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'farmer_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

# -------------------------
# Mock data (kept from original file)
# -------------------------
MOCK_WEATHER_DATA = {
    "temperature": 28,
    "humidity": 65,
    "rainfall": "No rain expected",
    "wind_speed": "12 km/h",
    "condition": "Sunny",
    "recommendation": "Good day for harvesting and field activities",
    "forecast": [
        {"day": "Tomorrow", "high": 29, "low": 18, "condition": "Partly Cloudy"},
        {"day": "Day after", "high": 27, "low": 19, "condition": "Light Rain"}
    ]
}

MOCK_MARKET_PRICES = [
    {"crop": "Wheat", "price": "₹2,100/quintal", "market": "Local Mandi", "trend": "up", "change": "+5%"},
    {"crop": "Rice", "price": "₹1,850/quintal", "market": "Nearby Market", "trend": "stable", "change": "0%"},
    {"crop": "Tomato", "price": "₹40/kg", "market": "City Market", "trend": "down", "change": "-2%"},
    {"crop": "Potato", "price": "₹25/kg", "market": "Wholesale Market", "trend": "up", "change": "+3%"}
]

MOCK_GOVERNMENT_SCHEMES = [
    {
        "name": "PM-KISAN",
        "eligibility": "All farmer families",
        "benefit": "₹6,000/year in three installments",
        "link": "https://pmkisan.gov.in",
        "deadline": "Ongoing",
        "category": "Income Support"
    },
    {
        "name": "Soil Health Card",
        "eligibility": "All farmers",
        "benefit": "Free soil testing and recommendations",
        "link": "https://soilhealth.dac.gov.in",
        "deadline": "31st March 2024",
        "category": "Soil Health"
    },
    {
        "name": "Pradhan Mantri Fasal Bima Yojana",
        "eligibility": "All farmers including sharecroppers and tenant farmers",
        "benefit": "Crop insurance against natural calamities",
        "link": "https://pmfby.gov.in",
        "deadline": "Ongoing",
        "category": "Crop Insurance"
    }
]

FERTILIZER_RECOMMENDATIONS = {
    "wheat": {
        "sandy": "DAP: 100 kg/ha, Urea: 150 kg/ha (split application)",
        "clay": "DAP: 120 kg/ha, Urea: 180 kg/ha (split application)",
        "loamy": "DAP: 110 kg/ha, Urea: 160 kg/ha (split application)",
        "black": "DAP: 100 kg/ha, Urea: 150 kg/ha, Potash: 40 kg/ha"
    },
    "rice": {
        "sandy": "DAP: 80 kg/ha, Urea: 200 kg/ha (three splits)",
        "clay": "DAP: 100 kg/ha, Urea: 220 kg/ha (three splits)",
        "loamy": "DAP: 90 kg/ha, Urea: 210 kg/ha (three splits)",
        "black": "DAP: 80 kg/ha, Urea: 190 kg/ha, Zinc: 25 kg/ha"
    }
}

# -------------------------
# Database initialization (only create DB if missing)
# -------------------------
def init_database():
    db_path = app.config['DATABASE_PATH']
    if os.path.exists(db_path):
        current_app.logger.info("Database already exists: %s", db_path)
        return

    current_app.logger.info("Initializing database at: %s", db_path)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    cur = conn.cursor()

    # Create tables
    cur.execute('''
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            location TEXT,
            land_size REAL,
            soil_type TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS crops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop_name TEXT NOT NULL,
            crop_type TEXT,
            planting_date DATE,
            harvest_date DATE,
            area REAL,
            status TEXT DEFAULT 'planted',
            yield_expected REAL,
            notes TEXT,
            FOREIGN KEY (farmer_id) REFERENCES farmers (id)
        );
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            description TEXT,
            amount REAL,
            category TEXT,
            date DATE,
            crop_id INTEGER,
            FOREIGN KEY (farmer_id) REFERENCES farmers (id),
            FOREIGN KEY (crop_id) REFERENCES crops (id)
        );
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            title TEXT,
            message TEXT,
            type TEXT,
            is_read INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers (id)
        );
    ''')

    # Insert a sample farmer and related sample data (only if no farmers exist)
    # Use password hash
    password_hash = generate_password_hash('password123')

    cur.execute("INSERT OR IGNORE INTO farmers (id, name, email, password, phone, location, land_size, soil_type) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (1, 'Ramesh Kumar', 'ramesh@example.com', password_hash, '9876543210', 'Punjab', 5.5, 'loamy'))

    farmer_id = 1

    # Insert sample crops (use INSERT OR IGNORE with specific ids to avoid duplicates)
    cur.execute('''
        INSERT OR IGNORE INTO crops (id, farmer_id, crop_name, crop_type, planting_date, harvest_date, area, status, yield_expected, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (1, farmer_id, 'Wheat', 'Cereal', '2024-01-15', '2024-04-20', 2.5, 'growing', 3.2, 'Winter wheat crop'))

    cur.execute('''
        INSERT OR IGNORE INTO crops (id, farmer_id, crop_name, crop_type, planting_date, harvest_date, area, status, yield_expected, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (2, farmer_id, 'Rice', 'Cereal', '2024-06-01', '2024-09-30', 3.0, 'planned', 4.5, 'Kharif season'))

    # Insert sample expenses
    cur.execute('''
        INSERT OR IGNORE INTO expenses (id, farmer_id, description, amount, category, date, crop_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (1, farmer_id, 'Seeds purchase', 5000, 'seeds', '2024-01-10', 1))

    cur.execute('''
        INSERT OR IGNORE INTO expenses (id, farmer_id, description, amount, category, date, crop_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (2, farmer_id, 'Fertilizers', 3000, 'fertilizers', '2024-01-20', 1))

    cur.execute('''
        INSERT OR IGNORE INTO expenses (id, farmer_id, description, amount, category, date, crop_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (3, farmer_id, 'Labor charges', 2000, 'labor', '2024-01-25', 1))

    # Insert sample activities
    cur.execute('''
        INSERT OR IGNORE INTO activities (id, farmer_id, title, message, type)
        VALUES (?, ?, ?, ?, ?)
    ''', (1, farmer_id, 'Weather Alert', 'Heavy rain expected tomorrow. Avoid spraying pesticides.', 'warning'))

    cur.execute('''
        INSERT OR IGNORE INTO activities (id, farmer_id, title, message, type)
        VALUES (?, ?, ?, ?, ?)
    ''', (2, farmer_id, 'Market Update', 'Wheat prices increased by 5% in local market.', 'info'))

    cur.execute('''
        INSERT OR IGNORE INTO activities (id, farmer_id, title, message, type)
        VALUES (?, ?, ?, ?, ?)
    ''', (3, farmer_id, 'Crop Reminder', 'Your wheat crop needs fertilization this week.', 'reminder'))

    conn.commit()
    conn.close()
    current_app.logger.info("Database initialized with sample data.")
# Add this to your backend (app.py)

CROP_KNOWLEDGE_BASE = {
    "wheat": {
        "best_season": "Rabi (Oct-Nov to Mar-Apr)",
        "sowing_time": "October to November",
        "harvest_time": "March to April (120-150 days)",
        "best_markets": ["Local Mandi", "Wholesale Markets", "Food Corporations"],
        "soil_requirements": "Well-drained loamy soil, pH 6.0-7.5",
        "water_requirements": "4-6 irrigations, 500-600mm water",
        "fertilizer_schedule": "Basal: NPK, 1st irrigation: Nitrogen, Flowering: Potash",
        "pest_alerts": ["Aphids in Feb", "Rust fungus in humid conditions"],
        "profit_margin": "₹15,000-25,000 per acre",
        "storage_tips": "Store in dry place with 12-14% moisture",
        "govt_support": ["PM-KISAN", "Subsidy on seeds", "MSP guaranteed"]
    },
    "rice": {
        "best_season": "Kharif (June-July to Sept-Oct)",
        "sowing_time": "June to July",
        "harvest_time": "September to October (90-120 days)",
        "best_markets": ["Rice Mills", "Export Markets", "Local Traders"],
        "soil_requirements": "Clayey loam, water-retaining capacity",
        "water_requirements": "Standing water 5-7cm, total 1200-1500mm",
        "fertilizer_schedule": "Basal: Full P,K + 1/3 N, Tillering: 1/3 N, Panicle: 1/3 N",
        "pest_alerts": ["Stem borer in Aug", "Leaf folder in monsoon"],
        "profit_margin": "₹20,000-35,000 per acre",
        "storage_tips": "Dry to 14% moisture, store in airtight containers",
        "govt_support": ["MSP", "Subsidy on fertilizers", "Crop insurance"]
    },
    "tomato": {
        "best_season": "Oct-Nov & June-July (two seasons)",
        "sowing_time": "Oct-Nov for winter, June-July for monsoon",
        "harvest_time": "75-90 days after transplanting",
        "best_markets": ["City Markets", "Processing Industries", "Local Vendors"],
        "soil_requirements": "Well-drained sandy loam, pH 6.0-7.0",
        "water_requirements": "Drip irrigation recommended, 600-800mm",
        "fertilizer_schedule": "Heavy feeder - NPK + Micronutrients in splits",
        "pest_alerts": ["Fruit borer common", "Late blight in rain"],
        "profit_margin": "₹50,000-80,000 per acre (high value)",
        "storage_tips": "Store at 10-13°C, avoid refrigeration for ripening",
        "govt_support": ["NHM subsidies", "Greenhouse support"]
    }
}
# -------------------------
# Frontend routes
# -------------------------
FRONTEND_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frontend')
if not os.path.exists(FRONTEND_FOLDER):
    FRONTEND_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../frontend')

@app.route('/')
def home():
    if os.path.exists(FRONTEND_FOLDER):
        return send_from_directory(FRONTEND_FOLDER, 'index.html')
    return """
    <html>
        <head><title>Agriculture Management System</title></head>
        <body>
            <h1>🌾 Agriculture Management System</h1>
            <p>Backend is running successfully! 🚀</p>
            <p><strong>Test Credentials:</strong></p>
            <p>Email: ramesh@example.com</p>
            <p>Password: password123</p>
            <p><strong>API Endpoints:</strong></p>
            <ul>
                <li><a href="/api/weather">/api/weather</a> - Weather data</li>
                <li><a href="/api/market-prices">/api/market-prices</a> - Market prices</li>
                <li><a href="/api/government-schemes">/api/government-schemes</a> - Government schemes</li>
                <li><a href="/api/dashboard/stats">/api/dashboard/stats</a> - Dashboard stats (requires auth)</li>
            </ul>
        </body>
    </html>
    """

@app.route('/<path:path>')
def serve_frontend(path):
    if os.path.exists(FRONTEND_FOLDER):
        return send_from_directory(FRONTEND_FOLDER, path)
    return jsonify({"error": "Frontend files not found"}), 404


# -------------------------
# Authentication Routes
# -------------------------
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json(force=True)
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''

        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password required'}), 400

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM farmers WHERE email = ?", (email,))
        farmer = cur.fetchone()

        if farmer and check_password_hash(farmer['password'], password):
            session['farmer_id'] = farmer['id']
            session['farmer_name'] = farmer['name']
            session['farmer_email'] = farmer['email']
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'farmer': {
                    'id': farmer['id'],
                    'name': farmer['name'],
                    'email': farmer['email']
                }
            })
        return jsonify({'success': False, 'message': 'Invalid email or password'}), 401

    except Exception as e:
        current_app.logger.exception("Login error")
        return jsonify({'success': False, 'message': f'Login error: {str(e)}'}), 500

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json(force=True)
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''
        phone = data.get('phone', '')
        location = data.get('location', '')
        land_size = float(data.get('land_size') or 0)
        soil_type = data.get('soil_type', '')

        if not name or not email or not password:
            return jsonify({'success': False, 'message': 'Name, email and password required'}), 400

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM farmers WHERE email = ?", (email,))
        if cur.fetchone():
            return jsonify({'success': False, 'message': 'Email already registered'}), 400

        pw_hash = generate_password_hash(password)
        cur.execute('''
            INSERT INTO farmers (name, email, password, phone, location, land_size, soil_type)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, email, pw_hash, phone, location, land_size, soil_type))
        conn.commit()
        farmer_id = cur.lastrowid
        return jsonify({'success': True, 'message': 'Registration successful', 'farmer_id': farmer_id})

    except Exception as e:
        current_app.logger.exception("Registration error")
        return jsonify({'success': False, 'message': f'Registration error: {str(e)}'}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logout successful'})

# -------------------------
# Dashboard Routes
# -------------------------
@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        farmer_id = session['farmer_id']

        cur.execute("SELECT COUNT(*) FROM crops WHERE farmer_id = ?", (farmer_id,))
        crop_count = cur.fetchone()[0] or 0

        cur.execute("SELECT SUM(area) FROM crops WHERE farmer_id = ?", (farmer_id,))
        total_area_result = cur.fetchone()[0]
        total_area = total_area_result if total_area_result else 0

        cur.execute("SELECT SUM(amount) FROM expenses WHERE farmer_id = ? AND date >= date('now', '-30 days')", (farmer_id,))
        monthly_expenses_result = cur.fetchone()[0]
        monthly_expenses = monthly_expenses_result if monthly_expenses_result else 0

        cur.execute("SELECT COUNT(*) FROM activities WHERE farmer_id = ? AND is_read = 0", (farmer_id,))
        unread_notifications = cur.fetchone()[0] or 0

        return jsonify({
            'crop_count': crop_count,
            'total_area': total_area,
            'monthly_expenses': monthly_expenses,
            'unread_notifications': unread_notifications,
            'weather': MOCK_WEATHER_DATA,
            'market_alerts': [price for price in MOCK_MARKET_PRICES if price['trend'] == 'up'][:2]
        })
    except Exception as e:
        current_app.logger.exception("Dashboard stats error")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/activities', methods=['GET'])
@login_required
def dashboard_activities():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('''
            SELECT * FROM activities 
            WHERE farmer_id = ? 
            ORDER BY created_at DESC 
            LIMIT 5
        ''', (session['farmer_id'],))
        rows = cur.fetchall()
        activities_list = [dict(row) for row in rows]
        return jsonify(activities_list)
    except Exception as e:
        current_app.logger.exception("Dashboard activities error")
        return jsonify({'error': str(e)}), 500
# Add this to your imports at the top
# Add to your existing app.py routes

@app.route('/api/ai-crop-advice', methods=['POST'])
@login_required
def ai_crop_advice():
    try:
        data = request.get_json()
        question = data.get('question', '').strip().lower()
        
        if not question:
            return jsonify({'success': False, 'message': 'Question is required'}), 400

        # Enhanced crop knowledge base
        crop_responses = {
            'rice': {
                'answer': """🌾 **Rice Cultivation Guide:**

**Best Growing Season:** Kharif season (June-July to September-October)
**Sowing Time:** June to July, with monsoon onset
**Harvest Time:** September to October (90-120 days)

**Key Requirements:**
• Soil: Clayey loam with good water retention
• Water: Standing water 5-7cm deep, total 1200-1500mm
• Temperature: 20-35°C ideal
• pH: 5.5-6.5

**Farming Practices:**
1. Prepare field with puddling
2. Transplant 25-30 day old seedlings
3. Maintain proper water level
4. Apply fertilizers in splits
5. Control weeds and pests

**Common Varieties:** Basmati, Sona Masuri, IR64"""
            },
            'wheat': {
                'answer': """🌾 **Wheat Cultivation Guide:**

**Best Growing Season:** Rabi season (October-November to March-April)
**Sowing Time:** Last week of October to First week of November
**Harvest Time:** March to April (120-150 days)

**Key Requirements:**
• Soil: Well-drained loamy soil
• Water: 4-6 irrigations, total 500-600mm
• Temperature: 10-25°C ideal
• pH: 6.0-7.5

**Farming Practices:**
1. Prepare fine seed bed
2. Sow at proper depth (4-5cm)
3. Timely irrigation at critical stages
4. Balanced fertilizer application
5. Disease and pest management

**Common Varieties:** HD2967, PBW550, Lokwan"""
            },
            'tomato': {
                'answer': """🍅 **Tomato Cultivation Guide:**

**Growing Seasons:** 
• Winter crop: October-November sowing
• Monsoon crop: June-July sowing

**Harvest Time:** 75-90 days after transplanting

**Key Requirements:**
• Soil: Well-drained sandy loam
• Water: Drip irrigation recommended, 600-800mm
• Temperature: 15-30°C ideal
• pH: 6.0-7.0

**Farming Practices:**
1. Raise seedlings in nursery
2. Transplant at 4-5 leaf stage
3. Provide support/staking
4. Regular irrigation and fertilization
5. Pest and disease control

**Common Varieties:** Arka Vikas, Pusa Ruby, Hybrid varieties"""
            }
        }

        # Find matching crop in question
        answer = None
        for crop, info in crop_responses.items():
            if crop in question:
                answer = info['answer']
                break

        if answer:
            return jsonify({
                'success': True,
                'answer': answer,
                'source': 'agriculture_knowledge_base'
            })
        else:
            # General farming advice for other questions
            general_advice = """🌱 **General Farming Advice:**

Based on your question, here are some general agricultural recommendations:

**Seasonal Planning:**
• Kharif crops (June-Sept): Rice, Maize, Cotton, Soybean
• Rabi crops (Oct-Mar): Wheat, Barley, Mustard, Gram
• Zaid crops (Apr-Jun): Watermelon, Cucumber, Moong

**Best Practices:**
1. Always test soil before planting
2. Use quality seeds from certified sources
3. Follow proper crop rotation
4. Implement integrated pest management
5. Use water efficiently with drip/sprinkler irrigation

**For specific crop information, try asking about:**
• Rice growing season
• Wheat cultivation practices  
• Tomato farming requirements
• Monsoon suitable crops"""

            return jsonify({
                'success': True,
                'answer': general_advice,
                'source': 'general_knowledge'
            })

    except Exception as e:
        current_app.logger.exception("AI crop advice error")
        return jsonify({
            'success': False,
            'message': f'Error getting advice: {str(e)}'
        }), 500

# -------------------------
# Crop Management Routes
# -------------------------
@app.route('/api/crops', methods=['GET', 'POST'])
@login_required
def manage_crops():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'GET':
        try:
            cur.execute('''
                SELECT c.*, 
                       (SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE crop_id = c.id) as total_expense
                FROM crops c 
                WHERE farmer_id = ? 
                ORDER BY planting_date DESC
            ''', (session['farmer_id'],))
            rows = cur.fetchall()
            crops_list = [dict(row) for row in rows]
            return jsonify(crops_list)
        except Exception as e:
            current_app.logger.exception("Get crops error")
            return jsonify({'error': str(e)}), 500

    # POST - add crop
    try:
        data = request.get_json(force=True)
        cur.execute('''
            INSERT INTO crops (farmer_id, crop_name, crop_type, planting_date, harvest_date, area, status, yield_expected, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            session['farmer_id'],
            data.get('crop_name'),
            data.get('crop_type'),
            data.get('planting_date'),
            data.get('harvest_date'),
            data.get('area', 0),
            data.get('status', 'planned'),
            data.get('yield_expected', 0),
            data.get('notes', '')
        ))
        conn.commit()
        crop_id = cur.lastrowid
        return jsonify({'success': True, 'message': 'Crop added successfully', 'crop_id': crop_id})
    except Exception as e:
        current_app.logger.exception("Add crop error")
        return jsonify({'success': False, 'message': f'Error adding crop: {str(e)}'}), 500

# Add this route to your backend
@app.route('/api/crop-info/<crop_name>')
def get_crop_info(crop_name):
    try:
        crop_data = CROP_KNOWLEDGE_BASE.get(crop_name.lower())
        
        if crop_data:
            return jsonify(crop_data)
        else:
            return jsonify({
                "error": "Crop information not available",
                "available_crops": list(CROP_KNOWLEDGE_BASE.keys())
            }), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Add this comprehensive crop knowledge base at the top
CROP_KNOWLEDGE_BASE = {
    "wheat": {
        "best_season": "Rabi (October-November to March-April)",
        "sowing_time": "Last week of October to First week of November",
        "harvest_time": "March to April (120-150 days after sowing)",
        "best_markets": ["Local Mandi", "FCI Procurement Centers", "Wholesale Markets"],
        "soil_requirements": "Well-drained loamy soil with pH 6.0-7.5",
        "water_requirements": "4-6 irrigations, total 500-600mm water",
        "fertilizer_schedule": "Basal: NPK 60:40:20, 1st irrigation: Nitrogen top-up",
        "pest_alerts": ["Aphids attack in February", "Rust fungus in humid conditions"],
        "profit_margin": "₹15,000-25,000 per acre (depending on yield)",
        "storage_tips": "Store in dry place with 12-14% moisture content",
        "govt_support": ["PM-KISAN", "Subsidy on seeds", "MSP guaranteed ₹2015/quintal"]
    },
    "rice": {
        "best_season": "Kharif (June-July to September-October)",
        "sowing_time": "June to July (adjust based on monsoon)",
        "harvest_time": "September to October (90-120 days for different varieties)",
        "best_markets": ["Rice Mills", "Export Markets", "Local Traders"],
        "soil_requirements": "Clayey loam with good water-retaining capacity",
        "water_requirements": "Standing water 5-7cm, total 1200-1500mm",
        "fertilizer_schedule": "Basal: Full P,K + 1/3 N, Tillering: 1/3 N, Panicle: 1/3 N",
        "pest_alerts": ["Stem borer common in August", "Leaf folder during monsoon"],
        "profit_margin": "₹20,000-35,000 per acre",
        "storage_tips": "Dry to 14% moisture, store in airtight containers",
        "govt_support": ["MSP ₹1940/quintal", "Subsidy on fertilizers", "Crop insurance"]
    },
    "tomato": {
        "best_season": "October-November & June-July (two main seasons)",
        "sowing_time": "Oct-Nov for winter crop, June-July for monsoon crop",
        "harvest_time": "75-90 days after transplanting",
        "best_markets": ["City Markets", "Processing Industries", "Local Vendors"],
        "soil_requirements": "Well-drained sandy loam, pH 6.0-7.0",
        "water_requirements": "Drip irrigation recommended, 600-800mm total",
        "fertilizer_schedule": "Heavy feeder - NPK 120:60:60 + Micronutrients in splits",
        "pest_alerts": ["Fruit borer common", "Late blight during rainy season"],
        "profit_margin": "₹50,000-80,000 per acre (high value crop)",
        "storage_tips": "Store at 10-13°C, avoid refrigeration for ripening tomatoes",
        "govt_support": ["NHM subsidies", "Greenhouse support schemes"]
    }
}
# -------------------------
# Fertilizer Recommendation
# -------------------------
@app.route('/api/fertilizer-recommendation', methods=['POST'])
@login_required
def fertilizer_recommendation():
    try:
        data = request.get_json(force=True)
        crop_name = (data.get('crop_name') or '').lower()
        soil_type = (data.get('soil_type') or '').lower()
        area = data.get('area', 1)

        if crop_name in FERTILIZER_RECOMMENDATIONS and soil_type in FERTILIZER_RECOMMENDATIONS[crop_name]:
            recommendation = FERTILIZER_RECOMMENDATIONS[crop_name][soil_type]
            return jsonify({
                'success': True,
                'crop': crop_name.capitalize(),
                'soil_type': soil_type.capitalize(),
                'recommendation': recommendation,
                'notes': f'For {area} hectare area. Adjust based on soil test results.'
            })
        return jsonify({'success': False, 'message': 'No specific recommendation available. Consult local agriculture officer.'})
    except Exception as e:
        current_app.logger.exception("Fertilizer recommendation error")
        return jsonify({'error': str(e)}), 500

# -------------------------
# Data API routes (public)
# -------------------------
@app.route('/api/weather', methods=['GET'])
def get_weather():
    return jsonify(MOCK_WEATHER_DATA)

@app.route('/api/market-prices', methods=['GET'])
def get_market_prices():
    return jsonify(MOCK_MARKET_PRICES)

@app.route('/api/government-schemes', methods=['GET'])
def get_government_schemes():
    return jsonify(MOCK_GOVERNMENT_SCHEMES)

@app.route('/api/crop-recommendation', methods=['POST'])
def crop_recommendation():
    try:
        data = request.get_json(force=True)
        soil_type = (data.get('soil_type') or '').lower()
        location = data.get('location', '')
        season = data.get('season', '')

        recommendations = {
            "sandy": ["Groundnut", "Watermelon", "Potato", "Carrot"],
            "clay": ["Wheat", "Rice", "Sugarcane", "Cabbage"],
            "loamy": ["Cotton", "Tomato", "Maize", "Soybean"],
            "black": ["Cotton", "Sugarcane", "Wheat", "Sunflower"]
        }

        suggested_crops = recommendations.get(soil_type, ["Wheat", "Rice", "Vegetables"])

        return jsonify({
            "success": True,
            "recommended_crops": suggested_crops,
            "reason": f"Based on your {soil_type} soil in {location} during {season} season"
        })
    except Exception as e:
        current_app.logger.exception("Crop recommendation error")
        return jsonify({"success": False, "message": f"Recommendation error: {str(e)}"}), 500

# -------------------------
# Profile and utility routes
# -------------------------
@app.route('/api/farmer/profile', methods=['GET'])
@login_required
def get_farmer_profile():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, email, phone, location, land_size, soil_type, created_at FROM farmers WHERE id = ?", (session['farmer_id'],))
        farmer = cur.fetchone()
        if farmer:
            return jsonify(dict(farmer))
        return jsonify({'error': 'Farmer not found'}), 404
    except Exception as e:
        current_app.logger.exception("Get profile error")
        return jsonify({'error': str(e)}), 500

@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    if 'farmer_id' in session:
        return jsonify({
            'authenticated': True,
            'farmer': {
                'id': session['farmer_id'],
                'name': session.get('farmer_name'),
                'email': session.get('farmer_email')
            }
        })
    return jsonify({'authenticated': False})

# -------------------------
# Run
# -------------------------
if __name__ == '__main__':
    # Initialize DB if missing
    with app.app_context():
        init_database()

    app.run(debug=True, host='0.0.0.0', port=5000)
