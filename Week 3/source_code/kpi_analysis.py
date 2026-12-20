
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, avg, sum as spark_sum,
    round as spark_round
)

spark = SparkSession.builder \
    .appName("Week3_KPI_Analysis") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet(
    "hdfs://localhost:9000/supplychain/processed/cleaned_supplychain"
)

# Output folder
output_path = "Week 3/reports"
os.makedirs(output_path, exist_ok=True)

# One row per unique order
orders = df.dropDuplicates(["Order Id"])
total_orders = orders.count()

print("\n========== SUPPLY CHAIN KPI ANALYSIS ==========")
print(f"\nTotal Unique Orders: {total_orders}")

# 1. Delivery Performance
delivery_kpis = orders.groupBy("Delivery Performance") \
    .count() \
    .withColumn(
        "Percentage",
        spark_round(col("count") / total_orders * 100, 2)
    )

delivery_kpis.show()

delivery_kpis.coalesce(1).write.mode("overwrite").option(
    "header", True
).csv(output_path + "/kpi_delivery_performance")

# 2. Delivery Status
status_kpis = orders.groupBy("Delivery Status") \
    .count() \
    .withColumn(
        "Percentage",
        spark_round(col("count") / total_orders * 100, 2)
    )

status_kpis.show()

status_kpis.coalesce(1).write.mode("overwrite").option(
    "header", True
).csv(output_path + "/kpi_delivery_status")

# 3. Shipping Mode
shipping_kpis = orders.groupBy("Shipping Mode") \
    .count() \
    .withColumn(
        "Percentage",
        spark_round(col("count") / total_orders * 100, 2)
    )

shipping_kpis.show()

shipping_kpis.coalesce(1).write.mode("overwrite").option(
    "header", True
).csv(output_path + "/kpi_shipping_mode")

# 4. Shipping Time
shipping_time = orders.select(
    spark_round(avg("Days for shipping (real)"), 2)
        .alias("Average Actual Shipping Days"),
    spark_round(avg("Days for shipment (scheduled)"), 2)
        .alias("Average Scheduled Shipping Days")
)

shipping_time.show()

shipping_time.coalesce(1).write.mode("overwrite").option(
    "header", True
).csv(output_path + "/kpi_shipping_time")

# 5. Market Distribution
market_kpis = orders.groupBy("Market") \
    .count() \
    .withColumn(
        "Percentage",
        spark_round(col("count") / total_orders * 100, 2)
    )

market_kpis.show()

market_kpis.coalesce(1).write.mode("overwrite").option(
    "header", True
).csv(output_path + "/kpi_market_distribution")

# 6. Sales KPIs
sales_kpis = df.groupBy("Order Id").agg(
    spark_sum("Sales").alias("Order Sales")
)

sales_summary = sales_kpis.select(
    spark_round(spark_sum("Order Sales"), 2)
        .alias("Total Sales"),
    spark_round(avg("Order Sales"), 2)
        .alias("Average Order Value")
)

sales_summary.show()

sales_summary.coalesce(1).write.mode("overwrite").option(
    "header", True
).csv(output_path + "/kpi_sales_summary")

print("\n========== KPI EXPORT COMPLETED ==========")
print("All six KPI datasets saved in:", output_path)

spark.stop()
