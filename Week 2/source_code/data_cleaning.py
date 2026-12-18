
import os
import sys

# Use the project's virtual environment
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Create Spark session
spark = (
    SparkSession.builder
    .appName("SupplyChainDataCleaning")
    .master("local[*]")
    .getOrCreate()
)

# Read original dataset from HDFS
input_path = "hdfs://localhost:9000/supplychain/raw/DataCoSupplyChainDataset.csv"

df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .option("multiLine", "true")
    .option("escape", '"')
    .csv(input_path)
)

print("Original records:", df.count())
print("Original columns:", len(df.columns))

# Remove unnecessary customer personal information
sensitive_columns = [
    "Customer Email",
    "Customer Fname",
    "Customer Lname",
    "Customer Password",
    "Customer Street",
    "Customer Zipcode"
]

clean_df = df.drop(
    *sensitive_columns,
    "Order Zipcode",
    "Product Description"
)


print("\nAfter removing unnecessary personal information:")
print("Records:", clean_df.count())
print("Columns:", len(clean_df.columns))

print("\nRemaining columns:")
print(clean_df.columns)


from pyspark.sql.functions import sum, when, col, to_date, to_timestamp

# Analyze missing values in each column
print("\n===== MISSING VALUE ANALYSIS =====")

missing_values = clean_df.select([
    sum(
        when(
            col(column).isNull() | (col(column) == ""),
            1
        ).otherwise(0)
    ).alias(column)
    for column in clean_df.columns
])

missing_values.show(truncate=False, vertical=True)


# Check duplicate records
print("\n===== DUPLICATE RECORD ANALYSIS =====")

total_records = clean_df.count()
unique_records = clean_df.dropDuplicates().count()
duplicate_records = total_records - unique_records

print("Total records:", total_records)
print("Unique records:", unique_records)
print("Duplicate records:", duplicate_records)


# Convert order and shipping date columns
print("\n===== DATE CONVERSION =====")

clean_df = clean_df.withColumn(
    "order date (DateOrders)",
    to_date(col("order date (DateOrders)"), "M/d/yyyy H:mm")
)

clean_df = clean_df.withColumn(
    "shipping date (DateOrders)",
    to_date(col("shipping date (DateOrders)"), "M/d/yyyy H:mm")
)

print("Order date type:",
      clean_df.schema["order date (DateOrders)"].dataType)

print("Shipping date type:",
      clean_df.schema["shipping date (DateOrders)"].dataType)

clean_df.select(
    "order date (DateOrders)",
    "shipping date (DateOrders)"
).show(10, truncate=False)


# Validate actual delivery duration
from pyspark.sql.functions import datediff

print("\n===== DELIVERY DURATION VALIDATION =====")

clean_df = clean_df.withColumn(
    "Calculated Shipping Days",
    datediff(
        col("shipping date (DateOrders)"),
        col("order date (DateOrders)")
    )
)

clean_df.select(
    "Order Id",
    "Days for shipping (real)",
    "Calculated Shipping Days",
    "Days for shipment (scheduled)"
).show(10, truncate=False)


# Compare calculated and actual shipping duration
print("\n===== SHIPPING DURATION CONSISTENCY CHECK =====")

matching_records = clean_df.filter(
    col("Days for shipping (real)") ==
    col("Calculated Shipping Days")
).count()

mismatched_records = clean_df.count() - matching_records

print("Matching records:", matching_records)
print("Mismatched records:", mismatched_records)


# Analyze delivery performance
print("\n===== DELIVERY PERFORMANCE ANALYSIS =====")

from pyspark.sql.functions import when

clean_df = clean_df.withColumn(
    "Delivery Performance",
    when(
        col("Days for shipping (real)") <
        col("Days for shipment (scheduled)"),
        "Early"
    ).when(
        col("Days for shipping (real)") ==
        col("Days for shipment (scheduled)"),
        "On Time"
    ).otherwise("Late")
)

clean_df.groupBy("Delivery Performance").count().show()


# Save cleaned dataset to HDFS in Parquet format
print("\n===== SAVING CLEANED DATASET =====")

output_path = "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"

clean_df.write.mode("overwrite").parquet(output_path)

print("Cleaned dataset saved successfully!")
print("HDFS location:", output_path)


# Verify saved Parquet dataset
print("\n===== PARQUET DATA VERIFICATION =====")

verified_df = spark.read.parquet(
    "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"
)

print("Verified records:", verified_df.count())
print("Verified columns:", len(verified_df.columns))

verified_df.printSchema()

spark.stop()
