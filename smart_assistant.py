"""
Smart Input Assistant
Helps users who don't know their medical values by asking simple questions
and automatically estimating missing values using AI logic
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path

class SmartAssistant:
    """Smart assistant to help users provide medical information"""
    
    def __init__(self):
        self.lifestyle_questions = {
            'physical_activity': 'How would you rate your physical activity? (1=Sedentary, 2=Light, 3=Moderate, 4=Active)',
            'smoking': 'Do you smoke? (0=Never, 1=Former, 2=Current)',
            'alcohol': 'How often do you consume alcohol? (0=Never, 1=Rarely, 2=Sometimes, 3=Regularly)',
            'stress': 'How would you rate your stress level? (1=Low, 2=Moderate, 3=High)',
            'sleep': 'Average hours of sleep per night? (1-8)',
            'diet': 'How healthy is your diet? (1=Poor, 2=Fair, 3=Good, 4=Excellent)',
            'weight_category': 'Weight category? (1=Underweight, 2=Normal, 3=Overweight, 4=Obese)',
        }
        
        self.symptom_questions = {
            'chest_pain': 'Do you experience chest pain or discomfort? (0=None, 1=Typical, 2=Atypical, 3=Asymptomatic)',
            'fatigue': 'Do you experience unusual fatigue? (Yes=1, No=0)',
            'breathlessness': 'Do you experience shortness of breath? (Yes=1, No=0)',
            'palpitations': 'Do you experience heart palpitations? (Yes=1, No=0)',
            'dizziness': 'Do you experience dizziness or lightheadedness? (Yes=1, No=0)',
        }
        
        self.medical_history_questions = {
            'diabetes': 'Do you have diabetes? (Yes=1, No=0)',
            'hypertension': 'Do you have high blood pressure/hypertension? (Yes=1, No=0)',
            'family_history': 'Does your family have history of heart disease? (Yes=1, No=0)',
            'cholesterol': 'Has your cholesterol been high? (Yes=1, No=0)',
        }
    
    def estimate_from_lifestyle(self, responses):
        """Estimate clinical values from lifestyle questions"""
        estimates = {}
        
        # Estimate resting BP based on activity and stress
        activity = responses.get('physical_activity', 2)
        stress = responses.get('stress', 2)
        
        # Higher activity = lower BP, higher stress = higher BP
        base_bp = 120
        bp_adjustment = (activity - 2) * -5  # Activity decreases BP
        bp_adjustment += (stress - 2) * 8    # Stress increases BP
        estimates['resting_bp'] = max(90, min(160, base_bp + bp_adjustment))
        
        # Estimate cholesterol based on diet and weight
        diet = responses.get('diet', 2)
        weight_cat = responses.get('weight_category', 2)
        
        base_chol = 200
        chol_adjustment = (5 - diet) * 20   # Poor diet = higher cholesterol
        chol_adjustment += (weight_cat - 2) * 30  # Obesity = higher cholesterol
        estimates['cholesterol'] = max(130, min(300, base_chol + chol_adjustment))
        
        # Estimate max heart rate (220 - age for general formula)
        # Will be calculated with age later
        
        # Estimate fasting blood sugar based on weight and lifestyle
        fbs = 0
        if weight_cat >= 3 or responses.get('diabetes', 0) == 1:
            fbs = 1
        estimates['fasting_blood_sugar'] = fbs
        
        return estimates
    
    def estimate_from_symptoms(self, responses):
        """Estimate chest pain type from symptom responses"""
        estimates = {}
        
        chest_pain = responses.get('chest_pain', 0)
        estimates['chest_pain_type'] = min(3, int(chest_pain))
        
        # Calculate angina indicator
        fatigue = responses.get('fatigue', 0)
        breathlessness = responses.get('breathlessness', 0)
        palpitations = responses.get('palpitations', 0)
        
        symptom_score = fatigue + breathlessness + palpitations
        estimates['exercise_induced_angina'] = 1 if symptom_score >= 2 else 0
        
        return estimates
    
    def estimate_from_medical_history(self, responses):
        """Estimate clinical values from medical history"""
        estimates = {}
        
        hypertension = responses.get('hypertension', 0)
        cholesterol_high = responses.get('cholesterol', 0)
        
        # Adjust estimates based on medical conditions
        if hypertension == 1:
            estimates['resting_bp_adjustment'] = 15
        
        if cholesterol_high == 1:
            estimates['cholesterol_adjustment'] = 40
        
        return estimates
    
    def generate_missing_value_estimates(self, provided_data, age=None):
        """
        Generate estimates for missing values using rules-based logic
        
        Args:
            provided_data: dict with any values the user provided
            age: user's age (required for some calculations)
        
        Returns:
            dict with estimates for missing values
        """
        estimates = {}
        
        # Estimate max heart rate based on age
        if age:
            # Standard formula: 220 - age
            # Adjusted for fitness level
            fitness_level = provided_data.get('physical_activity', 2)
            # Fitter people can reach higher HR
            max_hr = 220 - age
            max_hr += (fitness_level - 2) * 5
            estimates['max_heart_rate'] = max(140, min(200, max_hr))
        
        # ST Depression - usually 0 if no symptoms
        if 'st_depression' not in provided_data:
            symptom_score = (provided_data.get('fatigue', 0) + 
                            provided_data.get('breathlessness', 0) +
                            provided_data.get('palpitations', 0))
            estimates['st_depression'] = min(4.0, symptom_score * 0.5)
        
        # ST Slope - estimated from chest pain type
        cp_type = provided_data.get('chest_pain_type', 0)
        if 'st_slope' not in provided_data:
            # Normal slope if no severe symptoms
            estimates['st_slope'] = 1 if cp_type <= 1 else 2
        
        # Num major vessels - based on symptoms
        if 'num_major_vessels' not in provided_data:
            symptom_severity = provided_data.get('exercise_induced_angina', 0)
            estimates['num_major_vessels'] = min(3, symptom_severity)
        
        # Thalassemia type - default to normal if not specified
        if 'thalassemia' not in provided_data:
            estimates['thalassemia'] = 3  # Normal
        
        # REST ECG - based on medical history
        if 'rest_ecg' not in provided_data:
            hypertension = provided_data.get('hypertension', 0)
            estimates['rest_ecg'] = 1 if hypertension == 1 else 0
        
        return estimates
    
    def process_smart_input(self, user_input_dict):
        """
        Process smart input and fill in missing values
        
        Args:
            user_input_dict: dict with user-provided values
        
        Returns:
            Complete feature vector with estimates for missing values
        """
        complete_data = user_input_dict.copy()
        
        # Get estimates
        if 'lifestyle_data' in user_input_dict:
            lifestyle_ests = self.estimate_from_lifestyle(user_input_dict['lifestyle_data'])
            complete_data.update(lifestyle_ests)
        
        if 'symptom_data' in user_input_dict:
            symptom_ests = self.estimate_from_symptoms(user_input_dict['symptom_data'])
            complete_data.update(symptom_ests)
        
        if 'medical_history_data' in user_input_dict:
            history_ests = self.estimate_from_medical_history(user_input_dict['medical_history_data'])
            complete_data.update(history_ests)
        
        # Fill remaining missing values
        age = user_input_dict.get('age')
        missing_ests = self.generate_missing_value_estimates(complete_data, age)
        complete_data.update(missing_ests)
        
        return complete_data
    
    def get_health_tips(self, risk_percentage, risk_category, features_dict):
        """Generate personalized health tips based on prediction"""
        tips = {
            'diet': [],
            'exercise': [],
            'lifestyle': [],
            'medical': []
        }
        
        # High risk tips
        if risk_category == 'High':
            tips['medical'].append('⚠️ URGENT: Consult a cardiologist immediately')
            tips['medical'].append('Schedule a comprehensive heart checkup')
            tips['medical'].append('Consider ECG and stress tests')
        
        # Cholesterol tips
        cholesterol = features_dict.get('cholesterol', 200)
        if cholesterol > 240:
            tips['diet'].append('Reduce saturated fat and cholesterol intake')
            tips['diet'].append('Increase fiber-rich foods (oats, beans, vegetables)')
            tips['diet'].append('Consider plant-based options')
        
        # Blood pressure tips
        bp = features_dict.get('resting_bp', 120)
        if bp > 140:
            tips['lifestyle'].append('Reduce salt intake to less than 1500mg/day')
            tips['lifestyle'].append('Limit alcohol consumption')
            tips['lifestyle'].append('Practice stress management techniques')
        
        # Exercise tips
        tips['exercise'].append('Aim for 150 minutes of moderate aerobic activity per week')
        tips['exercise'].append('Include strength training 2 days per week')
        tips['exercise'].append('Start slowly if sedentary; consult doctor before intense exercise')
        
        # General lifestyle
        if risk_category in ['Medium', 'High']:
            tips['lifestyle'].append('Maintain healthy weight (BMI 18.5-24.9)')
            tips['lifestyle'].append('Get 7-9 hours of sleep daily')
            tips['lifestyle'].append('Manage stress through meditation or yoga')
            tips['lifestyle'].append('Quit smoking if applicable')
        
        return tips
    
    @staticmethod
    def get_risk_explanation(features_dict, feature_importance_dict=None):
        """Generate explanation text for the prediction"""
        explanations = []
        
        # Analyze high-risk factors
        high_risk_factors = []
        
        if features_dict.get('age', 0) > 60:
            high_risk_factors.append(f"Age ({features_dict['age']} years) - Strong risk factor")
        
        if features_dict.get('cholesterol', 200) > 240:
            high_risk_factors.append(f"High cholesterol ({features_dict['cholesterol']} mg/dL)")
        
        if features_dict.get('resting_bp', 120) > 140:
            high_risk_factors.append(f"High blood pressure ({features_dict['resting_bp']} mmHg)")
        
        if features_dict.get('fasting_blood_sugar', 0) == 1:
            high_risk_factors.append("Elevated fasting blood sugar (Diabetes indicator)")
        
        if features_dict.get('exercise_induced_angina', 0) == 1:
            high_risk_factors.append("Exercise-induced chest pain/angina detected")
        
        if features_dict.get('chest_pain_type', 0) > 1:
            high_risk_factors.append("Significant chest pain symptoms")
        
        if high_risk_factors:
            explanations.append("Key risk factors identified:")
            for factor in high_risk_factors[:3]:  # Top 3 factors
                explanations.append(f"  • {factor}")
        
        return "\n".join(explanations) if explanations else "Most clinical parameters are within normal range."


# Example usage for chat integration
SMART_RESPONSES = {
    'healthy_lifestyle': "That's great! A healthy lifestyle significantly reduces heart disease risk.",
    'needs_improvement': "There's room for improvement in your lifestyle choices. Even small changes can help reduce risk.",
    'high_risk_habits': "These habits are concerning. Making changes now can greatly improve your health outcomes.",
    'normal_bp': "Your blood pressure is in a healthy range.",
    'elevated_bp': "Your blood pressure is elevated. Consider consulting with a doctor.",
    'high_chol': "Your cholesterol level is high. Diet and medication might be needed.",
    'normal_chol': "Your cholesterol is in a healthy range.",
}
