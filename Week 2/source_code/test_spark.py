
import os
import sys

# Tell Spark to use this project's virtual environment
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("SupplyChainETL")
    .master("local[*]")
    .getOrCreate()
)

data = [
    ("Delivery", 3),
    ("Shipping", 5),
    ("Warehouse", 2)
]

df = spark.createDataFrame(data, ["Activity", "Days"])

df.show()

spark.stop()
