
from pyspark.sql import SparkSession

# ==========================================
# WEEK 4: MACHINE LEARNING
# Feature Inspection
# ==========================================

spark = (
    SparkSession.builder
    .appName("Week4_Feature_Inspection")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

# Read cleaned supply chain dataset from HDFS
hdfs_path = "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"

df = spark.read.parquet(hdfs_path)

# Exclude canceled shipments
df = df.filter(df["Delivery Status"] != "Shipping canceled")

print("\n========== DATASET OVERVIEW ==========")
print("Total completed delivery records:", df.count())
print("Total columns:", len(df.columns))

print("\n========== DATA TYPES ==========")
df.printSchema()

print("\n========== TARGET DISTRIBUTION ==========")
df.groupBy("Late_delivery_risk").count().show()

print("\n========== ORDER STATUS VALUES ==========")
df.groupBy("Order Status").count().show(truncate=False)

print("\n========== SHIPPING MODE VALUES ==========")
df.groupBy("Shipping Mode").count().show(truncate=False)

print("\n========== CUSTOMER SEGMENTS ==========")
df.groupBy("Customer Segment").count().show(truncate=False)

print("\n========== SAMPLE FEATURES ==========")
df.select(
    "Late_delivery_risk",
    "Type",
    "Shipping Mode",
    "Market",
    "Customer Segment",
    "Days for shipment (scheduled)",
    "order date (DateOrders)"
).show(5, truncate=False)

spark.stop()
