
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("InspectAccessLogs")
    .master("local[*]")
    .getOrCreate()
)

input_path = "hdfs://localhost:9000/supplychain/raw/tokenized_access_logs.csv"

logs_df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(input_path)
)

print("\n===== ACCESS LOG DATASET =====")

print("Total records:", logs_df.count())
print("Total columns:", len(logs_df.columns))

print("\n===== COLUMN NAMES =====")
print(logs_df.columns)

print("\n===== DATA SCHEMA =====")
logs_df.printSchema()

print("\n===== FIRST 10 RECORDS =====")
logs_df.show(10, truncate=False)


# Check missing values
from pyspark.sql.functions import col, sum, when

print("\n===== ACCESS LOG MISSING VALUES =====")

logs_df.select([
    sum(when(col(c).isNull() | (col(c) == ""), 1).otherwise(0)).alias(c)
    for c in logs_df.columns
]).show(truncate=False)

# Check duplicates
print("\n===== ACCESS LOG DUPLICATE CHECK =====")

total = logs_df.count()
unique = logs_df.dropDuplicates().count()

print("Total records:", total)
print("Unique records:", unique)
print("Duplicate records:", total - unique)


# Clean access logs
print("\n===== CLEANING ACCESS LOGS =====")

clean_logs_df = logs_df.dropDuplicates()

# Remove IP addresses for privacy
clean_logs_df = clean_logs_df.drop("ip")

print("Original records:", total)
print("Records after removing duplicates:", clean_logs_df.count())
print("Columns after removing IP:", len(clean_logs_df.columns))

print("\nCleaned access log columns:")
print(clean_logs_df.columns)

# Convert Date column to proper date-time format
from pyspark.sql.functions import to_timestamp

clean_logs_df = clean_logs_df.withColumn(
    "Date",
    to_timestamp(col("Date"), "M/d/yyyy H:mm")
)

print("\n===== DATE CONVERSION CHECK =====")
clean_logs_df.printSchema()

print("Records with invalid dates:",
      clean_logs_df.filter(col("Date").isNull()).count())

# Save cleaned access logs in Parquet format
output_path = "hdfs://localhost:9000/supplychain/processed/cleaned_access_logs"

clean_logs_df.write.mode("overwrite").parquet(output_path)

print("\n===== ACCESS LOG STORAGE VERIFICATION =====")

verified_logs = spark.read.parquet(output_path)

print("Verified records:", verified_logs.count())
print("Verified columns:", len(verified_logs.columns))
verified_logs.printSchema()
spark.stop()
