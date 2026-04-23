# 🫀 Advanced AI-Powered Heart Disease Prediction System

A comprehensive, production-ready web application for heart disease risk assessment using machine learning, medical image analysis, and an intelligent assistant.

## 🌟 Features

### Core AI/ML System
- **Multiple ML Models**: Random Forest, Logistic Regression, SVM trained on extensive cardiac datasets
- **Model Comparison**: Automatic selection of best-performing model
- **Risk Percentage Output**: 0-100% risk assessment with 3-tier classification (Low/Medium/High)
- **Explainable AI**: Feature importance visualization showing which factors influenced prediction

### User Input System - 3 Modes
1. **Clinical Input**: Direct entry of medical parameters (BP, cholesterol, heart rate, etc.)
2. **Smart Assistant**: Lifestyle-based questions with AI-powered value estimation
3. **Medical Image Analysis**: Upload and analyze ECG, X-ray, CT, MRI scans

### Database & Authentication
- User registration and login system
- Secure password hashing (PBKDF2)
- Complete prediction history tracking
- Medical image and analysis record storage
- SQLite/MySQL compatible

### Visualization & Reporting
- **Risk Gauge**: Visual risk percentage meter
- **Charts & Graphs**: 
  - Bar charts for feature contribution
  - Line graphs for patient history
- **PDF Reports**: Downloadable comprehensive health reports
- **Dashboard**: Complete prediction history with statistics

### Explainable AI Module
- Feature importance percentages
- Risk factor analysis
- Personalized health recommendations
- Explanation text generation

### Advanced Features
- **Risk Categorization**: Low (0-30%), Medium (30-70%), High (70-100%)
- **Smart Chatbot Assistant**: Helps fill forms, suggests values, provides health tips
- **Personalized Recommendations**: Diet, exercise, and lifestyle suggestions
- **Health Tips Generator**: Based on individual risk profile
- **Downloadable Reports**: Professional PDF export

### Modern UI/UX
- Responsive Bootstrap 5 design
- Gradient theme with professional styling
- Sidebar navigation with tabs
- Mobile-friendly interface
- Real-time chart updates
- Smooth animations and transitions

### Deployment Ready
- Flask backend with SQLAlchemy ORM
- Docker support
- Gunicorn production server ready
- Environment configuration management
- Comprehensive logging

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager
- Git

### Installation

1. **Clone or Extract the Repository**
```bash
cd heart-disease
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
# or
source venv/bin/activate  # On Linux/Mac
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Train ML Models**
```bash
python train_models.py
```
This will:
- Load the dataset from `data/heart.csv`
- Train all 3 models
- Compare performance
- Select the best model
- Save models to `saved_model/`
- Generate analysis visualizations

5. **Initialize Database**
```bash
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

6. **Run the Application**
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📋 Project Structure

```
heart-disease/
├── app.py                      # Main Flask application
├── models.py                   # Database models (SQLAlchemy)
├── config.py                   # Configuration settings
├── train_models.py             # ML model training script
├── smart_assistant.py          # Smart input assistance system
├── image_analyzer.py           # Medical image analysis
├── pdf_generator.py            # PDF report generation
│
├── templates/
│   ├── base.html              # Base layout template
│   ├── index.html             # Home page
│   ├── dashboard.html         # Main dashboard with all features
│   ├── prediction_detail.html # Individual prediction details
│   ├── auth/
│   │   ├── login.html         # Login page
│   │   └── signup.html        # Registration page
│   └── errors/
│       ├── 404.html           # 404 error page
│       └── 500.html           # 500 error page
│
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   └── js/
│       └── main.js            # Frontend JavaScript
│
├── data/
│   └── heart.csv              # Training dataset
│
├── saved_model/               # Trained models & metadata
│   ├── model.pkl              # Best ML model
│   ├── scaler.pkl             # Feature scaler
│   ├── feature_importance.pkl # Feature importance dict
│   ├── feature_names.json     # Feature names list
│   └── metadata.json          # Model metadata
│
├── uploads/                   # Medical image uploads
├── results/                   # Analysis results
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🔧 Configuration

### Environment Variables
```bash
export FLASK_ENV=development    # development or production
export DATABASE_URL=sqlite:///heart_disease.db
export SECRET_KEY=your-secret-key-here
```

### Config Files
Edit `config.py` to customize:
- Database URI
- Session settings
- Upload folder size limits
- Model paths

## 📊 Using the Application

### 1. Create Account
- Navigate to Sign Up page
- Enter username, email, password
- Click "Create Account"

### 2. Clinical Prediction (Mode 1)
1. Go to Dashboard → "New Prediction" tab
2. Enter your clinical data
3. Click "Get Prediction"
4. View results with risk percentage and recommendations

### 3. Smart Assistant (Mode 2)
1. Go to Dashboard → "Smart Assistant" tab
2. Answer lifestyle and health questions
3. System automatically estimates missing clinical values
4. Get prediction with minimal data entry

### 4. Medical Image Analysis (Mode 3)
1. Go to Dashboard → "Image Analysis" tab
2. Select image type (ECG, X-ray, CT, MRI)
3. Upload medical image
4. View analysis results and abnormality detection

### 5. View History & Reports
- Dashboard shows all past predictions
- Click "View Details" for full analysis
- Click "Download PDF" for comprehensive report

## 🤖 Machine Learning Models

### Models Compared
1. **Random Forest** - Ensemble method
2. **Logistic Regression** - Linear baseline model
3. **Support Vector Machine (SVM)** - Kernel-based classifier

### Model Performance Metrics
- Accuracy, Precision, Recall
- F1-Score
- ROC-AUC Score
- Cross-validation Score

## 🖼️ Medical Image Analysis

### Supported Image Types
- ECG (Electrocardiogram)
- X-ray (Chest X-ray)
- CT (Computed tomography)
- MRI (Magnetic resonance imaging)

### Analysis Features
- Image preprocessing
- Abnormality detection
- Confidence scoring
- Detailed findings and recommendations

## 🛡️ Security Features

- Password hashing using PBKDF2
- Session management
- CSRF protection
- Input validation
- SQL injection prevention

## 📱 Main API Endpoints

### Authentication
- `POST /auth/signup` - User registration
- `POST /auth/login` - User login
- `/auth/logout` - User logout

### Predictions
- `POST /predict` - Make clinical prediction
- `POST /predict/smart` - Smart assistant prediction
- `GET /api/predictions` - Get prediction history

### Image Analysis
- `POST /analyze-image` - Analyze medical image

### Information
- `GET /api/model-info` - Get model information
- `GET /api/feature-importance` - Get feature importance

## 🌐 Deployment

### Heroku
```bash
git push heroku main
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

## 📄 Medical Disclaimer

**IMPORTANT**: This system is for educational and informational purposes only. It should NOT be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult with a qualified healthcare provider.

---

**Version**: 1.0.0  
**Status**: Production Ready ✅
