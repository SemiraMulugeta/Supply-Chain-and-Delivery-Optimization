import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Week3_SupplyChain_Analysis") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet(
    "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"
)

print("\n===== WEEK 3 DATA CONNECTION TEST =====")
print("Total records:", df.count())
print("Total columns:", len(df.columns))

print("\n===== COLUMN NAMES =====")
print(df.columns)

print("\n===== SAMPLE DATA =====")
df.show(5, truncate=False)

spark.stop()