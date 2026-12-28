
from pathlib import Path
import joblib
import pandas as pd

from pyspark.sql import SparkSession
from pyspark.sql.functions import year, month, dayofweek

# ==========================================
# WEEK 4: MODEL VERIFICATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODELS_DIR = BASE_DIR / "Week 4" / "models"

HDFS_PATH = (
    "hdfs://localhost:9000/"
    "supplychain/processed/cleaned_supplychain"
)

# Start Spark
spark = (
    SparkSession.builder
    .appName("Week4_Model_Verification")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

# Load cleaned dataset
df = spark.read.parquet(HDFS_PATH)

df = df.filter(
    df["Delivery Status"] != "Shipping canceled"
)

# Recreate the same engineered features
df = (
    df.withColumn("order_year", year("order date (DateOrders)"))
      .withColumn("order_month", month("order date (DateOrders)"))
      .withColumn("order_day_of_week", dayofweek("order date (DateOrders)"))
)

numeric_features = [
    "Days for shipment (scheduled)",
    "Order Item Quantity",
    "Order Item Discount Rate",
    "Order Item Product Price",
    "Product Price",
    "order_year",
    "order_month",
    "order_day_of_week",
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

all_features = numeric_features + categorical_features

# Select a small sample
sample = df.select(*all_features).limit(5).toPandas()

print("\n========== MODEL VERIFICATION ==========")

model_files = [
    "logistic_regression.joblib",
    "decision_tree.joblib",
    "random_forest.joblib",
    "gradient_boosting.joblib",
]

for filename in model_files:

    model_path = MODELS_DIR / filename

    print("\nTesting:", filename)

    model = joblib.load(model_path)

    predictions = model.predict(sample)

    print("Predictions:", predictions.tolist())

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(sample)[:, 1]
        print(
            "Late delivery probabilities:",
            probabilities.round(3).tolist()
        )

    print("Model loaded and prediction successful!")

print("\nAll four models passed verification.")

spark.stop()
