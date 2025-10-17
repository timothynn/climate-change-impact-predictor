"""
Climate Change Impact Predictor - Model Training
Trains a TensorFlow model to predict crop yields based on climate data
"""

import pandas as pd
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns
from data_generator import ClimateDataGenerator

class ClimatePredictor:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = [
            'temperature_avg', 'rainfall_total', 'humidity_avg', 
            'solar_radiation_avg', 'year'
        ]
        
    def load_data(self, crop_data_path='data/raw/crop_data.csv'):
        """Load and prepare the dataset"""
        
        if not os.path.exists(crop_data_path):
            print("📊 Dataset not found. Generating synthetic data...")
            generator = ClimateDataGenerator()
            generator.generate_dataset()
        
        print("📖 Loading crop yield data...")
        df = pd.read_csv(crop_data_path)
        
        # Feature engineering
        df['temp_squared'] = df['temperature_avg'] ** 2
        df['rainfall_log'] = np.log1p(df['rainfall_total'])
        df['climate_stress'] = (
            (df['temperature_avg'] - 22.5) ** 2 + 
            abs(df['humidity_avg'] - 65) / 10
        )
        
        # Add extended features
        self.feature_columns.extend(['temp_squared', 'rainfall_log', 'climate_stress'])
        
        return df
    
    def prepare_features(self, df):
        """Prepare features and target variables"""
        
        X = df[self.feature_columns].copy()
        y = df['crop_yield'].copy()
        
        print(f"📋 Features: {self.feature_columns}")
        print(f"📊 Dataset shape: {X.shape}")
        print(f"🎯 Target range: {y.min():.1f} - {y.max():.1f} kg/ha")
        
        return X, y
    
    def build_model(self, input_dim):
        """Build TensorFlow neural network model"""
        
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(128, activation='relu', input_shape=(input_dim,)),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(64, activation='relu'),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dense(16, activation='relu'),
            tf.keras.layers.Dense(1, activation='linear')
        ])
        
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(self, data_path='data/raw/crop_data.csv'):
        """Train the climate prediction model"""
        
        print("🚀 Starting model training...")
        
        # Load and prepare data
        df = self.load_data(data_path)
        X, y = self.prepare_features(df)
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=df['location_id']
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Build model
        self.model = self.build_model(X_train_scaled.shape[1])
        
        print(f"🏗️  Model architecture:")
        self.model.summary()
        
        # Training callbacks
        early_stopping = tf.keras.callbacks.EarlyStopping(
            monitor='val_loss', patience=20, restore_best_weights=True
        )
        
        reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss', factor=0.5, patience=10, min_lr=1e-6
        )
        
        # Train the model
        print("🎯 Training neural network...")
        history = self.model.fit(
            X_train_scaled, y_train,
            validation_data=(X_test_scaled, y_test),
            epochs=200,
            batch_size=32,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        # Evaluate model
        print("\n📈 Model Evaluation:")
        y_pred = self.model.predict(X_test_scaled)
        
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Root Mean Square Error: {rmse:.2f} kg/ha")
        print(f"Mean Absolute Error: {mae:.2f} kg/ha")
        print(f"R² Score: {r2:.4f}")
        
        # Save model and scaler
        os.makedirs('data/models', exist_ok=True)
        self.model.save('data/models/climate_predictor_model.h5')
        joblib.dump(self.scaler, 'data/models/scaler.pkl')
        
        print("\n✅ Model and scaler saved successfully!")
        
        # Generate training plots
        self.plot_training_history(history)
        self.plot_predictions(y_test, y_pred)
        
        return history, {
            'rmse': rmse,
            'mae': mae,
            'r2': r2,
            'mse': mse
        }
    
    def plot_training_history(self, history):
        """Plot training history"""
        
        plt.figure(figsize=(12, 4))
        
        plt.subplot(1, 2, 1)
        plt.plot(history.history['loss'], label='Training Loss')
        plt.plot(history.history['val_loss'], label='Validation Loss')
        plt.title('Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.legend()
        
        plt.subplot(1, 2, 2)
        plt.plot(history.history['mae'], label='Training MAE')
        plt.plot(history.history['val_mae'], label='Validation MAE')
        plt.title('Model MAE')
        plt.xlabel('Epoch')
        plt.ylabel('Mean Absolute Error')
        plt.legend()
        
        plt.tight_layout()
        plt.savefig('data/models/training_history.png', dpi=150, bbox_inches='tight')
        print("📊 Training history plot saved to data/models/training_history.png")
    
    def plot_predictions(self, y_true, y_pred):
        """Plot prediction vs actual values"""
        
        plt.figure(figsize=(10, 8))
        
        plt.subplot(2, 2, 1)
        plt.scatter(y_true, y_pred, alpha=0.6)
        plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--', lw=2)
        plt.xlabel('Actual Yield (kg/ha)')
        plt.ylabel('Predicted Yield (kg/ha)')
        plt.title('Predictions vs Actual Values')
        
        plt.subplot(2, 2, 2)
        residuals = y_true - y_pred.flatten()
        plt.scatter(y_pred, residuals, alpha=0.6)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.xlabel('Predicted Yield (kg/ha)')
        plt.ylabel('Residuals (kg/ha)')
        plt.title('Residual Plot')
        
        plt.subplot(2, 2, 3)
        plt.hist(residuals, bins=30, alpha=0.7)
        plt.xlabel('Residuals (kg/ha)')
        plt.ylabel('Frequency')
        plt.title('Distribution of Residuals')
        
        plt.subplot(2, 2, 4)
        plt.hist(y_true, alpha=0.7, label='Actual', bins=30)
        plt.hist(y_pred, alpha=0.7, label='Predicted', bins=30)
        plt.xlabel('Yield (kg/ha)')
        plt.ylabel('Frequency')
        plt.title('Distribution Comparison')
        plt.legend()
        
        plt.tight_layout()
        plt.savefig('data/models/prediction_analysis.png', dpi=150, bbox_inches='tight')
        print("📊 Prediction analysis plot saved to data/models/prediction_analysis.png")
    
    def load_model(self, model_path='data/models/climate_predictor_model.h5', 
                   scaler_path='data/models/scaler.pkl'):
        """Load trained model and scaler"""
        
        self.model = tf.keras.models.load_model(model_path)
        self.scaler = joblib.load(scaler_path)
        print("✅ Model and scaler loaded successfully!")
    
    def predict(self, temperature, rainfall, humidity, solar_radiation, year=2023):
        """Make a single prediction"""
        
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        # Prepare features
        features = np.array([[
            temperature, rainfall, humidity, solar_radiation, year,
            temperature**2,  # temp_squared
            np.log1p(rainfall),  # rainfall_log
            (temperature - 22.5)**2 + abs(humidity - 65) / 10  # climate_stress
        ]])
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Make prediction
        prediction = self.model.predict(features_scaled, verbose=0)
        
        return float(prediction[0][0])

def main():
    """Main training function"""
    
    print("🌱 Climate Change Impact Predictor - Model Training")
    print("=" * 60)
    
    predictor = ClimatePredictor()
    history, metrics = predictor.train()
    
    print("\n" + "=" * 60)
    print("🎉 Training completed successfully!")
    print(f"📊 Final Model Performance:")
    print(f"   RMSE: {metrics['rmse']:.2f} kg/ha")
    print(f"   MAE:  {metrics['mae']:.2f} kg/ha") 
    print(f"   R²:   {metrics['r2']:.4f}")
    
    # Demo prediction
    print("\n🔮 Example Predictions:")
    test_cases = [
        (22, 800, 65, 200, 2023),  # Optimal conditions
        (30, 300, 40, 250, 2023),  # Hot and dry
        (15, 1500, 80, 150, 2023), # Cool and wet
    ]
    
    for i, (temp, rain, hum, solar, year) in enumerate(test_cases):
        yield_pred = predictor.predict(temp, rain, hum, solar, year)
        print(f"   Case {i+1}: T={temp}°C, R={rain}mm, H={hum}%, S={solar} → {yield_pred:.1f} kg/ha")

if __name__ == "__main__":
    main()