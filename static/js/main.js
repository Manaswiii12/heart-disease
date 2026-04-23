/* Heart Disease Prediction System - Main JavaScript */

// Utility function to show loading spinner
function showLoading(show = true) {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.style.display = show ? 'flex' : 'none';
    }
}

// Utility function to show toast notifications
function showToast(message, type = 'info') {
    const alertClass = `alert-${type}`;
    const alert = document.createElement('div');
    alert.className = `alert ${alertClass} alert-dismissible fade show m-3`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const mainContent = document.querySelector('.main-content');
    mainContent.insertBefore(alert, mainContent.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

// ========== PREDICTION FORM HANDLER ==========
document.addEventListener('DOMContentLoaded', function() {
    const predictForm = document.getElementById('predictForm');
    if (predictForm) {
        predictForm.addEventListener('submit', handlePrediction);
    }
    
    // Load initial data
    loadModelInfo();
    loadFeatureImportance();
});

async function handlePrediction(e) {
    e.preventDefault();
    showLoading(true);
    
    try {
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        data.mode = 'manual';
        
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayPredictionResult(result);
            generateCharts(result);
        } else {
            showToast(result.message || 'Prediction failed', 'danger');
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

function displayPredictionResult(result) {
    const resultContainer = document.getElementById('predictionResult');
    if (!resultContainer) return;
    
    const riskColor = result.risk_category === 'High' ? 'danger' : 
                      result.risk_category === 'Medium' ? 'warning' : 'success';
    
    let healthTipsHTML = '';
    if (result.health_tips) {
        healthTipsHTML = '<h6>Personalized Recommendations:</h6>';
        for (const [category, tips] of Object.entries(result.health_tips)) {
            if (tips && tips.length > 0) {
                healthTipsHTML += `<p><strong>${category.charAt(0).toUpperCase() + category.slice(1)}:</strong></p>`;
                healthTipsHTML += '<ul>';
                tips.forEach(tip => {
                    healthTipsHTML += `<li>${tip}</li>`;
                });
                healthTipsHTML += '</ul>';
            }
        }
    }
    
    resultContainer.innerHTML = `
        <div class="card border-${riskColor} mt-4">
            <div class="card-body">
                <h5 class="card-title">
                    <i class="fas fa-heartbeat"></i> Prediction Result
                </h5>
                
                <div class="row mt-3">
                    <div class="col-md-6">
                        <h6>Risk Category</h6>
                        <span class="badge bg-${riskColor}" style="font-size: 1rem;">
                            ${result.risk_category}
                        </span>
                    </div>
                    <div class="col-md-6">
                        <h6>Risk Percentage</h6>
                        <span style="font-size: 1.5rem; font-weight: bold; color: var(--primary-color);">
                            ${result.risk_percentage}%
                        </span>
                    </div>
                </div>
                
                <div class="mt-3">
                    <h6>Risk Meter</h6>
                    <div class="risk-gauge">
                        <div class="risk-gauge-fill" style="width: ${result.risk_percentage}%"></div>
                    </div>
                </div>
                
                <div class="mt-3">
                    <h6>Analysis</h6>
                    <p>${result.explanation}</p>
                </div>
                
                <div class="mt-3">
                    ${healthTipsHTML}
                </div>
                
                <div class="mt-3">
                    <a href="/prediction/${result.prediction_id}" class="btn btn-primary btn-sm">
                        <i class="fas fa-file-pdf"></i> View Full Report
                    </a>
                    <a href="/api/prediction/${result.prediction_id}/report" class="btn btn-success btn-sm">
                        <i class="fas fa-download"></i> Download PDF
                    </a>
                </div>
            </div>
        </div>
    `;
    
    showToast('Prediction completed successfully!', 'success');
}

function generateCharts(result) {
    // Feature Importance Chart
    const featureChartContainer = document.getElementById('featureImportanceChart');
    if (featureChartContainer && result.feature_importance) {
        const features = Object.keys(result.feature_importance);
        const importance = Object.values(result.feature_importance);
        
        const ctx = featureChartContainer.getContext('2d');
        new Chart(ctx, {
            type: 'barh',
            data: {
                labels: features,
                datasets: [{
                    label: 'Feature Importance %',
                    data: importance,
                    backgroundColor: 'rgba(231, 76, 60, 0.7)',
                    borderColor: 'rgba(231, 76, 60, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        beginAtZero: true
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }
}

// ========== SMART PREDICTION HANDLER ==========
async function handleSmartPrediction(e) {
    e.preventDefault();
    showLoading(true);
    
    try {
        const formData = new FormData(e.target);
        const data = {
            age: formData.get('age'),
            lifestyle: {
                physical_activity: formData.get('physical_activity'),
                smoking: formData.get('smoking'),
                alcohol: formData.get('alcohol'),
                stress: formData.get('stress'),
                sleep: formData.get('sleep'),
                diet: formData.get('diet'),
                weight_category: formData.get('weight_category')
            },
            symptoms: {
                chest_pain: formData.get('chest_pain'),
                fatigue: formData.get('fatigue'),
                breathlessness: formData.get('breathlessness'),
                palpitations: formData.get('palpitations'),
                dizziness: formData.get('dizziness')
            },
            medical_history: {
                diabetes: formData.get('diabetes'),
                hypertension: formData.get('hypertension'),
                family_history: formData.get('family_history'),
                cholesterol: formData.get('cholesterol')
            }
        };
        
        const response = await fetch('/predict/smart', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displaySmartPredictionResult(result);
        } else {
            showToast(result.message || 'Prediction failed', 'danger');
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

function displaySmartPredictionResult(result) {
    const resultContainer = document.getElementById('smartPredictionResult');
    if (!resultContainer) return;
    
    const riskColor = result.risk_category === 'High' ? 'danger' : 
                      result.risk_category === 'Medium' ? 'warning' : 'success';
    
    resultContainer.innerHTML = `
        <div class="alert alert-${riskColor} mt-4">
            <h5>Prediction Result</h5>
            <p><strong>Risk Category:</strong> ${result.risk_category}</p>
            <p><strong>Risk Percentage:</strong> <span style="font-size: 1.3rem; font-weight: bold;">${result.risk_percentage}%</span></p>
            
            <div class="mt-2">
                <h6>Estimated Values:</h6>
                <ul>
                    <li><strong>Resting BP:</strong> ${result.estimated_values.resting_bp?.toFixed(0)} mmHg</li>
                    <li><strong>Cholesterol:</strong> ${result.estimated_values.cholesterol?.toFixed(0)} mg/dL</li>
                    <li><strong>Max Heart Rate:</strong> ${result.estimated_values.max_heart_rate?.toFixed(0)} bpm</li>
                </ul>
            </div>
        </div>
    `;
    
    showToast('Smart prediction completed!', 'success');
}

// ========== IMAGE UPLOAD HANDLER ==========
async function handleImageUpload(e) {
    e.preventDefault();
    
    const fileInput = document.getElementById('imageFile');
    const imageType = document.getElementById('imageType');
    
    if (!fileInput.files[0]) {
        showToast('Please select an image', 'warning');
        return;
    }
    
    showLoading(true);
    
    try {
        const formData = new FormData();
        formData.append('image', fileInput.files[0]);
        formData.append('image_type', imageType.value);
        
        const response = await fetch('/analyze-image', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayImageAnalysisResult(result.analysis);
        } else {
            showToast(result.message || 'Analysis failed', 'danger');
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

function displayImageAnalysisResult(analysis) {
    const resultContainer = document.getElementById('imageAnalysisResult');
    if (!resultContainer) return;
    
    const abnormalityClass = analysis.abnormality_detected ? 'danger' : 'success';
    const findingsHTML = analysis.findings.map(f => `<li>${f}</li>`).join('');
    const recommendationsHTML = analysis.recommendations.map(r => `<li>${r}</li>`).join('');
    
    resultContainer.innerHTML = `
        <div class="card border-${abnormalityClass} mt-4">
            <div class="card-body">
                <h5 class="card-title">
                    <i class="fas fa-image"></i> Image Analysis Result
                </h5>
                
                <div class="row mt-3">
                    <div class="col-md-6">
                        <h6>Image Type</h6>
                        <p>${analysis.image_type}</p>
                    </div>
                    <div class="col-md-6">
                        <h6>Abnormality Status</h6>
                        <span class="badge bg-${abnormalityClass}">
                            ${analysis.abnormality_detected ? 'Abnormality Detected' : 'Normal'}
                        </span>
                    </div>
                </div>
                
                <div class="mt-3">
                    <h6>Confidence Score: ${(analysis.confidence_score * 100).toFixed(1)}%</h6>
                    <div class="progress">
                        <div class="progress-bar" style="width: ${analysis.confidence_score}%"></div>
                    </div>
                </div>
                
                <div class="mt-3">
                    <h6>Findings</h6>
                    <ul>${findingsHTML}</ul>
                </div>
                
                <div class="mt-3">
                    <h6>Recommendations</h6>
                    <ul>${recommendationsHTML}</ul>
                </div>
            </div>
        </div>
    `;
    
    showToast('Image analysis completed!', 'success');
}

// ========== LOAD MODEL INFO ==========
async function loadModelInfo() {
    try {
        const response = await fetch('/api/model-info');
        const result = await response.json();
        
        if (result.success) {
            const modelInfoContainer = document.getElementById('modelInfo');
            if (modelInfoContainer) {
                modelInfoContainer.innerHTML = `
                    <p><strong>Model:</strong> ${result.model_name}</p>
                    <p><strong>Features:</strong> ${result.feature_count}</p>
                    <p><strong>Accuracy:</strong> ${(result.performance.accuracy * 100).toFixed(2)}%</p>
                    <p><strong>ROC-AUC:</strong> ${result.performance.roc_auc.toFixed(3)}</p>
                `;
            }
        }
    } catch (error) {
        console.error('Error loading model info:', error);
    }
}

// ========== LOAD FEATURE IMPORTANCE ==========
async function loadFeatureImportance() {
    try {
        const response = await fetch('/api/feature-importance');
        const result = await response.json();
        
        if (result.success && result.feature_importance) {
            const featureList = document.getElementById('featureList');
            if (featureList) {
                let html = '<h6>Top 10 Most Important Features:</h6><ol>';
                Object.entries(result.feature_importance).forEach(([feature, importance]) => {
                    html += `<li><strong>${feature}:</strong> ${importance.toFixed(2)}%</li>`;
                });
                html += '</ol>';
                featureList.innerHTML = html;
            }
        }
    } catch (error) {
        console.error('Error loading feature importance:', error);
    }
}

// ========== DOWNLOAD REPORT ==========
function downloadReport(predictionId) {
    window.location.href = `/api/prediction/${predictionId}/report`;
}

// ========== DELETE PREDICTION ==========
async function deletePrediction(predictionId) {
    if (!confirm('Are you sure you want to delete this prediction?')) {
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`/api/prediction/${predictionId}/delete`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showToast('Prediction deleted', 'success');
            setTimeout(() => {
                location.reload();
            }, 1000);
        } else {
            showToast(result.message || 'Failed to delete', 'danger');
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'danger');
    } finally {
        showLoading(false);
    }
}

// ========== TAB SWITCHING ==========
function switchTab(tabName) {
    const tabs = document.querySelectorAll('.tab-pane');
    tabs.forEach(tab => tab.classList.remove('active', 'show'));
    
    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active', 'show');
    }
}

// ========== FORM VALIDATION ==========
function validateClinicForm() {
    const form = document.getElementById('clinicalForm');
    if (!form) return true;
    
    const inputs = form.querySelectorAll('input[type="number"]');
    for (let input of inputs) {
        if (input.value && (isNaN(input.value) || input.value < 0)) {
            showToast(`Invalid value for ${input.placeholder}`, 'warning');
            return false;
        }
    }
    return true;
}

// ========== REAL-TIME CHART UPDATE ==========
function updatePredictionHistory() {
    fetch('/api/predictions')
        .then(response => response.json())
        .then(result => {
            if (result.success && result.predictions.length > 0) {
                const predictions = result.predictions;
                
                // Extract dates and risk percentages
                const dates = predictions.map(p => new Date(p.created_at).toLocaleDateString()).reverse();
                const risks = predictions.map(p => p.risk_percentage).reverse();
                
                // Create line chart
                const ctx = document.getElementById('predictionHistoryChart');
                if (ctx) {
                    new Chart(ctx, {
                        type: 'line',
                        data: {
                            labels: dates,
                            datasets: [{
                                label: 'Risk Percentage Over Time',
                                data: risks,
                                borderColor: 'rgba(231, 76, 60, 1)',
                                backgroundColor: 'rgba(231, 76, 60, 0.1)',
                                fill: true,
                                tension: 0.4,
                                pointRadius: 6,
                                pointBackgroundColor: 'rgba(231, 76, 60, 1)',
                                pointBorderColor: '#fff',
                                pointBorderWidth: 2
                            }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            scales: {
                                y: {
                                    beginAtZero: true,
                                    max: 100
                                }
                            },
                            plugins: {
                                legend: {
                                    display: true,
                                    position: 'top'
                                }
                            }
                        }
                    });
                }
            }
        })
        .catch(error => console.error('Error updating history:', error));
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    updatePredictionHistory();
    
    // Add loading spinner HTML if not exists
    if (!document.getElementById('loadingSpinner')) {
        const spinner = document.createElement('div');
        spinner.id = 'loadingSpinner';
        spinner.className = 'spinner-overlay';
        spinner.innerHTML = `
            <div class="spinner-border text-primary" style="width: 3rem; height: 3rem;" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        `;
        spinner.style.display = 'none';
        document.body.appendChild(spinner);
    }
});
