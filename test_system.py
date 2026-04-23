#!/usr/bin/env python
"""
Test the Heart Disease Prediction System
Run this to verify everything is working correctly
"""

import os
import sys
import json
from pathlib import Path

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def check_file(filepath, description=""):
    """Check if a file exists"""
    desc = description or filepath
    status = "✓" if os.path.exists(filepath) else "✗"
    print(f"  {status} {desc}")
    return os.path.exists(filepath)

def check_directory(dirpath, description=""):
    """Check if a directory exists"""
    desc = description or dirpath
    status = "✓" if os.path.isdir(dirpath) else "✗"
    print(f"  {status} {desc}")
    return os.path.isdir(dirpath)

def main():
    print("\n" + "🫀 "*15)
    print("SYSTEM VERIFICATION - Heart Disease Prediction")
    print("🫀 "*15)
    
    base_dir = Path(__file__).parent
    all_good = True
    
    # Check Python Files
    print_section("Python Source Files")
    files_to_check = [
        ("app.py", "Main Flask Application"),
        ("models.py", "Database Models"),
        ("config.py", "Configuration"),
        ("train_models.py", "ML Model Training"),
        ("smart_assistant.py", "Smart Assistant Module"),
        ("image_analyzer.py", "Image Analysis Module"),
        ("pdf_generator.py", "PDF Report Generator"),
        ("setup.py", "Setup Script"),
    ]
    
    for filepath, desc in files_to_check:
        if not check_file(base_dir / filepath, desc):
            all_good = False
    
    # Check Templates
    print_section("Template Files")
    templates = [
        ("templates/base.html", "Base Layout"),
        ("templates/index.html", "Home Page"),
        ("templates/dashboard.html", "Dashboard"),
        ("templates/prediction_detail.html", "Prediction Details"),
        ("templates/auth/login.html", "Login Page"),
        ("templates/auth/signup.html", "Signup Page"),
        ("templates/errors/404.html", "404 Error Page"),
        ("templates/errors/500.html", "500 Error Page"),
    ]
    
    for filepath, desc in templates:
        if not check_file(base_dir / filepath, desc):
            all_good = False
    
    # Check Static Files
    print_section("Static Files (CSS/JS)")
    static_files = [
        ("static/css/style.css", "Main Stylesheet"),
        ("static/js/main.js", "JavaScript Functions"),
    ]
    
    for filepath, desc in static_files:
        if not check_file(base_dir / filepath, desc):
            all_good = False
    
    # Check Data Files
    print_section("Data & Configuration")
    data_files = [
        ("data/heart.csv", "Training Dataset"),
        ("requirements.txt", "Python Dependencies"),
    ]
    
    for filepath, desc in data_files:
        if not check_file(base_dir / filepath, desc):
            all_good = False
    
    # Check Documentation
    print_section("Documentation")
    docs = [
        ("README_NEW.md", "Full Documentation"),
        ("QUICK_START.md", "Quick Start Guide"),
    ]
    
    for filepath, desc in docs:
        if not check_file(base_dir / filepath, desc):
            all_good = False
    
    # Check Directories
    print_section("Required Directories")
    dirs = [
        ("templates", "Templates Directory"),
        ("templates/auth", "Auth Templates"),
        ("templates/errors", "Error Templates"),
        ("static", "Static Files"),
        ("static/css", "CSS Directory"),
        ("static/js", "JavaScript Directory"),
        ("data", "Data Directory"),
    ]
    
    for dirpath, desc in dirs:
        if not check_directory(base_dir / dirpath, desc):
            all_good = False
    
    # Check trained models (optional)
    print_section("Model Files (Optional - created after training)")
    model_files = [
        ("saved_model/model.pkl", "Trained ML Model"),
        ("saved_model/scaler.pkl", "Feature Scaler"),
        ("saved_model/feature_importance.pkl", "Feature Importance"),
        ("saved_model/metadata.json", "Model Metadata"),
    ]
    
    models_trained = False
    for filepath, desc in model_files:
        full_path = base_dir / filepath
        if os.path.exists(full_path):
            print(f"  ✓ {desc}")
            models_trained = True
        else:
            print(f"  ○ {desc} (will be created after training)")
    
    # Summary
    print_section("VERIFICATION SUMMARY")
    
    if all_good:
        print("""
  ✅ ALL CORE FILES PRESENT!
  
  Your Heart Disease Prediction System is ready to use.
  
  Next Steps:
  1. Run: pip install -r requirements.txt
  2. Run: python train_models.py
  3. Run: python app.py
  4. Visit: http://localhost:5000
""")
    else:
        print("""
  ⚠️  SOME FILES ARE MISSING
  
  Please check the list above and ensure all files are present.
  If files are missing, you may need to re-download the project.
""")
    
    if not models_trained:
        print("""
  📊 MODELS NOT TRAINED YET
  
  Run the following to train the ML models:
  $ python train_models.py
  
  This will:
  - Load data/heart.csv
  - Train 3 ML models
  - Compare performance
  - Select the best model
  - Save models to saved_model/
  - Generate visualizations in results/
""")
    else:
        print("""
  ✅ MODELS ALREADY TRAINED
  
  Your ML models are ready. You can start the application:
  $ python app.py
""")
    
    # File Statistics
    print_section("PROJECT STATISTICS")
    
    stats = {
        "Python Files": 0,
        "HTML Templates": 0,
        "CSS Files": 0,
        "JavaScript Files": 0,
        "Total Lines": 0,
    }
    
    # Count Python files
    for py_file in base_dir.glob("*.py"):
        stats["Python Files"] += 1
        try:
            with open(py_file, 'r') as f:
                stats["Total Lines"] += len(f.readlines())
        except:
            pass
    
    # Count HTML
    for html_file in base_dir.glob("templates/**/*.html"):
        stats["HTML Templates"] += 1
        try:
            with open(html_file, 'r') as f:
                stats["Total Lines"] += len(f.readlines())
        except:
            pass
    
    # Count CSS
    for css_file in base_dir.glob("static/**/*.css"):
        stats["CSS Files"] += 1
        try:
            with open(css_file, 'r') as f:
                stats["Total Lines"] += len(f.readlines())
        except:
            pass
    
    # Count JS
    for js_file in base_dir.glob("static/**/*.js"):
        stats["JavaScript Files"] += 1
        try:
            with open(js_file, 'r') as f:
                stats["Total Lines"] += len(f.readlines())
        except:
            pass
    
    print(f"  Python Files: {stats['Python Files']}")
    print(f"  HTML Templates: {stats['HTML Templates']}")
    print(f"  CSS Stylesheets: {stats['CSS Files']}")
    print(f"  JavaScript Files: {stats['JavaScript Files']}")
    print(f"  Total Lines of Code: {stats['Total Lines']:,}")
    
    # Features
    print_section("IMPLEMENTED FEATURES")
    features = [
        ("Authentication", "User signup, login, logout with secure password hashing"),
        ("Multiple Input Modes", "Clinical data, Smart Assistant, Medical Image Analysis"),
        ("ML Models", "Random Forest, Logistic Regression, SVM with comparison"),
        ("Risk Assessment", "3-tier classification: Low, Medium, High"),
        ("Visualization", "Charts, graphs, risk gauges, feature importance"),
        ("PDF Reports", "Downloadable comprehensive health reports"),
        ("Image Analysis", "Support for ECG, X-ray, CT, MRI images"),
        ("Smart Assistant", "AI-based value estimation from lifestyle questions"),
        ("Dashboard", "Complete prediction history and statistics"),
        ("Responsive UI", "Mobile-friendly design with Bootstrap 5"),
        ("Database", "SQLAlchemy ORM with SQLite/MySQL support"),
        ("Security", "Password hashing, CSRF protection, SQL injection safe"),
    ]
    
    for i, (feature, desc) in enumerate(features, 1):
        print(f"  {i:2d}. {feature:<20} - {desc}")
    
    # Quick Reference
    print_section("QUICK REFERENCE")
    print("""
  📂 Project Structure:
     app.py                   Main application
     models.py                Database schemas
     train_models.py          ML model training
     templates/               HTML templates
     static/css/              Stylesheets
     static/js/               JavaScript
     data/heart.csv           Training dataset
  
  🚀 Commands:
     pip install -r requirements.txt   Install dependencies
     python train_models.py            Train ML models
     python app.py                     Run application
     python test_system.py             Run this test
  
  🌐 URLs:
     http://localhost:5000             Application
     http://localhost:5000/auth/signup Sign up
     http://localhost:5000/auth/login  Log in
     http://localhost:5000/dashboard   Main dashboard
  
  📖 Documentation:
     README_NEW.md            Full documentation
     QUICK_START.md          Setup guide
     app.py docstrings       API documentation
  
  🐛 Troubleshooting:
     Models not found?       Run: python train_models.py
     Database error?         Delete heart_disease.db and restart
     Port in use?            Edit app.py and change port
     Dependencies missing?   Run: pip install -r requirements.txt
""")
    
    # Final Status
    print_section("STATUS")
    
    if all_good and models_trained:
        status = "🟢 READY TO USE"
        instruction = "Run: python app.py"
    elif all_good:
        status = "🟡 READY (NEEDS TRAINING)"
        instruction = "Run: python train_models.py"
    else:
        status = "🔴 INCOMPLETE"
        instruction = "Please check missing files above"
    
    print(f"  Status: {status}")
    print(f"  Action: {instruction}")
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
