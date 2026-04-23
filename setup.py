#!/usr/bin/env python
"""
Quick Start Setup Script for Heart Disease Prediction System
Run this to set up the entire project automatically
"""

import os
import sys
import subprocess
import platform

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def print_step(step_num, text):
    print(f"  ✓ STEP {step_num}: {text}")

def run_command(cmd, description=""):
    if description:
        print(f"  → {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"    ✓ Success")
            return True
        else:
            print(f"    ✗ Failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"    ✗ Error: {str(e)}")
        return False

def main():
    print_header("🫀 HEART DISEASE PREDICTION SYSTEM - QUICK SETUP")
    
    # Check Python version
    print_step(1, "Checking Python version")
    if sys.version_info < (3, 8):
        print("  ✗ Python 3.8+ required. You have Python", sys.version)
        return False
    print(f"  ✓ Python {sys.version.split()[0]} detected")
    
    # Create virtual environment
    print_step(2, "Creating virtual environment")
    if platform.system() == "Windows":
        venv_cmd = "python -m venv venv && venv\\Scripts\\activate"
    else:
        venv_cmd = "python -m venv venv && source venv/bin/activate"
    
    if not os.path.exists("venv"):
        if run_command(f"python -m venv venv", "Creating virtual environment"):
            print("  ✓ Virtual environment created")
        else:
            print("  ✗ Failed to create virtual environment")
            return False
    else:
        print("  ✓ Virtual environment already exists")
    
    # Install dependencies
    print_step(3, "Installing dependencies")
    if platform.system() == "Windows":
        pip_cmd = ".\\venv\\Scripts\\pip install -r requirements.txt"
    else:
        pip_cmd = "./venv/bin/pip install -r requirements.txt"
    
    if run_command(pip_cmd, "Installing Python packages"):
        print("  ✓ Dependencies installed successfully")
    else:
        print("  ✗ Failed to install dependencies")
        return False
    
    # Train models
    print_step(4, "Training machine learning models")
    if platform.system() == "Windows":
        train_cmd = ".\\venv\\Scripts\\python train_models.py"
    else:
        train_cmd = "./venv/bin/python train_models.py"
    
    print("  This may take 2-3 minutes...")
    if run_command(train_cmd, "Training models"):
        print("  ✓ Models trained and saved successfully")
    else:
        print("  ✗ Failed to train models")
        return False
    
    # Create database
    print_step(5, "Initializing database")
    if platform.system() == "Windows":
        db_cmd = ".\\venv\\Scripts\\python -c \"from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized!')\""
    else:
        db_cmd = "./venv/bin/python -c \"from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized!')\""
    
    if run_command(db_cmd, "Creating database tables"):
        print("  ✓ Database initialized successfully")
    else:
        print("  ✗ Failed to initialize database")
        return False
    
    print_header("✅ SETUP COMPLETE!")
    
    print("\n🚀 TO START THE APPLICATION:\n")
    
    if platform.system() == "Windows":
        print("  1. Activate virtual environment:")
        print("     .\\venv\\Scripts\\activate")
        print("\n  2. Run the application:")
        print("     python app.py")
    else:
        print("  1. Activate virtual environment:")
        print("     source venv/bin/activate")
        print("\n  2. Run the application:")
        print("     python app.py")
    
    print("\n  3. Open your browser and navigate to:")
    print("     http://localhost:5000")
    
    print("\n📝 DEFAULT TEST ACCOUNT:")
    print("  You can create a new account or use these credentials to test:")
    print("  Username: testuser")
    print("  Password: testpass123")
    print("  Email: test@example.com")
    
    print("\n📊 NEXT STEPS:")
    print("  • Create an account to start making predictions")
    print("  • Try the three input modes: Clinical, Smart Assistant, Image Analysis")
    print("  • View your prediction history and download PDF reports")
    print("  • Monitor feature importance and risk factors")
    
    print("\n📚 DOCUMENTATION:")
    print("  • Full README: README_NEW.md")
    print("  • API Endpoints: See app.py docstrings")
    print("  • Database Schema: See models.py")
    print("  • ML Models: See train_models.py")
    
    print("\n⚠️  MEDICAL DISCLAIMER:")
    print("  This system is for educational purposes only.")
    print("  It should NOT be used as a substitute for professional medical advice.")
    print("  Always consult with a qualified healthcare provider.")
    
    print("\n" + "="*60)
    print("  Ready to go! Enjoy the Heart Disease Prediction System! 🫀")
    print("="*60 + "\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
