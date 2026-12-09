# Databricks notebook source
from pyspark.sql import functions as F
from delta.tables import DeltaTable

# Notebook parameters
dbutils.widgets.text("catalog", "ibms_iot")
dbutils.widgets.text("source_schema", "bronze")
dbutils.widgets.text("source_table", "device_telemetry")
dbutils.widgets.text("target_schema", "silver")
dbutils.widgets.text("target_table", "device_telemetry_clean")

CATALOG = dbutils.widgets.get("catalog")
SOURCE_SCHEMA = dbutils.widgets.get("source_schema")
SOURCE_TABLE = dbutils.widgets.get("source_table")
TARGET_SCHEMA = dbutils.widgets.get("target_schema")
TARGET_TABLE = dbutils.widgets.get("target_table")

SOURCE = f"{CATALOG}.{SOURCE_SCHEMA}.{SOURCE_TABLE}"
TARGET = f"{CATALOG}.{TARGET_SCHEMA}.{TARGET_TABLE}"

# COMMAND ----------

bronze_df = spark.table(SOURCE)

silver_df = (
    bronze_df
    .withColumn(
        "event_timestamp",
        F.to_timestamp("timestamp")
    )
    .withColumn(
        "device_id",
        F.upper(F.trim(F.col("device_id")))
    )
    .withColumn(
        "device_type",
        F.lower(F.trim(F.col("device_type")))
    )
    .withColumn(
        "mqtt_topic",
        F.trim(F.col("mqtt_topic"))
    )
    .select(
        "device_id",
        "device_type",
        "event_id",
        "temperature",
        "humidity",
        "event_timestamp",
        "received_at",
        "mqtt_topic",
        "source_file",
        "source_file_modification_time",
        "ingested_at"
    )
)

# COMMAND ----------

display(silver_df.limit(10))

# COMMAND ----------

silver_df.select(
    F.count("*").alias("total_records"),
    F.count("event_timestamp").alias("parsed_timestamps")
).display()

# COMMAND ----------

from pyspark.sql.window import Window

window_spec = (
    Window
    .partitionBy("event_id")
    .orderBy(F.col("ingested_at").desc())
)

silver_deduplicated = (
    silver_df
    .withColumn(
        "row_num",
        F.row_number().over(window_spec)
    )
    .filter(F.col("row_num") == 1)
    .drop("row_num")
)

# COMMAND ----------

if not spark.catalog.tableExists(TARGET):
    (
        silver_deduplicated
        .write
        .format("delta")
        .mode("overwrite")
        .saveAsTable(TARGET)
    )
else:
    delta_target = DeltaTable.forName(spark, TARGET)

    (
        delta_target.alias("target")
        .merge(
            silver_deduplicated.alias("source"),
            "target.event_id = source.event_id"
        )
        .whenNotMatchedInsertAll()
        .execute()
    )

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     COUNT(*) AS total_records,
# MAGIC     COUNT(DISTINCT event_id) AS unique_events,
# MAGIC     COUNT(DISTINCT device_id) AS unique_devices,
# MAGIC     MIN(event_timestamp) AS earliest_event,
# MAGIC     MAX(event_timestamp) AS latest_event
# MAGIC FROM ibms_iot.silver.device_telemetry_clean;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 'Bronze' AS layer, COUNT(*) AS records
# MAGIC FROM ibms_iot.bronze.device_telemetry
# MAGIC
# MAGIC UNION ALL
# MAGIC
# MAGIC SELECT 'Silver' AS layer, COUNT(*) AS records
# MAGIC FROM ibms_iot.silver.device_telemetry_clean;