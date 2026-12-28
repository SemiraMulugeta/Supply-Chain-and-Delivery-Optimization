
from pathlib import Path
import joblib
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# WEEK 4: RANDOM FOREST FEATURE IMPORTANCE
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODELS_DIR = BASE_DIR / "Week 4" / "models"
REPORTS_DIR = BASE_DIR / "Week 4" / "reports"
VISUALIZATIONS_DIR = BASE_DIR / "Week 4" / "visualizations"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
VISUALIZATIONS_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODELS_DIR / "random_forest.joblib"

print("\n========== FEATURE IMPORTANCE ANALYSIS ==========")

# Load the trained Random Forest pipeline
model = joblib.load(MODEL_PATH)

# Get the fitted preprocessing and classifier steps
preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

# Get feature names after preprocessing
feature_names = preprocessor.get_feature_names_out()

# Get Random Forest importance scores
importance_scores = classifier.feature_importances_

# Create a results DataFrame
importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance_scores
})

# Sort from most to least important
importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

# Save all feature importance results
importance_df.to_csv(
    REPORTS_DIR / "feature_importance.csv",
    index=False
)

print("\n========== TOP 15 IMPORTANT FEATURES ==========")
print(importance_df.head(15).to_string(index=False))

# Visualize the top 15 features
top_features = importance_df.head(15).sort_values(
    by="Importance",
    ascending=True
)

plt.figure(figsize=(11, 7))

plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.xlabel("Importance Score")
plt.ylabel("Features")
plt.title("Random Forest - Top 15 Feature Importance")

plt.tight_layout()

# Save visualization
chart_path = (
    VISUALIZATIONS_DIR /
    "random_forest_feature_importance.png"
)

plt.savefig(chart_path, dpi=300, bbox_inches="tight")

plt.close()

print("\nFeature importance report saved successfully.")
print("Chart saved to:", chart_path)

print("\nAnalysis completed successfully!")
