
import os
import sys

# Use the project's Python virtual environment
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

# Create Spark session
spark = (
    SparkSession.builder
    .appName("SupplyChainETL")
    .master("local[*]")
    .getOrCreate()
)

# Read original dataset from Hadoop HDFS
input_path = "hdfs://localhost:9000/supplychain/raw/DataCoSupplyChainDataset.csv"

df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .option("multiLine", "true")
    .option("escape", '"')
    .csv(input_path)
)

# Display dataset information
print("===== DATASET SCHEMA =====")
df.printSchema()

print("===== FIRST 10 RECORDS =====")
df.show(10, truncate=False)

print("===== DATASET SUMMARY =====")
print("Total records:", df.count())
print("Total columns:", len(df.columns))

spark.stop()
