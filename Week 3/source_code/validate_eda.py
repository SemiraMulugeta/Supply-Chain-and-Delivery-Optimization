
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    count, countDistinct, date_format, col
)

spark = SparkSession.builder \
    .appName("Week3_EDA_Validation") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet(
    "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"
)

print("\n===== RECORDS VS UNIQUE ORDERS =====")
print("Total records:", df.count())
print("Unique order IDs:", df.select("Order Id").distinct().count())
print("Unique order item IDs:", df.select("Order Item Id").distinct().count())

print("\n===== MONTHLY RECORDS AND UNIQUE ORDERS =====")

monthly = df.groupBy(
    date_format(
        col("order date (DateOrders)"), "yyyy-MM"
    ).alias("Month")
).agg(
    count("*").alias("Records"),
    countDistinct("Order Id").alias("Unique Orders")
).orderBy("Month")

monthly.show(50, truncate=False)

print("\n===== DATE RANGE =====")
df.selectExpr(
    "MIN(`order date (DateOrders)`) AS First_Order_Date",
    "MAX(`order date (DateOrders)`) AS Last_Order_Date"
).show(truncate=False)

spark.stop()
