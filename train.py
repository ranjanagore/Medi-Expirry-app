"""Train a toy image-readability model using SYNTHETIC features only.
This is not a fake-medicine or authenticity classifier.
"""
from pathlib import Path
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

ROOT = Path(__file__).resolve().parent
FEATURES = ["brightness", "contrast", "width", "height"]

def make_synthetic_data(n=1200, seed=42):
    rng = np.random.default_rng(seed)
    brightness = rng.uniform(15, 245, n)
    contrast = rng.uniform(3, 95, n)
    width = rng.integers(120, 2200, n)
    height = rng.integers(120, 2200, n)
    # Arbitrary teaching labels for image readability only.
    y = ((brightness > 35) & (brightness < 225) &
         (contrast > 12) & (width >= 400) & (height >= 300)).astype(int)
    X = np.column_stack([brightness, contrast, width, height])
    return X, y

def main():
    X, y = make_synthetic_data()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
    model = RandomForestClassifier(n_estimators=120, random_state=42)
    model.fit(Xtr, ytr)
    print(classification_report(yte, model.predict(Xte), target_names=["Needs review", "Readable demo image"]))
    joblib.dump({"model": model, "features": FEATURES,
                 "warning": "Synthetic demo only; not medicine authenticity detection."},
                ROOT / "image_quality_demo.joblib")
    print("Saved image_quality_demo.joblib")

if __name__ == "__main__":
    main()
