# Climate Change Impact Predictor 🌱

A machine learning-powered web application that predicts the impact of climate change on crop yields using historical weather and agricultural data.

## 🚀 Features

- **Machine Learning Model**: TensorFlow-based neural network for crop yield prediction
- **Data Engineering**: Feature engineering from synthetic climate and agricultural datasets
- **Web Application**: Interactive Flask-based interface for predictions
- **Scenario Analysis**: Climate change projections from 2020 to 2050
- **Reproducible Builds**: Nix flakes for consistent development environment

## 🏗️ Architecture

```
├── src/
│   ├── data_generator.py    # Synthetic data generation
│   ├── train_model.py       # ML model training with TensorFlow
│   └── app.py              # Flask web application
├── web/
│   ├── templates/          # HTML templates
│   └── static/             # CSS, JavaScript, and assets
├── data/
│   ├── raw/               # Raw datasets
│   ├── processed/         # Processed datasets  
│   └── models/            # Trained ML models
├── notebooks/             # Jupyter notebooks for exploration
└── flake.nix             # Nix flake configuration
```

## 🛠️ Technologies Used

- **Python**: Core programming language
- **TensorFlow**: Deep learning framework for model training
- **Scikit-learn**: Data preprocessing and evaluation metrics
- **Pandas**: Data manipulation and analysis
- **Flask**: Web framework for the application
- **Bootstrap 5**: Frontend UI framework
- **Chart.js**: Interactive data visualization
- **Nix**: Reproducible development environment

## 🚀 Quick Start with Nix Flakes

### Prerequisites
- Nix with flakes enabled
- Git

### Setup and Run

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd climate-change-impact-predictor
   ```

2. **Enter the development environment**:
   ```bash
   nix develop
   ```

3. **Generate synthetic data and train the model**:
   ```bash
   python src/train_model.py
   ```

4. **Run the web application**:
   ```bash
   python src/app.py
   ```

5. **Open your browser** and navigate to `http://localhost:5000`

### Alternative: Use Nix Apps

```bash
# Train the model
nix run .#train

# Run the web application
nix run .
```

### Build the Package

```bash
nix build
```

## 📊 Model Details

### Features Used
- **Temperature**: Average annual temperature (°C)
- **Rainfall**: Total annual rainfall (mm)
- **Humidity**: Average relative humidity (%)
- **Solar Radiation**: Average solar radiation (W/m²)
- **Year**: Prediction year for climate change trends
- **Engineered Features**: Temperature squared, log rainfall, climate stress index

### Model Architecture
- **Type**: Feed-forward Neural Network
- **Framework**: TensorFlow/Keras
- **Layers**: 
  - Input layer (8 features)
  - Hidden layers: 128 → 64 → 32 → 16 neurons
  - Output layer (1 neuron for yield prediction)
- **Activation**: ReLU for hidden layers, Linear for output
- **Optimization**: Adam optimizer with learning rate scheduling
- **Regularization**: Dropout layers to prevent overfitting

### Performance Metrics
- **RMSE**: ~200-300 kg/ha (on synthetic data)
- **R² Score**: ~0.85-0.90
- **MAE**: ~150-250 kg/ha

## 🌍 Climate Scenarios

The application includes three preset climate scenarios:

1. **Optimal Conditions**: 22.5°C, 800mm rainfall, 65% humidity
2. **Drought Scenario**: 28°C, 300mm rainfall, 40% humidity  
3. **Extreme Heat**: 35°C, 200mm rainfall, 30% humidity

## 🔬 Data Science Features

### Synthetic Data Generation
- Realistic weather patterns with seasonal variations
- Climate change trends (warming, changing precipitation)
- Correlated crop yield based on environmental factors
- 23 years of data across 100 locations

### Feature Engineering
- Polynomial features for non-linear relationships
- Logarithmic transformations for skewed distributions
- Climate stress indices combining multiple factors
- Temporal trends for climate change impact

### Model Validation
- Train/test split with location-based stratification
- Cross-validation for robust performance estimates
- Residual analysis and prediction visualization
- Performance tracking across different climate conditions

## 📱 Web Interface Features

- **Interactive Parameter Adjustment**: Real-time input validation
- **Prediction Results**: Yield forecasts with confidence categories
- **Climate Impact Analysis**: Comparison with baseline conditions
- **Scenario Planning**: Future climate change projections
- **Responsive Design**: Works on desktop and mobile devices

## 🔧 Development

### Adding New Features

1. **New Climate Variables**: 
   - Add to `data_generator.py` 
   - Update model features in `train_model.py`
   - Update web form in `templates/index.html`

2. **Model Improvements**:
   - Experiment with different architectures
   - Add regularization techniques
   - Implement ensemble methods

3. **Web Enhancements**:
   - Add data export functionality
   - Implement user authentication
   - Add historical data visualization

### Data Sources
Currently uses synthetic data. To use real data:
1. Replace synthetic generation with data loading functions
2. Update feature preprocessing pipelines
3. Adjust model architecture if needed

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make changes and test with `nix develop`
4. Commit changes: `git commit -am 'Add new feature'`
5. Push to branch: `git push origin feature/new-feature`
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Climate data modeling inspired by agricultural research
- TensorFlow and Scikit-learn communities
- Bootstrap and Chart.js for UI components
- Nix community for reproducible development environments

## 🔮 Future Enhancements

- [ ] Integration with real weather APIs
- [ ] Multiple crop type support
- [ ] Seasonal prediction capabilities  
- [ ] Economic impact calculations
- [ ] Mobile application
- [ ] Multi-language support
- [ ] Advanced visualization dashboards
- [ ] Model deployment with Docker/Kubernetes

---

**Built with ❤️ for sustainable agriculture and climate science**