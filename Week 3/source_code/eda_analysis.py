
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, count, round, date_format
)

# Create Spark session
spark = SparkSession.builder \
    .appName("Week3_EDA_Analysis") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# Read cleaned dataset from HDFS
df = spark.read.parquet(
    "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"
)

# Create output directory
output_dir = "Week 3/reports"
os.makedirs(output_dir, exist_ok=True)

print("\n========== DATASET OVERVIEW ==========")

total_records = df.count()
total_columns = len(df.columns)

print("Total records:", total_records)
print("Total columns:", total_columns)

# Missing value analysis
print("\n========== MISSING VALUE ANALYSIS ==========")

missing_data = []

for column in df.columns:
    missing_count = df.filter(
        col(column).isNull()
    ).count()

    missing_data.append((column, missing_count))

missing_df = spark.createDataFrame(
    missing_data, ["Column", "Missing Values"]
)

missing_df.orderBy(
    col("Missing Values").desc()
).show(47, truncate=False)

# Delivery Performance analysis
print("\n========== DELIVERY PERFORMANCE ==========")

performance = df.groupBy("Delivery Performance") \
    .agg(count("*").alias("Orders")) \
    .withColumn(
        "Percentage",
        round(col("Orders") / total_records * 100, 2)
    ).orderBy(col("Orders").desc())

performance.show()

performance.toPandas().to_csv(
    f"{output_dir}/delivery_performance.csv",
    index=False
)

# Original Delivery Status analysis
print("\n========== ORIGINAL DELIVERY STATUS ==========")

delivery_status = df.groupBy("Delivery Status") \
    .agg(count("*").alias("Orders")) \
    .withColumn(
        "Percentage",
        round(col("Orders") / total_records * 100, 2)
    ).orderBy(col("Orders").desc())

delivery_status.show()

delivery_status.toPandas().to_csv(
    f"{output_dir}/delivery_status.csv",
    index=False
)

# Shipping mode analysis
print("\n========== SHIPPING MODE ANALYSIS ==========")

shipping = df.groupBy("Shipping Mode") \
    .agg(count("*").alias("Orders")) \
    .withColumn(
        "Percentage",
        round(col("Orders") / total_records * 100, 2)
    ).orderBy(col("Orders").desc())

shipping.show()

shipping.toPandas().to_csv(
    f"{output_dir}/shipping_mode.csv",
    index=False
)

# Market analysis
print("\n========== MARKET ANALYSIS ==========")

market = df.groupBy("Market") \
    .agg(count("*").alias("Orders")) \
    .withColumn(
        "Percentage",
        round(col("Orders") / total_records * 100, 2)
    ).orderBy(col("Orders").desc())

market.show()

market.toPandas().to_csv(
    f"{output_dir}/market_analysis.csv",
    index=False
)

# Monthly order trends
print("\n========== MONTHLY ORDER TRENDS ==========")

monthly = df.groupBy(
    date_format(
        col("order date (DateOrders)"), "yyyy-MM"
    ).alias("Month")
).agg(
    count("*").alias("Orders")
).orderBy("Month")

monthly.show(50)

monthly.toPandas().to_csv(
    f"{output_dir}/monthly_orders.csv",
    index=False
)

# Save missing value analysis
missing_df.toPandas().to_csv(
    f"{output_dir}/missing_values.csv",
    index=False
)

print("\n========== EDA COMPLETED ==========")
print("Analysis files saved in:", output_dir)

spark.stop()
