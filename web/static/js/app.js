// Climate Change Impact Predictor - Frontend JavaScript

let scenarioChart = null;

// DOM elements
const form = document.getElementById('predictionForm');
const results = document.getElementById('results');
const predictionResults = document.getElementById('predictionResults');
const loadingSpinner = document.getElementById('loadingSpinner');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('Climate Change Impact Predictor initialized');
    
    // Initialize chart
    initializeChart();
    
    // Add form submission handler
    form.addEventListener('submit', handlePrediction);
    
    // Add input change handlers for real-time updates
    const inputs = form.querySelectorAll('input');
    inputs.forEach(input => {
        input.addEventListener('input', debounce(validateInputs, 300));
    });
});

// Handle form submission
async function handlePrediction(event) {
    event.preventDefault();
    
    const formData = {
        temperature: parseFloat(document.getElementById('temperature').value),
        rainfall: parseFloat(document.getElementById('rainfall').value),
        humidity: parseFloat(document.getElementById('humidity').value),
        solar_radiation: parseFloat(document.getElementById('solar_radiation').value),
        year: parseInt(document.getElementById('year').value)
    };
    
    // Validate inputs
    if (!validateFormData(formData)) {
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result);
        } else {
            showError(result.error || 'Prediction failed');
        }
        
    } catch (error) {
        console.error('Prediction error:', error);
        showError('Network error. Please try again.');
    } finally {
        showLoading(false);
    }
}

// Display prediction results
function displayResults(result) {
    // Update yield value
    document.getElementById('yieldValue').textContent = result.predicted_yield.toLocaleString();
    
    // Update category badge
    const categoryBadge = document.getElementById('yieldCategory');
    categoryBadge.textContent = result.category;
    categoryBadge.style.backgroundColor = result.color;
    categoryBadge.style.color = 'white';
    
    // Update climate impact
    const impactElement = document.getElementById('climateImpact');
    const impactValue = result.climate_impact;
    impactElement.textContent = (impactValue >= 0 ? '+' : '') + impactValue.toFixed(1) + '%';
    impactElement.style.color = impactValue >= 0 ? '#28a745' : '#dc3545';
    
    // Update baseline yield
    document.getElementById('baselineYield').textContent = 
        result.baseline_yield.toLocaleString() + ' kg/ha';
    
    // Update progress bar
    const progressBar = document.getElementById('yieldProgress');
    const progressPercent = Math.min(100, (result.predicted_yield / 5000) * 100);
    progressBar.style.width = progressPercent + '%';
    progressBar.style.backgroundColor = result.color;
    
    // Show results with animation
    results.style.display = 'none';
    predictionResults.style.display = 'block';
    predictionResults.classList.add('fade-in');
    
    // Remove animation class after animation completes
    setTimeout(() => {
        predictionResults.classList.remove('fade-in');
    }, 500);
}

// Run scenario analysis
async function runScenarioAnalysis() {
    const baseData = {
        base_temperature: parseFloat(document.getElementById('temperature').value),
        base_rainfall: parseFloat(document.getElementById('rainfall').value),
        base_humidity: parseFloat(document.getElementById('humidity').value),
        base_solar: parseFloat(document.getElementById('solar_radiation').value)
    };
    
    showLoading(true);
    
    try {
        const response = await fetch('/scenario', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(baseData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            updateScenarioChart(result.scenarios);
        } else {
            showError(result.error || 'Scenario analysis failed');
        }
        
    } catch (error) {
        console.error('Scenario analysis error:', error);
        showError('Failed to run scenario analysis');
    } finally {
        showLoading(false);
    }
}

// Initialize scenario chart
function initializeChart() {
    const ctx = document.getElementById('scenarioChart').getContext('2d');
    
    scenarioChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Predicted Yield (kg/ha)',
                data: [],
                borderColor: '#2c5530',
                backgroundColor: 'rgba(44, 85, 48, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4
            }, {
                label: 'Temperature (°C)',
                data: [],
                borderColor: '#e76f51',
                backgroundColor: 'rgba(231, 111, 81, 0.1)',
                borderWidth: 2,
                yAxisID: 'y1',
                fill: false,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index'
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                title: {
                    display: true,
                    text: 'Climate Change Impact on Crop Yields'
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Yield (kg/ha)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Temperature (°C)'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                }
            }
        }
    });
}

// Update scenario chart with new data
function updateScenarioChart(scenarios) {
    const years = scenarios.map(s => s.year);
    const yields = scenarios.map(s => s.predicted_yield);
    const temperatures = scenarios.map(s => s.temperature);
    
    scenarioChart.data.labels = years;
    scenarioChart.data.datasets[0].data = yields;
    scenarioChart.data.datasets[1].data = temperatures;
    
    scenarioChart.update();
}

// Set preset scenarios
function setScenario(scenario) {
    const scenarios = {
        optimal: {
            temperature: 22.5,
            rainfall: 800,
            humidity: 65,
            solar_radiation: 200
        },
        drought: {
            temperature: 28,
            rainfall: 300,
            humidity: 40,
            solar_radiation: 280
        },
        extreme: {
            temperature: 35,
            rainfall: 200,
            humidity: 30,
            solar_radiation: 320
        }
    };
    
    const data = scenarios[scenario];
    if (data) {
        document.getElementById('temperature').value = data.temperature;
        document.getElementById('rainfall').value = data.rainfall;
        document.getElementById('humidity').value = data.humidity;
        document.getElementById('solar_radiation').value = data.solar_radiation;
        
        // Add visual feedback
        form.classList.add('pulse');
        setTimeout(() => {
            form.classList.remove('pulse');
        }, 1000);
    }
}

// Validate form data
function validateFormData(data) {
    const errors = [];
    
    if (data.temperature < -10 || data.temperature > 50) {
        errors.push('Temperature must be between -10°C and 50°C');
    }
    
    if (data.rainfall < 0 || data.rainfall > 3000) {
        errors.push('Rainfall must be between 0mm and 3000mm');
    }
    
    if (data.humidity < 0 || data.humidity > 100) {
        errors.push('Humidity must be between 0% and 100%');
    }
    
    if (data.solar_radiation < 50 || data.solar_radiation > 400) {
        errors.push('Solar radiation must be between 50 and 400 W/m²');
    }
    
    if (data.year < 2000 || data.year > 2050) {
        errors.push('Year must be between 2000 and 2050');
    }
    
    if (errors.length > 0) {
        showError(errors.join('\n'));
        return false;
    }
    
    return true;
}

// Validate inputs in real-time
function validateInputs() {
    const inputs = form.querySelectorAll('input');
    let allValid = true;
    
    inputs.forEach(input => {
        const value = parseFloat(input.value);
        const min = parseFloat(input.min);
        const max = parseFloat(input.max);
        
        if (value < min || value > max || isNaN(value)) {
            input.classList.add('is-invalid');
            allValid = false;
        } else {
            input.classList.remove('is-invalid');
        }
    });
    
    // Enable/disable submit button based on validation
    const submitButton = form.querySelector('button[type="submit"]');
    submitButton.disabled = !allValid;
}

// Show/hide loading spinner
function showLoading(show) {
    loadingSpinner.style.display = show ? 'block' : 'none';
}

// Show error message
function showError(message) {
    // Create or update error alert
    let errorAlert = document.querySelector('.alert-danger');
    
    if (!errorAlert) {
        errorAlert = document.createElement('div');
        errorAlert.className = 'alert alert-danger alert-dismissible fade show';
        errorAlert.innerHTML = `
            <i class="fas fa-exclamation-triangle me-2"></i>
            <span class="error-message"></span>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        document.querySelector('.container').insertBefore(errorAlert, document.querySelector('.row'));
    }
    
    errorAlert.querySelector('.error-message').textContent = message;
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        if (errorAlert.parentNode) {
            errorAlert.remove();
        }
    }, 5000);
}

// Debounce utility function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Format numbers with commas
Number.prototype.toLocaleString = Number.prototype.toLocaleString || function() {
    return this.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
};