# Supply Chain and Delivery Optimization

**Course:** Big Data Analytics and Business Intelligence  
**Institution:** Arba Minch University  
**Group:** C

## Project Overview

This project uses Big Data technologies to analyze supply chain and delivery operations, identify delivery performance patterns, and support data-driven optimization.

## Technologies

- Apache Hadoop 3.3.6
- Apache Spark 3.5.6 (PySpark)
- Python 3.11
- Pandas and NumPy
- Matplotlib
- Power BI (planned)

## Project Structure

```text
Supply-Chain-and-Delivery-Optimization/
├── .gitignore
├── README.md
└── Week 2/
    ├── source_code/
    │   ├── data_cleaning.py
    │   ├── etl_pipeline.py
    │   ├── inspect_logs.py
    │   └── test_spark.py
    └── processed_data/
```

## Week 2: Data Collection and ETL

- Collected the DataCo Supply Chain dataset and access logs.
- Stored raw datasets in HDFS.
- Cleaned and transformed the datasets using PySpark.
- Removed unnecessary personal information and duplicate access-log records.
- Generated delivery performance information.
- Saved cleaned datasets in Parquet format in HDFS.

## Dataset Privacy

Raw CSV files and processed Parquet files are not included in this repository. They are stored separately in HDFS.

## Collaboration

Group members should create separate branches for their work and submit pull requests before merging changes into the main branch.

## Project Status

- Week 1: Proposal completed.
- Week 2: Data collection and ETL completed.
- Week 3: Exploratory Data Analysis and visualization (planned).
