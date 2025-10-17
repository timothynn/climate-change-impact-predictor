"""
Climate Change Impact Predictor - Web Application
Flask web app for predicting crop yields based on climate data
"""

from flask import Flask, render_template, request, jsonify
import numpy as np
import os
import json
from train_model import ClimatePredictor

app = Flask(__name__, template_folder='../web/templates', static_folder='../web/static')

# Global predictor instance
predictor = None

def load_predictor():
    """Load the trained model"""
    global predictor
    if predictor is None:
        predictor = ClimatePredictor()
        try:
            predictor.load_model()
            print("✅ Model loaded successfully!")
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            print("🔄 Training new model...")
            predictor.train()
            print("✅ New model trained and ready!")
    return predictor

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        
        # Extract parameters
        temperature = float(data.get('temperature', 22))
        rainfall = float(data.get('rainfall', 800))
        humidity = float(data.get('humidity', 65))
        solar_radiation = float(data.get('solar_radiation', 200))
        year = int(data.get('year', 2023))
        
        # Load model if not already loaded
        pred = load_predictor()
        
        # Make prediction
        predicted_yield = pred.predict(temperature, rainfall, humidity, solar_radiation, year)
        
        # Calculate yield category
        if predicted_yield >= 4000:
            category = "Excellent"
            color = "#28a745"
        elif predicted_yield >= 3000:
            category = "Good"
            color = "#ffc107"
        elif predicted_yield >= 2000:
            category = "Average"
            color = "#fd7e14"
        else:
            category = "Poor"
            color = "#dc3545"
        
        # Calculate climate change impact (compared to optimal conditions)
        baseline_yield = pred.predict(22.5, 800, 65, 200, 2000)
        impact_percent = ((predicted_yield - baseline_yield) / baseline_yield) * 100
        
        return jsonify({
            'success': True,
            'predicted_yield': round(predicted_yield, 1),
            'category': category,
            'color': color,
            'climate_impact': round(impact_percent, 1),
            'baseline_yield': round(baseline_yield, 1)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/scenario', methods=['POST'])
def scenario_analysis():
    """Run scenario analysis for climate projections"""
    try:
        data = request.get_json()
        base_temp = float(data.get('base_temperature', 22))
        base_rainfall = float(data.get('base_rainfall', 800))
        base_humidity = float(data.get('base_humidity', 65))
        base_solar = float(data.get('base_solar', 200))
        
        pred = load_predictor()
        
        # Generate scenarios for different years (climate change progression)
        scenarios = []
        years = range(2020, 2051, 5)  # Every 5 years from 2020 to 2050
        
        for year in years:
            # Apply climate change projections
            temp_increase = (year - 2020) * 0.05  # 0.5°C per decade
            rainfall_change = (year - 2020) * -5   # -50mm per decade
            
            scenario_temp = base_temp + temp_increase
            scenario_rainfall = max(200, base_rainfall + rainfall_change)  # Minimum 200mm
            
            predicted_yield = pred.predict(
                scenario_temp, scenario_rainfall, base_humidity, base_solar, year
            )
            
            scenarios.append({
                'year': year,
                'temperature': round(scenario_temp, 1),
                'rainfall': round(scenario_rainfall, 0),
                'predicted_yield': round(predicted_yield, 1)
            })
        
        return jsonify({
            'success': True,
            'scenarios': scenarios
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model_loaded': predictor is not None})

if __name__ == '__main__':
    print("🌱 Starting Climate Change Impact Predictor Web App...")
    
    # Load the model on startup
    load_predictor()
    
    # Run the app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"🌐 Server starting on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=debug)