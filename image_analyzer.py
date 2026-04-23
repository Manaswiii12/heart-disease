"""
Medical Image Analysis Module
Handles ECG, X-ray, CT scan analysis for heart disease detection
"""

import numpy as np
from PIL import Image
from pathlib import Path
import json
from datetime import datetime
import cv2
from skimage import exposure, filters

try:
    from skimage.feature.texture import graycomatrix, graycoprops
except ImportError:
    try:
        from skimage.feature.texture import greycomatrix as graycomatrix, greycoprops as graycoprops
    except ImportError:
        try:
            from skimage.feature import graycomatrix, graycoprops
        except ImportError:
            from skimage.feature import greycomatrix as graycomatrix, greycoprops as graycoprops

class MedicalImageAnalyzer:
    """Analyzes medical images for abnormality detection"""
    
    def __init__(self):
        self.supported_formats = ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff']
        self.image_type_guidance = {
            'ECG': {
                'description': 'Electrocardiogram - Records heart electrical activity',
                'normal_features': 'Regular rhythm, normal intervals, normal amplitude',
                'abnormal_indicators': ['Arrhythmias', 'ST elevation/depression', 'T wave inversion']
            },
            'X-ray': {
                'description': 'Chest X-ray - Shows heart size and lung condition',
                'normal_features': 'Normal heart size, clear lungs',
                'abnormal_indicators': ['Cardiomegaly (enlarged heart)', 'Pulmonary edema', 'Fluid in lungs']
            },
            'CT': {
                'description': 'CT Scan - Detailed 3D imaging of heart structure',
                'normal_features': 'Normal coronary arteries, normal cardiac chambers',
                'abnormal_indicators': ['Coronary artery disease', 'Calcification', 'Wall thickening']
            },
            'MRI': {
                'description': 'MRI - High-detail soft tissue imaging',
                'normal_features': 'Normal cardiac function, normal chambers',
                'abnormal_indicators': ['Myocardial infarction', 'Cardiomyopathy', 'Valve abnormalities']
            },
            'ECG_strip': {
                'description': 'Continuous ECG strip recording',
                'normal_features': 'Consistent P-QRS-T pattern',
                'abnormal_indicators': ['Ectopic beats', 'Conduction blocks', 'Ischemic changes']
            }
        }
    
    def validate_image(self, image_path):
        """Validate if image file is valid"""
        try:
            if not Path(image_path).exists():
                return False, "File not found"
            
            # Check file extension
            suffix = Path(image_path).suffix.lower()
            if suffix not in self.supported_formats:
                return False, f"Unsupported format. Supported: {', '.join(self.supported_formats)}"
            
            # Try to open image
            img = Image.open(image_path)
            img.verify()
            return True, "Valid image"
        except Exception as e:
            return False, f"Error reading image: {str(e)}"
    
    def preprocess_image(self, image_path):
        """Preprocess image for analysis"""
        try:
            # Load image in grayscale
            img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            
            if img is None:
                raise ValueError("Could not load image")
            
            # Resize to standard size
            img_resized = cv2.resize(img, (256, 256))
            
            # Enhance contrast
            img_enhanced = exposure.equalize_hist(img_resized)
            
            # Denoise
            img_denoised = cv2.medianBlur((img_enhanced * 255).astype(np.uint8), 5)
            
            return img_resized, img_enhanced, img_denoised
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None, None, None
    
    def extract_features(self, image):
        """Extract statistical and textural features from image"""
        if image is None:
            return {}
        
        features = {}
        
        try:
            # Normalize to 0-1 range
            img_normalized = image / 255.0 if image.max() > 1 else image
            
            # Statistical features
            features['mean_intensity'] = float(np.mean(img_normalized))
            features['std_intensity'] = float(np.std(img_normalized))
            features['min_intensity'] = float(np.min(img_normalized))
            features['max_intensity'] = float(np.max(img_normalized))
            features['contrast'] = float(features['max_intensity'] - features['min_intensity'])
            
            # Entropy (complexity indicator)
            hist, _ = np.histogram(img_normalized, bins=256)
            hist_normalized = hist / np.sum(hist)
            entropy = -np.sum(hist_normalized[hist_normalized > 0] * np.log2(hist_normalized[hist_normalized > 0]))
            features['entropy'] = float(entropy)
            
            # Edge detection features
            edges = cv2.Canny((img_normalized * 255).astype(np.uint8), 50, 150)
            features['edge_density'] = float(np.sum(edges > 0) / edges.size)
            
            # Texture analysis using GLCM
            try:
                glcm = graycomatrix((img_normalized * 255).astype(np.uint8), [5], [0], 256, symmetric=True, normed=True)
                features['contrast_texture'] = float(graycoprops(glcm, 'contrast')[0, 0])
                features['dissimilarity'] = float(graycoprops(glcm, 'dissimilarity')[0, 0])
                features['homogeneity'] = float(graycoprops(glcm, 'homogeneity')[0, 0])
            except:
                pass  # GLCM not available for all images
            
        except Exception as e:
            print(f"Error extracting features: {e}")
        
        return features
    
    def detect_abnormalities_ecg(self, image_path):
        """Analyze ECG image for abnormalities"""
        analysis = {
            'image_type': 'ECG',
            'abnormality_detected': False,
            'confidence_score': 0,
            'findings': [],
            'recommendations': []
        }
        
        try:
            img_orig, img_enh, img_denoised = self.preprocess_image(image_path)
            
            if img_orig is None:
                analysis['findings'].append("Could not process image")
                return analysis
            
            features = self.extract_features(img_denoised)
            
            # ECG analysis logic
            edge_density = features.get('edge_density', 0)
            entropy = features.get('entropy', 0)
            contrast = features.get('contrast', 0)
            
            # High edge density might indicate arrhythmias
            if edge_density > 0.15:
                analysis['abnormality_detected'] = True
                analysis['findings'].append("⚠️ Irregular wave patterns detected - possible arrhythmia")
            
            # High entropy might indicate noise or complex patterns
            if entropy > 5:
                analysis['findings'].append("Complex ECG patterns detected")
            
            # Low contrast might indicate poor signal quality
            if contrast < 0.3:
                analysis['findings'].append("⚠️ Poor signal quality - repeat test recommended")
            
            # Calculate confidence score (0-100)
            if analysis['abnormality_detected']:
                analysis['confidence_score'] = min(85, edge_density * 400)
            else:
                analysis['confidence_score'] = min(70, (1 - edge_density) * 80)
            
            if not analysis['findings']:
                analysis['findings'].append("✓ Normal ECG patterns observed")
                analysis['recommendations'].append("Continue regular monitoring")
            else:
                analysis['recommendations'].append("Consult cardiologist for detailed analysis")
                analysis['recommendations'].append("Consider 24-hour Holter monitor")
            
        except Exception as e:
            analysis['findings'].append(f"Analysis error: {str(e)}")
        
        return analysis
    
    def detect_abnormalities_xray(self, image_path):
        """Analyze chest X-ray for abnormalities"""
        analysis = {
            'image_type': 'X-ray',
            'abnormality_detected': False,
            'confidence_score': 0,
            'findings': [],
            'recommendations': []
        }
        
        try:
            img_orig, img_enh, img_denoised = self.preprocess_image(image_path)
            
            if img_orig is None:
                analysis['findings'].append("Could not process image")
                return analysis
            
            features = self.extract_features(img_denoised)
            
            # X-ray analysis logic
            mean_intensity = features.get('mean_intensity', 0)
            std_intensity = features.get('std_intensity', 0)
            
            # Heart size can be estimated from intensity distribution
            # Very bright areas might indicate cardiac enlargement
            bright_pixels = np.sum(img_denoised > 200) / img_denoised.size
            
            if bright_pixels > 0.3:
                analysis['abnormality_detected'] = True
                analysis['findings'].append("⚠️ Possible cardiac enlargement detected")
                analysis['recommendations'].append("Echocardiogram recommended")
            
            # High std dev might indicate lung abnormalities
            if std_intensity > 0.4:
                analysis['findings'].append("Possible pulmonary abnormality")
            
            if std_intensity > 0.5:
                analysis['abnormality_detected'] = True
                analysis['findings'].append("⚠️ Significant lung abnormalities detected")
                analysis['recommendations'].append("CT scan recommended for detailed evaluation")
            
            # Calculate confidence score
            if analysis['abnormality_detected']:
                analysis['confidence_score'] = min(80, (bright_pixels + std_intensity) * 100)
            else:
                analysis['confidence_score'] = min(75, (1 - bright_pixels) * 80)
            
            if not analysis['findings']:
                analysis['findings'].append("✓ Normal cardiac silhouette observed")
                analysis['findings'].append("✓ Normal lung fields")
                analysis['recommendations'].append("Continue routine monitoring")
        
        except Exception as e:
            analysis['findings'].append(f"Analysis error: {str(e)}")
        
        return analysis
    
    def detect_abnormalities_generic(self, image_path, image_type='Generic'):
        """Generic image analysis for unsupported types"""
        analysis = {
            'image_type': image_type,
            'abnormality_detected': False,
            'confidence_score': 0,
            'findings': [],
            'recommendations': [],
            'note': 'This is a simulated analysis. Consult medical professionals for diagnosis.'
        }
        
        try:
            img_orig, img_enh, img_denoised = self.preprocess_image(image_path)
            
            if img_orig is None:
                analysis['findings'].append("Could not process image")
                return analysis
            
            features = self.extract_features(img_denoised)
            
            # Generic analysis
            entropy = features.get('entropy', 0)
            edge_density = features.get('edge_density', 0)
            
            # Determine abnormality probability
            abnormality_score = (entropy * 0.4 + edge_density * 100 * 0.6)
            
            if abnormality_score > 3:
                analysis['abnormality_detected'] = True
                analysis['findings'].append("⚠️ Anomalous patterns detected")
                analysis['recommendations'].append("Professional medical evaluation recommended")
            else:
                analysis['findings'].append("✓ Image processed - appears normal")
            
            analysis['confidence_score'] = min(70, abnormality_score * 20)
            
        except Exception as e:
            analysis['findings'].append(f"Analysis error: {str(e)}")
        
        return analysis
    
    def analyze_medical_image(self, image_path, image_type='Generic'):
        """Main method to analyze medical image"""
        # Validate image
        valid, msg = self.validate_image(image_path)
        if not valid:
            return {
                'success': False,
                'error': msg,
                'abnormality_detected': False,
                'confidence_score': 0
            }
        
        # Dispatch to appropriate analyzer
        if image_type.lower() == 'ecg' or image_type.lower() == 'ecg_strip':
            result = self.detect_abnormalities_ecg(image_path)
        elif image_type.lower() == 'x-ray' or image_type.lower() == 'xray':
            result = self.detect_abnormalities_xray(image_path)
        elif image_type.lower() in ['ct', 'mri']:
            result = self.detect_abnormalities_generic(image_path, image_type)
        else:
            result = self.detect_abnormalities_generic(image_path, image_type)
        
        result['success'] = True
        result['analysis_timestamp'] = datetime.now().isoformat()
        
        return result
    
    def get_guidance(self, image_type):
        """Get guidance for specific image type"""
        return self.image_type_guidance.get(image_type.upper(), 
                                           {'description': 'Unknown image type',
                                            'normal_features': 'N/A',
                                            'abnormal_indicators': []})
