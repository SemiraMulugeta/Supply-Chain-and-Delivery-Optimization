
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import countDistinct, col

spark = SparkSession.builder \
    .appName("Week3_Order_Validation") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet(
    "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"
)

print("\n===== ORDER-LEVEL CONSISTENCY CHECK =====")

order_check = df.groupBy("Order Id").agg(
    countDistinct("Delivery Status").alias("Delivery Status Count"),
    countDistinct("Delivery Performance").alias("Delivery Performance Count"),
    countDistinct("Shipping Mode").alias("Shipping Mode Count"),
    countDistinct("Market").alias("Market Count"),
    countDistinct("Days for shipping (real)").alias("Actual Shipping Days Count"),
    countDistinct("Days for shipment (scheduled)").alias("Scheduled Shipping Days Count")
)

for column in [
    "Delivery Status Count",
    "Delivery Performance Count",
    "Shipping Mode Count",
    "Market Count",
    "Actual Shipping Days Count",
    "Scheduled Shipping Days Count"
]:
    inconsistent = order_check.filter(
        col(column) > 1
    ).count()

    print(f"{column}: {inconsistent} inconsistent orders")

print("\n===== ORDER ITEM DISTRIBUTION =====")

order_check.selectExpr(
    "MIN(`Delivery Status Count`) AS Minimum",
    "MAX(`Delivery Status Count`) AS Maximum"
).show()

print("Validation completed.")

spark.stop()
