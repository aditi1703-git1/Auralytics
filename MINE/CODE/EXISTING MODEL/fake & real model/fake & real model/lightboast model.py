import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from lightgbm import LGBMClassifier
import joblib

# -----------------------------------------
# ✅ Load CSV
# -----------------------------------------
df = pd.read_csv("C:/Users/HARINI SRI/Music/grand final features.csv")

# -----------------------------------------
# ✅ Encode label column (real → 0, fake → 1)
# -----------------------------------------
df["type"] = df["type"].map({"real": 0, "fake": 1})

# -----------------------------------------
# ✅ Drop NON-NUMERIC columns
# -----------------------------------------
X = df.drop(columns=["filename", "Source.Name", "Segment_Start", "type"], errors='ignore')
y = df["type"]

# -----------------------------------------
# ✅ Train-Test Split
# -----------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# -----------------------------------------
# ✅ LightGBM Model
# -----------------------------------------
model = LGBMClassifier(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8
)

# Train
model.fit(X_train, y_train)

# Predict
pred = model.predict(X_test)

# -----------------------------------------
# ✅ Results
# -----------------------------------------
print("\n✅ Accuracy:", accuracy_score(y_test, pred))
print("\n📌 Classification Report:\n", classification_report(y_test, pred))

# -----------------------------------------
# ✅ Save model
# -----------------------------------------
joblib.dump(model, "deepfake_lightgbm.pkl")
print("\n💾 Model saved as deepfake_lightgbm.pkl")
