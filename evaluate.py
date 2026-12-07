"""Evaluate the toy image-readability model on synthetic held-out data."""
from pathlib import Path
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from train import make_synthetic_data

ROOT = Path(__file__).resolve().parent
model_file = ROOT / "image_quality_demo.joblib"
if not model_file.exists():
    raise SystemExit("Model not found. Run python train.py first.")
bundle = joblib.load(model_file)
X, y = make_synthetic_data()
_, Xtest, _, ytest = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
pred = bundle["model"].predict(Xtest)
print("Synthetic image-readability demo evaluation")
print("Accuracy:", round(accuracy_score(ytest, pred), 4))
print(classification_report(ytest, pred, target_names=["Needs review", "Readable demo image"]))
print("WARNING: Synthetic metrics do not measure medicine authenticity or real-world performance.")
