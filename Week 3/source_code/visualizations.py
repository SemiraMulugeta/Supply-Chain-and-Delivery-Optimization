
import os
import pandas as pd
import matplotlib.pyplot as plt

# Project folders
reports_path = "Week 3/reports"
output_path = "Week 3/visualizations"

os.makedirs(output_path, exist_ok=True)

# Helper function to read Spark CSV output folders
def read_spark_csv(folder):
    path = os.path.join(reports_path, folder)
    files = [
        f for f in os.listdir(path)
        if f.startswith("part-") and f.endswith(".csv")
    ]
    if not files:
        raise FileNotFoundError(f"No CSV part file found in {path}")
    return pd.read_csv(os.path.join(path, files[0]))

# Load KPI datasets
delivery = read_spark_csv("kpi_delivery_performance")
status = read_spark_csv("kpi_delivery_status")
shipping = read_spark_csv("kpi_shipping_mode")

# Load monthly EDA data
monthly = pd.read_csv(
    os.path.join(reports_path, "monthly_orders.csv")
)

# Set chart style
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["font.size"] = 11

# 1. Delivery Performance Bar Chart
plt.figure()
plt.bar(
    delivery["Delivery Performance"],
    delivery["count"]
)
plt.title("Delivery Performance Distribution")
plt.xlabel("Delivery Performance")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(
    os.path.join(output_path, "delivery_performance.png"),
    dpi=300
)
plt.close()

# 2. Delivery Status Pie Chart
plt.figure()
plt.pie(
    status["count"],
    labels=status["Delivery Status"],
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Delivery Status Distribution")
plt.tight_layout()
plt.savefig(
    os.path.join(output_path, "delivery_status.png"),
    dpi=300
)
plt.close()

# 3. Shipping Mode Bar Chart
plt.figure()
plt.bar(
    shipping["Shipping Mode"],
    shipping["count"]
)
plt.title("Orders by Shipping Mode")
plt.xlabel("Shipping Mode")
plt.ylabel("Number of Orders")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig(
    os.path.join(output_path, "shipping_mode.png"),
    dpi=300
)
plt.close()

# 4. Monthly Order Trends
monthly["Month"] = pd.to_datetime(monthly["Month"])
monthly = monthly.sort_values("Month")

plt.figure()
plt.plot(
    monthly["Month"],
    monthly["Orders"],
    marker="o"
)
plt.title("Monthly Order Item Records (2015-2018)")
plt.xlabel("Month")
plt.ylabel("Number of Order Items")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(
    os.path.join(output_path, "monthly_order_trends.png"),
    dpi=300
)
plt.close()

print("\n========== VISUALIZATION COMPLETED ==========")
print("Four charts saved in:", output_path)

for file in os.listdir(output_path):
    if file.endswith(".png"):
        print(file)
