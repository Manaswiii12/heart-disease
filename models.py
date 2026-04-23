from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import secrets

db = SQLAlchemy()

class User(db.Model):
    """User model for authentication and profile management"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(120))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    medical_history = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    predictions = db.relationship('PredictionHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    medical_records = db.relationship('MedicalRecord', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'age': self.age,
            'gender': self.gender,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PredictionHistory(db.Model):
    """Store prediction results and patient data"""
    __tablename__ = 'prediction_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Clinical features
    age = db.Column(db.Float)
    sex = db.Column(db.Integer)  # 0: Female, 1: Male
    chest_pain_type = db.Column(db.Integer)  # 0-3
    resting_bp = db.Column(db.Float)
    cholesterol = db.Column(db.Float)
    fasting_blood_sugar = db.Column(db.Integer)  # 0 or 1
    rest_ecg = db.Column(db.Integer)  # 0-2
    max_heart_rate = db.Column(db.Float)
    exercise_induced_angina = db.Column(db.Integer)  # 0 or 1
    st_depression = db.Column(db.Float)
    st_slope = db.Column(db.Integer)  # 0-2
    num_major_vessels = db.Column(db.Integer)  # 0-3
    thalassemia = db.Column(db.Integer)  # 0-3
    
    # Prediction results
    prediction_result = db.Column(db.Integer)  # 0: No disease, 1: Disease present
    risk_percentage = db.Column(db.Float)
    risk_category = db.Column(db.String(20))  # Low, Medium, High
    
    # Feature importance
    feature_importance_json = db.Column(db.Text)  # JSON string
    
    # Input mode
    input_mode = db.Column(db.String(20))  # 'manual', 'smart', 'image'
    
    # Model used
    model_name = db.Column(db.String(50))
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'age': self.age,
            'sex': self.sex,
            'chest_pain_type': self.chest_pain_type,
            'resting_bp': self.resting_bp,
            'cholesterol': self.cholesterol,
            'prediction_result': self.prediction_result,
            'risk_percentage': self.risk_percentage,
            'risk_category': self.risk_category,
            'input_mode': self.input_mode,
            'model_name': self.model_name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'feature_importance_json': self.feature_importance_json
        }


class MedicalRecord(db.Model):
    """Store uploaded medical images and analysis results"""
    __tablename__ = 'medical_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Image information
    image_filename = db.Column(db.String(255))
    image_path = db.Column(db.String(500))
    image_type = db.Column(db.String(50))  # ECG, X-ray, CT, MRI, etc.
    
    # Analysis results
    abnormality_detected = db.Column(db.Boolean, default=False)
    confidence_score = db.Column(db.Float)
    analysis_result = db.Column(db.Text)
    analysis_json = db.Column(db.Text)  # Detailed analysis
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'image_type': self.image_type,
            'abnormality_detected': self.abnormality_detected,
            'confidence_score': self.confidence_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class ChatSession(db.Model):
    """Store chat history with smart assistant"""
    __tablename__ = 'chat_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    session_token = db.Column(db.String(100), unique=True, default=lambda: secrets.token_urlsafe(32))
    
    messages = db.relationship('ChatMessage', backref='session', lazy=True, cascade='all, delete-orphan')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ChatMessage(db.Model):
    """Store individual chat messages"""
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    
    message_type = db.Column(db.String(10))  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    message_metadata = db.Column(db.Text)  # JSON metadata
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
