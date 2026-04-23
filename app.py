"""
Heart Disease Prediction System - Flask Backend
Complete AI-powered prediction system with multiple features
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_file, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
import os
import json
import numpy as np
import joblib
from datetime import datetime
from pathlib import Path
import traceback
import logging

# Custom modules
from models import db, User, PredictionHistory, MedicalRecord, ChatSession, ChatMessage
from config import config
from smart_assistant import SmartAssistant
from image_analyzer import MedicalImageAnalyzer
from pdf_generator import ReportGenerator

# Initialize Flask app
app = Flask(__name__)

# Load configuration
env_config = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env_config])

# Initialize extensions
db.init_app(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create app context for DB
with app.app_context():
    db.create_all()

# Global variables for models and utilities
model = None
scaler = None
feature_names = None
feature_importance_dict = None
model_metadata = None
smart_assistant = SmartAssistant()
image_analyzer = MedicalImageAnalyzer()
report_generator = ReportGenerator()

def load_models():
    """Load trained ML models and associated data"""
    global model, scaler, feature_names, feature_importance_dict, model_metadata
    
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(base_dir, 'saved_model')
        
        if not os.path.exists(model_path):
            logger.error(f"Model directory not found at {model_path}")
            return False
        
        # Load model and scaler
        model = joblib.load(os.path.join(model_path, 'model.pkl'))
        scaler = joblib.load(os.path.join(model_path, 'scaler.pkl'))
        feature_importance_dict = joblib.load(os.path.join(model_path, 'feature_importance.pkl'))
        
        # Load feature names
        with open(os.path.join(model_path, 'feature_names.json'), 'r') as f:
            feature_names = json.load(f)
        
        # Load metadata
        with open(os.path.join(model_path, 'metadata.json'), 'r') as f:
            model_metadata = json.load(f)
        
        logger.info(f"Successfully loaded model: {model_metadata['model_name']}")
        return True
    
    except Exception as e:
        logger.error(f"Error loading models: {str(e)}")
        return False


# Load models on startup
load_models()


# ====================
# AUTHENTICATION ROUTES
# ====================

@app.route('/auth/signup', methods=['GET', 'POST'])
def signup():
    """User signup"""
    if request.method == 'POST':
        try:
            data = request.get_json()
            username = data.get('username', '').strip()
            email = data.get('email', '').strip()
            password = data.get('password', '')
            full_name = data.get('full_name', '').strip()
            
            # Validation
            if not all([username, email, password]):
                return jsonify({'success': False, 'message': 'Missing required fields'}), 400
            
            if len(password) < 6:
                return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
            
            # Check if user exists
            if User.query.filter_by(username=username).first():
                return jsonify({'success': False, 'message': 'Username already exists'}), 400
            
            if User.query.filter_by(email=email).first():
                return jsonify({'success': False, 'message': 'Email already registered'}), 400
            
            # Create user
            user = User(username=username, email=email, full_name=full_name)
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            logger.info(f"New user registered: {username}")
            return jsonify({'success': True, 'message': 'Signup successful! Please login.'}), 201
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Signup error: {str(e)}")
            return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    
    return render_template('auth/signup.html')


@app.route('/auth/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        try:
            data = request.get_json()
            username = data.get('username', '').strip()
            password = data.get('password', '')
            
            if not all([username, password]):
                return jsonify({'success': False, 'message': 'Username and password required'}), 400
            
            user = User.query.filter_by(username=username).first()
            
            if not user or not user.check_password(password):
                return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
            
            # Set session
            session['user_id'] = user.id
            session['username'] = user.username
            session.permanent = True
            
            logger.info(f"User logged in: {username}")
            return jsonify({'success': True, 'message': 'Login successful', 'redirect': '/dashboard'}), 200
        
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    
    return render_template('auth/login.html')


@app.route('/auth/logout')
def logout():
    """User logout"""
    username = session.get('username')
    session.clear()
    logger.info(f"User logged out: {username}")
    return redirect(url_for('home'))


@app.route('/')
def home():
    """Home page"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


# ====================
# PREDICTION ROUTES
# ====================

@app.route('/predict', methods=['POST'])
def predict():
    """Main prediction endpoint"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Please login first'}), 401
        
        user_id = session['user_id']
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        data = request.get_json()
        input_mode = data.get('mode', 'manual')
        
        # Extract clinical data
        clinical_data = {}
        for feature in feature_names:
            value = data.get(feature)
            if value is not None and value != '':
                clinical_data[feature] = float(value)
            else:
                clinical_data[feature] = 0
        
        # Convert to numpy array in correct order
        input_array = np.array([clinical_data[f] for f in feature_names]).reshape(1, -1)
        
        # Scale input
        input_scaled = scaler.transform(input_array)
        
        # Make prediction
        prediction = model.predict(input_scaled)[0]
        probabilities = model.predict_proba(input_scaled)[0]
        risk_percentage = round(probabilities[1] * 100, 2)
        
        # Determine risk category
        if risk_percentage < 30:
            risk_category = 'Low'
        elif risk_percentage < 70:
            risk_category = 'Medium'
        else:
            risk_category = 'High'
        
        # Get explanation
        risk_explanation = SmartAssistant.get_risk_explanation(clinical_data, feature_importance_dict)
        
        # Save to database
        pred_history = PredictionHistory(
            user_id=user_id,
            age=clinical_data.get('age'),
            sex=clinical_data.get('sex'),
            chest_pain_type=clinical_data.get('cp'),
            resting_bp=clinical_data.get('trestbps'),
            cholesterol=clinical_data.get('chol'),
            fasting_blood_sugar=clinical_data.get('fbs'),
            rest_ecg=clinical_data.get('restecg'),
            max_heart_rate=clinical_data.get('thalach'),
            exercise_induced_angina=clinical_data.get('exang'),
            st_depression=clinical_data.get('oldpeak'),
            st_slope=clinical_data.get('slope'),
            num_major_vessels=clinical_data.get('ca'),
            thalassemia=clinical_data.get('thal'),
            prediction_result=int(prediction),
            risk_percentage=risk_percentage,
            risk_category=risk_category,
            feature_importance_json=json.dumps(feature_importance_dict),
            input_mode=input_mode,
            model_name=model_metadata['model_name']
        )
        
        db.session.add(pred_history)
        db.session.commit()
        
        logger.info(f"Prediction made for user {user_id}: {risk_category} ({risk_percentage}%)")
        
        # Generate health tips
        health_tips = smart_assistant.get_health_tips(risk_percentage, risk_category, clinical_data)
        
        return jsonify({
            'success': True,
            'prediction_id': pred_history.id,
            'risk_percentage': risk_percentage,
            'risk_category': risk_category,
            'prediction': 'Disease Likely' if prediction == 1 else 'No Disease',
            'explanation': risk_explanation,
            'health_tips': health_tips,
            'feature_importance': dict(list(feature_importance_dict.items())[:5])
        }), 200
    
    except Exception as e:
        logger.error(f"Prediction error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


@app.route('/predict/smart', methods=['POST'])
def predict_smart():
    """Smart prediction with lifestyle questions"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Please login first'}), 401
        
        data = request.get_json()
        
        # Process smart input
        smart_data = {
            'lifestyle_data': data.get('lifestyle', {}),
            'symptom_data': data.get('symptoms', {}),
            'medical_history_data': data.get('medical_history', {}),
            'age': float(data.get('age', 50))
        }
        
        # Get complete data with estimates
        complete_data = smart_assistant.process_smart_input(smart_data)
        
        # Convert to feature format
        clinical_data = {}
        for i, feature in enumerate(feature_names):
            clinical_data[feature] = complete_data.get(feature, 0)
        
        # Make prediction
        input_array = np.array([clinical_data[f] for f in feature_names]).reshape(1, -1)
        input_scaled = scaler.transform(input_array)
        
        prediction = model.predict(input_scaled)[0]
        probabilities = model.predict_proba(input_scaled)[0]
        risk_percentage = round(probabilities[1] * 100, 2)
        
        # Determine risk category
        if risk_percentage < 30:
            risk_category = 'Low'
        elif risk_percentage < 70:
            risk_category = 'Medium'
        else:
            risk_category = 'High'
        
        return jsonify({
            'success': True,
            'risk_percentage': risk_percentage,
            'risk_category': risk_category,
            'estimated_values': complete_data
        }), 200
    
    except Exception as e:
        logger.error(f"Smart prediction error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ====================
# IMAGE ANALYSIS ROUTES
# ====================

@app.route('/analyze-image', methods=['POST'])
def analyze_image():
    """Analyze medical image"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Please login first'}), 401
        
        user_id = session['user_id']
        
        if 'image' not in request.files:
            return jsonify({'success': False, 'message': 'No image provided'}), 400
        
        file = request.files['image']
        image_type = request.form.get('image_type', 'Generic')
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        # Save file temporarily
        if not os.path.exists('uploads'):
            os.makedirs('uploads')
        
        filename = secure_filename(file.filename)
        filepath = os.path.join('uploads', f"{user_id}_{datetime.now().timestamp()}_{filename}")
        file.save(filepath)
        
        # Analyze image
        analysis = image_analyzer.analyze_medical_image(filepath, image_type)
        
        # Save to database
        medical_record = MedicalRecord(
            user_id=user_id,
            image_filename=filename,
            image_path=filepath,
            image_type=image_type,
            abnormality_detected=analysis.get('abnormality_detected', False),
            confidence_score=analysis.get('confidence_score', 0),
            analysis_result='\n'.join(analysis.get('findings', [])),
            analysis_json=json.dumps(analysis)
        )
        
        db.session.add(medical_record)
        db.session.commit()
        
        logger.info(f"Image analyzed for user {user_id}: {image_type}")
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'record_id': medical_record.id
        }), 200
    
    except Exception as e:
        logger.error(f"Image analysis error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ====================
# DASHBOARD & HISTORY ROUTES
# ====================

@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    # Get recent predictions
    predictions = PredictionHistory.query.filter_by(user_id=user_id).order_by(
        PredictionHistory.created_at.desc()
    ).limit(10).all()
    
    # Get statistics
    stats = {
        'total_predictions': PredictionHistory.query.filter_by(user_id=user_id).count(),
        'high_risk_count': PredictionHistory.query.filter_by(user_id=user_id, risk_category='High').count(),
        'medical_records': MedicalRecord.query.filter_by(user_id=user_id).count()
    }
    
    return render_template('dashboard.html', user=user, predictions=predictions, stats=stats)


@app.route('/api/predictions')
def get_predictions():
    """Get user's prediction history"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    user_id = session['user_id']
    predictions = PredictionHistory.query.filter_by(user_id=user_id).order_by(
        PredictionHistory.created_at.desc()
    ).all()
    
    return jsonify({
        'success': True,
        'predictions': [p.to_dict() for p in predictions]
    }), 200


@app.route('/prediction/<int:pred_id>')
def view_prediction(pred_id):
    """View specific prediction"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    prediction = PredictionHistory.query.filter_by(id=pred_id, user_id=user_id).first()
    
    if not prediction:
        return redirect(url_for('dashboard'))
    
    return render_template('prediction_detail.html', prediction=prediction)


@app.route('/api/prediction/<int:pred_id>/report')
def download_report(pred_id):
    """Download prediction report as PDF"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Not logged in'}), 401
        
        user_id = session['user_id']
        prediction = PredictionHistory.query.filter_by(id=pred_id, user_id=user_id).first()
        
        if not prediction:
            return jsonify({'success': False, 'message': 'Prediction not found'}), 404
        
        user = User.query.get(user_id)
        
        # Prepare data
        user_data = user.to_dict()
        prediction_data = {
            'risk_percentage': prediction.risk_percentage,
            'risk_category': prediction.risk_category,
            'prediction_result': prediction.prediction_result,
            'model_name': prediction.model_name,
            'input_mode': prediction.input_mode
        }
        
        clinical_data = {
            'age': prediction.age,
            'sex': prediction.sex,
            'chest_pain_type': prediction.chest_pain_type,
            'resting_bp': prediction.resting_bp,
            'cholesterol': prediction.cholesterol
        }
        
        feature_importance = json.loads(prediction.feature_importance_json) if prediction.feature_importance_json else {}
        
        # Generate PDF
        risk_explanation = SmartAssistant.get_risk_explanation(clinical_data, feature_importance)
        health_tips = smart_assistant.get_health_tips(prediction.risk_percentage, prediction.risk_category, clinical_data)
        
        pdf_buffer = report_generator.generate_report(
            user_data=user_data,
            prediction_data=prediction_data,
            clinical_data=clinical_data,
            feature_importance_dict=feature_importance,
            risk_explanation=risk_explanation,
            health_tips=health_tips
        )
        
        filename = f"Heart_Disease_Report_{pred_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        logger.error(f"Report generation error: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ====================
# API & UTILITY ROUTES
# ====================

@app.route('/api/model-info')
def get_model_info():
    """Get model information"""
    if not model_metadata:
        return jsonify({'success': False, 'message': 'Model not loaded'}), 500
    
    return jsonify({
        'success': True,
        'model_name': model_metadata['model_name'],
        'features': model_metadata['features'],
        'training_date': model_metadata['training_date'],
        'performance': model_metadata['performance'],
        'feature_count': model_metadata['feature_count']
    }), 200


@app.route('/api/feature-importance')
def get_feature_importance():
    """Get feature importance for visualization"""
    if not feature_importance_dict:
        return jsonify({'success': False, 'message': 'Feature importance not available'}), 500
    
    # Sort and limit to top 10
    sorted_features = sorted(feature_importance_dict.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return jsonify({
        'success': True,
        'feature_importance': dict(sorted_features)
    }), 200


@app.route('/api/health-check')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'database_connected': True,
        'timestamp': datetime.now().isoformat()
    }), 200


# ====================
# ERROR HANDLERS
# ====================

@app.errorhandler(404)
def not_found(e):
    """404 error handler"""
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    """500 error handler"""
    logger.error(f"Internal server error: {str(e)}")
    return render_template('errors/500.html'), 500


# ====================
# INITIALIZATION & RUN
# ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(
        debug=app.config['DEBUG'],
        host='0.0.0.0',
        port=5000,
        use_reloader=False
    )