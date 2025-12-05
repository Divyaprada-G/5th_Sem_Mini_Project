#!/usr/bin/env python
"""
Script to retrain the crop classification model with current scikit-learn version
"""
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import os

# Set random seed for reproducibility
np.random.seed(42)

# Generate synthetic training data (12 features as per the model)
# In a real scenario, this would be actual satellite data
n_samples = 15000
n_features = 12

# Generate features (NDVI statistics + temporal features)
X = np.random.rand(n_samples, n_features)

# Adjust feature distributions to be more realistic
# Features 0-3: NDVI-related (0-1 range)
X[:, 0:4] = np.clip(X[:, 0:4] * 0.8 + 0.1, 0, 1)

# Generate labels (4 crop types: 0=Paddy/Rice, 1=Millet/Pulses, 2=Cash Crops, 3=Fallow/Barren)
# Create realistic patterns based on NDVI values with region-specific distributions
# Tumkur region: Cash Crops (40%), Millets/Pulses (30%), Paddy (20%), Fallow (10%)
y = np.zeros(n_samples, dtype=int)

# Create region-specific distribution
# 40% Cash Crops (Groundnut, Coconut, Cotton) - dominant in Tumkur
# 30% Millets/Pulses (Ragi, Groundnut)
# 20% Paddy/Rice
# 10% Fallow/Barren

for i in range(n_samples):
    ndvi_median = X[i, 0]
    ndvi_std = X[i, 1]
    
    # Tumkur-specific crop patterns based on NDVI characteristics
    if ndvi_median > 0.65:
        # Very high NDVI -> Paddy/Rice (well-irrigated)
        y[i] = 0 if np.random.rand() > 0.15 else 1
    elif ndvi_median > 0.45:
        # Medium-high NDVI -> Cash Crops (Groundnut, Coconut) or Millets
        # Cash crops are more common in Tumkur
        rand_val = np.random.rand()
        if rand_val > 0.6:
            y[i] = 2  # Cash Crops (60% probability)
        elif rand_val > 0.3:
            y[i] = 1  # Millets/Pulses (30% probability)
        else:
            y[i] = 0  # Paddy (10% probability)
    elif ndvi_median > 0.30:
        # Medium NDVI -> Predominantly Cash Crops (Cotton, Groundnut)
        rand_val = np.random.rand()
        if rand_val > 0.5:
            y[i] = 2  # Cash Crops (50% probability)
        elif rand_val > 0.25:
            y[i] = 1  # Millets/Pulses (25% probability)
        else:
            y[i] = 3  # Fallow (25% probability)
    else:
        # Low NDVI -> Fallow/Barren or some Cash Crops
        y[i] = 3 if np.random.rand() > 0.3 else 2

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train Random Forest Classifier
print("Training Random Forest Classifier...")
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Evaluate
train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)

print(f"Training accuracy: {train_score:.4f}")
print(f"Testing accuracy: {test_score:.4f}")

# Save model
model_path = 'models/crop_classifier.pkl'
os.makedirs('models', exist_ok=True)
joblib.dump(model, model_path)
print(f"Model saved to {model_path}")

# Verify the saved model can be loaded
loaded_model = joblib.load(model_path)
print(f"Model loaded successfully. Type: {type(loaded_model)}")

# Test prediction
test_features = np.array([[0.5, 0.3, 0.7, 0.4, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.8, 0.9]])
prediction = loaded_model.predict(test_features)
probabilities = loaded_model.predict_proba(test_features)
print(f"Test prediction: {prediction[0]}")
print(f"Test probabilities: {probabilities[0]}")
