
from pyspark.sql import SparkSession
from pyspark.sql.functions import min, max, count, unix_timestamp, lit

# WEEK 4: DATE INSPECTION

spark = (
    SparkSession.builder
    .appName("Week4_Date_Inspection")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

hdfs_path = "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"

df = spark.read.parquet(hdfs_path)

# Exclude canceled shipments
df = df.filter(df["Delivery Status"] != "Shipping canceled")

print("\n========== DATE RANGE ==========")

df.select(
    min("order date (DateOrders)").alias("Earliest Order Date"),
    max("order date (DateOrders)").alias("Latest Order Date"),
    count("*").alias("Total Records")
).show(truncate=False)

# Convert dates into numeric timestamps
df_numeric = df.withColumn(
    "order_date_numeric",
    unix_timestamp("order date (DateOrders)")
)

# Calculate the 80% chronological cutoff
dates = df_numeric.approxQuantile(
    "order_date_numeric",
    [0.80],
    0.01
)

split_date = dates[0]

print("80% Training Cutoff Date:")

df_numeric.filter(
    df_numeric["order_date_numeric"] == split_date
).select("order date (DateOrders)").show(1)

# Count training and testing records
training_count = df_numeric.filter(
    df_numeric["order_date_numeric"] <= split_date
).count()

testing_count = df_numeric.filter(
    df_numeric["order_date_numeric"] > split_date
).count()

print("Training records:", training_count)
print("Testing records:", testing_count)

spark.stop()
