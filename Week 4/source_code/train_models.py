
from pathlib import Path
import json
import joblib
import pandas as pd

from pyspark.sql import SparkSession

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# ==================================================
# 1. PROJECT PATHS AND CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODELS_DIR = BASE_DIR / "Week 4" / "models"
REPORTS_DIR = BASE_DIR / "Week 4" / "reports"

MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

HDFS_PATH = (
    "hdfs://localhost:9000/"
    "supplychain/processed/cleaned_supplychain"
)

SPLIT_DATE = "2017-04-15"

# ==================================================
# 2. START SPARK AND LOAD DATA
# ==================================================

spark = (
    SparkSession.builder
    .appName("Week4_ML_Training")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

print("\n========== LOADING DATASET ==========")

df = spark.read.parquet(HDFS_PATH)

# Exclude canceled shipments
df = df.filter(
    df["Delivery Status"] != "Shipping canceled"
)

# ==================================================
# 3. FEATURE SELECTION
# ==================================================

target = "Late_delivery_risk"

numeric_features = [
    "Days for shipment (scheduled)",
    "Order Item Quantity",
    "Order Item Discount Rate",
    "Order Item Product Price",
    "Product Price",
]

categorical_features = [
    "Type",
    "Shipping Mode",
    "Market",
    "Order Region",
    "Customer Segment",
    "Category Name",
    "Department Name",
]

date_features = [
    "order_year",
    "order_month",
    "order_day_of_week",
]

# Create date-based features
from pyspark.sql.functions import year, month, dayofweek

df = (
    df.withColumn("order_year", year("order date (DateOrders)"))
      .withColumn("order_month", month("order date (DateOrders)"))
      .withColumn("order_day_of_week", dayofweek("order date (DateOrders)"))
)

all_features = numeric_features + categorical_features + date_features

print("Selected features:", len(all_features))

# Keep only the target, selected features, and date
selected_columns = (
    all_features
    + [target, "order date (DateOrders)"]
)

df = df.select(*selected_columns)

# Convert Spark DataFrame to Pandas
data = df.toPandas()

print("Total records:", len(data))

# ==================================================
# 4. PREPARE TARGET AND FEATURES
# ==================================================

data[target] = data[target].astype(int)

data["order date (DateOrders)"] = pd.to_datetime(
    data["order date (DateOrders)"]
)

# Chronological training/testing split
cutoff = pd.Timestamp(SPLIT_DATE)

train_data = data[
    data["order date (DateOrders)"] <= cutoff
].copy()

test_data = data[
    data["order date (DateOrders)"] > cutoff
].copy()

X_train = train_data[all_features]
y_train = train_data[target]

X_test = test_data[all_features]
y_test = test_data[target]

print("\n========== DATA SPLIT ==========")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())

# ==================================================
# 5. DATA PREPROCESSING
# ==================================================

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features + date_features),
    ("categorical", categorical_pipeline, categorical_features)
])

# ==================================================
# 6. DEFINE MACHINE LEARNING MODELS
# ==================================================

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ),

    "Decision Tree": DecisionTreeClassifier(
        class_weight="balanced",
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        random_state=42
    )
}

# ==================================================
# 7. TRAIN AND EVALUATE MODELS
# ==================================================

results = []

for model_name, model in models.items():

    print("\n======================================")
    print("TRAINING:", model_name)
    print("======================================")

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", model)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, zero_division=0
    )
    recall = recall_score(
        y_test, predictions, zero_division=0
    )
    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

    # Save trained model
    model_filename = (
        model_name.lower().replace(" ", "_") + ".joblib"
    )

    joblib.dump(
        pipeline,
        MODELS_DIR / model_filename
    )

    # Save confusion matrix
    matrix = confusion_matrix(y_test, predictions)

    matrix_df = pd.DataFrame(
        matrix,
        index=["Actual Non-Late", "Actual Late"],
        columns=["Predicted Non-Late", "Predicted Late"]
    )

    matrix_df.to_csv(
        REPORTS_DIR /
        f"{model_name.lower().replace(' ', '_')}_confusion_matrix.csv"
    )

    # Save detailed classification report
    report = classification_report(
        y_test,
        predictions,
        zero_division=0
    )

    with open(
        REPORTS_DIR /
        f"{model_name.lower().replace(' ', '_')}_classification_report.txt",
        "w"
    ) as file:
        file.write(report)

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))

# ==================================================
# 8. SAVE MODEL COMPARISON REPORT
# ==================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1 Score",
    ascending=False
)

results_df.to_csv(
    REPORTS_DIR / "model_comparison.csv",
    index=False
)

print("\n========== MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

best_model = results_df.iloc[0]["Model"]

print("\nBest model based on F1 Score:", best_model)

with open(
    REPORTS_DIR / "best_model.txt",
    "w"
) as file:
    file.write(f"Best model based on F1 Score: {best_model}\n")

print("\nAll models and reports saved successfully!")

spark.stop()
