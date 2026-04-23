"""
PDF Report Generator
Creates professional, downloadable heart disease prediction reports
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak, KeepTogether
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from datetime import datetime
from io import BytesIO
import json

class ReportGenerator:
    """Generate professional PDF reports for heart disease predictions"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#E74C3C'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold',
            borderColor=colors.HexColor('#E74C3C'),
            borderWidth=1,
            borderPadding=5
        ))
        
        self.styles.add(ParagraphStyle(
            name='HighRisk',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#C0392B'),
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='LowRisk',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#27AE60'),
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='MediumRisk',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#F39C12'),
            fontName='Helvetica-Bold'
        ))
    
    def get_risk_color(self, risk_category):
        """Get color based on risk category"""
        if risk_category == 'High':
            return colors.HexColor('#C0392B')
        elif risk_category == 'Medium':
            return colors.HexColor('#F39C12')
        else:
            return colors.HexColor('#27AE60')
    
    def create_header(self, doc_title="Heart Disease Prediction Report"):
        """Create header section"""
        elements = []
        
        # Title
        title = Paragraph(
            "❤️ " + doc_title,
            self.styles['CustomTitle']
        )
        elements.append(title)
        
        # Subtitle with timestamp
        timestamp = datetime.now().strftime("%B %d, %Y at %H:%M:%S")
        subtitle = Paragraph(
            f"<i>Generated on {timestamp}</i>",
            self.styles['Normal']
        )
        elements.append(subtitle)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def create_patient_info_section(self, user_data, prediction_data):
        """Create patient information section"""
        elements = []
        
        heading = Paragraph("Patient Information", self.styles['CustomHeading'])
        elements.append(heading)
        
        # Patient details table
        patient_info = [
            ['Full Name', user_data.get('full_name', 'N/A')],
            ['Email', user_data.get('email', 'N/A')],
            ['Age', str(prediction_data.get('age', 'N/A')) + ' years'],
            ['Gender', 'Male' if prediction_data.get('sex') == 1 else 'Female'],
            ['Report Date', datetime.now().strftime("%B %d, %Y")]
        ]
        
        table = Table(patient_info, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ECF0F1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def create_prediction_section(self, prediction_data, risk_explanation=""):
        """Create prediction results section"""
        elements = []
        
        heading = Paragraph("Prediction Results", self.styles['CustomHeading'])
        elements.append(heading)
        
        risk_cat = prediction_data.get('risk_category', 'Unknown')
        risk_pct = prediction_data.get('risk_percentage', 0)
        model_name = prediction_data.get('model_name', 'ML Model')
        
        # Risk assessment box
        risk_color = self.get_risk_color(risk_cat)
        
        risk_data = [
            ['Risk Category', risk_cat],
            ['Risk Percentage', f"{risk_pct}%"],
            ['Prediction', "Heart Disease Likely" if prediction_data.get('prediction_result') == 1 else "No Heart Disease Detected"],
            ['Model Used', model_name],
            ['Input Mode', prediction_data.get('input_mode', 'Manual').title()]
        ]
        
        table = Table(risk_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ECF0F1')),
            ('BACKGROUND', (1, 0), (1, 0), risk_color),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('TEXTCOLOR', (1, 0), (1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('FONTSIZE', (1, 0), (1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        
        elements.append(table)
        
        # Risk meter (text representation)
        elements.append(Spacer(1, 0.1*inch))
        meter_text = f"{'█' * int(risk_pct/10)}{'░' * (10 - int(risk_pct/10))} {risk_pct}%"
        meter_para = Paragraph(
            f"<font name='Courier' size='11'>{meter_text}</font>",
            self.styles['Normal']
        )
        elements.append(meter_para)
        
        # Risk explanation
        if risk_explanation:
            elements.append(Spacer(1, 0.15*inch))
            elements.append(Paragraph("Risk Analysis:", self.styles['CustomHeading']))
            explanation = Paragraph(risk_explanation, self.styles['Normal'])
            elements.append(explanation)
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def create_clinical_data_section(self, clinical_data):
        """Create clinical data section"""
        elements = []
        
        heading = Paragraph("Clinical Data", self.styles['CustomHeading'])
        elements.append(heading)
        
        # Clinical parameters table
        data = [['Parameter', 'Value']]
        
        param_names = {
            'age': 'Age (years)',
            'sex': 'Gender (0=F, 1=M)',
            'chest_pain_type': 'Chest Pain Type',
            'resting_bp': 'Resting BP (mmHg)',
            'cholesterol': 'Cholesterol (mg/dL)',
            'fasting_blood_sugar': 'Fasting Blood Sugar',
            'max_heart_rate': 'Max Heart Rate (bpm)',
            'exercise_induced_angina': 'Exercise Angina',
            'st_depression': 'ST Depression',
            'st_slope': 'ST Slope',
            'num_major_vessels': 'Major Vessels',
            'thalassemia': 'Thalassemia Type'
        }
        
        for key, label in param_names.items():
            if key in clinical_data:
                value = clinical_data[key]
                if isinstance(value, float):
                    value = f"{value:.2f}"
                data.append([label, str(value)])
        
        if len(data) > 1:  # If we have data
            table = Table(data, colWidths=[3*inch, 3*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495E')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ECF0F1')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            
            elements.append(table)
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def create_feature_importance_section(self, feature_importance_dict):
        """Create feature importance section"""
        elements = []
        
        if not feature_importance_dict or len(feature_importance_dict) == 0:
            return elements
        
        heading = Paragraph("Feature Importance Analysis", self.styles['CustomHeading'])
        elements.append(heading)
        
        # Get top 10 features
        sorted_features = sorted(feature_importance_dict.items(), key=lambda x: x[1], reverse=True)[:10]
        
        data = [['Feature', 'Importance %', 'Visualization']]
        
        for feature, importance in sorted_features:
            bar = '█' * int(importance / 5) + '░' * (20 - int(importance / 5))
            data.append([feature, f"{importance:.2f}%", bar])
        
        table = Table(data, colWidths=[2*inch, 1.5*inch, 2.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('ALIGN', (2, 0), (2, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Courier'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ECF0F1')]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def create_recommendations_section(self, risk_category, health_tips=None):
        """Create recommendations section"""
        elements = []
        
        heading = Paragraph("Recommendations", self.styles['CustomHeading'])
        elements.append(heading)
        
        recommendations = []
        
        if risk_category == 'High':
            recommendations.extend([
                "⚠️ URGENT: Schedule immediate consultation with a cardiologist",
                "• Undergo comprehensive heart evaluation",
                "• Consider ECG, stress test, and cardiac imaging",
                "• Take all prescribed medications regularly",
                "• Avoid strenuous activities pending evaluation",
                "• Maintain detailed symptom log"
            ])
        elif risk_category == 'Medium':
            recommendations.extend([
                "🟡 Schedule a cardiology consultation within 1-2 weeks",
                "• Get baseline heart health tests (ECG, stress test)",
                "• Implement lifestyle modifications immediately",
                "• Monitor blood pressure and cholesterol",
                "• Reduce sodium intake",
                "• Increase physical activity gradually"
            ])
        else:  # Low
            recommendations.extend([
                "✅ Low risk, but continue preventive care",
                "• Maintain healthy lifestyle habits",
                "• Exercise 150 minutes per week (moderate intensity)",
                "• Eat heart-healthy diet (Mediterranean diet recommended)",
                "• Regular health checkups annually",
                "• Manage stress through meditation or yoga"
            ])
        
        if health_tips:
            recommendations.append("\nPersonalized Health Tips:")
            for category, tips in health_tips.items():
                if tips:
                    recommendation_text = "<b>" + category.title() + ":</b> " + ", ".join(tips[:2])
                    recommendations.append("• " + recommendation_text)
        
        for rec in recommendations:
            para = Paragraph(rec, self.styles['Normal'])
            elements.append(para)
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def create_disclaimer_section(self):
        """Create medical disclaimer section"""
        elements = []
        
        elements.append(Spacer(1, 0.1*inch))
        
        disclaimer_text = (
            "<b>IMPORTANT MEDICAL DISCLAIMER:</b><br/>"
            "This report is generated using artificial intelligence and should NOT be used as a substitute for "
            "professional medical advice, diagnosis, or treatment. Always consult with a qualified healthcare provider "
            "for medical concerns. The predictions provided are estimates based on machine learning models and may not "
            "be 100% accurate. Individual results may vary based on multiple factors not captured in this analysis. "
            "In case of chest pain, shortness of breath, or other cardiac symptoms, seek immediate emergency medical attention."
        )
        
        disclaimer = Paragraph(disclaimer_text, self.styles['Normal'])
        
        elements.append(disclaimer)
        
        return elements
    
    def generate_report(self, user_data, prediction_data, clinical_data, 
                       feature_importance_dict=None, risk_explanation="", health_tips=None):
        """
        Generate complete PDF report
        
        Args:
            user_data: User information dict
            prediction_data: Prediction results dict
            clinical_data: Clinical parameters dict
            feature_importance_dict: Feature importance dict
            risk_explanation: Explanation text
            health_tips: Health recommendations dict
        
        Returns:
            BytesIO object containing PDF
        """
        # Create PDF buffer
        pdf_buffer = BytesIO()
        
        # Create document
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch
        )
        
        # Build story
        story = []
        
        # Header
        story.extend(self.create_header())
        
        # Patient info
        story.extend(self.create_patient_info_section(user_data, prediction_data))
        
        # Prediction results
        story.extend(self.create_prediction_section(prediction_data, risk_explanation))
        
        # Clinical data
        story.extend(self.create_clinical_data_section(clinical_data))
        
        # Feature importance
        if feature_importance_dict:
            story.extend(self.create_feature_importance_section(feature_importance_dict))
        
        # Recommendations
        story.extend(self.create_recommendations_section(prediction_data.get('risk_category'), health_tips))
        
        # Disclaimer
        story.extend(self.create_disclaimer_section())
        
        # Build PDF
        doc.build(story)
        
        # Return buffer to beginning
        pdf_buffer.seek(0)
        
        return pdf_buffer
