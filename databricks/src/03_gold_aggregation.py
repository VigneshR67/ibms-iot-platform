# Databricks notebook source
from pyspark.sql import functions as F
from delta.tables import DeltaTable

# Parameters
dbutils.widgets.text("catalog", "ibms_iot")
dbutils.widgets.text("source_schema", "silver")
dbutils.widgets.text("source_table", "device_telemetry_clean")
dbutils.widgets.text("target_schema", "gold")
dbutils.widgets.text("target_table", "device_telemetry_gold")
dbutils.widgets.text("window_duration", "5 minutes")

CATALOG = dbutils.widgets.get("catalog")
SOURCE_SCHEMA = dbutils.widgets.get("source_schema")
SOURCE_TABLE = dbutils.widgets.get("source_table")
TARGET_SCHEMA = dbutils.widgets.get("target_schema")
TARGET_TABLE = dbutils.widgets.get("target_table")
WINDOW_DURATION = dbutils.widgets.get("window_duration")

SOURCE = f"{CATALOG}.{SOURCE_SCHEMA}.{SOURCE_TABLE}"
TARGET = f"{CATALOG}.{TARGET_SCHEMA}.{TARGET_TABLE}"

# COMMAND ----------

# Use UTC for consistent window boundaries
spark.conf.set("spark.sql.session.timeZone", "UTC")

silver_df = spark.table(SOURCE)

# Fail fast if event timestamps cannot be used
if silver_df.filter(
    F.col("event_timestamp").isNull()
).limit(1).count() > 0:
    raise ValueError("Silver contains null event timestamps")

gold_df = (
    silver_df
    .groupBy(
        "device_id",
        F.window(
            F.col("event_timestamp"),
            WINDOW_DURATION
        ).alias("time_window")
    )
    .agg(
        F.first("device_type", ignorenulls=True).alias("device_type"),

        F.avg("temperature").alias("avg_temperature"),
        F.min("temperature").alias("min_temperature"),
        F.max("temperature").alias("max_temperature"),

        F.avg("humidity").alias("avg_humidity"),
        F.min("humidity").alias("min_humidity"),
        F.max("humidity").alias("max_humidity"),

        F.count("*").alias("reading_count")
    )
    .select(
        "device_id",
        "device_type",
        F.col("time_window.start").alias("window_start"),
        F.col("time_window.end").alias("window_end"),
        "avg_temperature",
        "min_temperature",
        "max_temperature",
        (
            F.col("max_temperature") -
            F.col("min_temperature")
        ).alias("temperature_range"),
        "avg_humidity",
        "min_humidity",
        "max_humidity",
        "reading_count"
    )
)

# COMMAND ----------

display(
    gold_df.orderBy("device_id", "window_start")
)

# COMMAND ----------

if not spark.catalog.tableExists(TARGET):

    (
        gold_df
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
            gold_df.alias("source"),
            """
            target.device_id = source.device_id
            AND target.window_start = source.window_start
            """
        )
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )

print(f"Gold aggregation completed: {TARGET}")

# COMMAND ----------

# DBTITLE 1,Gold Validation
# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM ibms_iot.gold.device_telemetry_gold
# MAGIC ORDER BY device_id, window_start;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     SUM(reading_count) AS total_source_readings,
# MAGIC     COUNT(*) AS total_aggregated_windows,
# MAGIC     COUNT(DISTINCT device_id) AS total_devices
# MAGIC FROM ibms_iot.gold.device_telemetry_gold;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     device_id,
# MAGIC     window_start,
# MAGIC     avg_temperature,
# MAGIC     min_temperature,
# MAGIC     max_temperature,
# MAGIC     avg_humidity,
# MAGIC     reading_count
# MAGIC FROM ibms_iot.gold.device_telemetry_gold
# MAGIC ORDER BY device_id, window_start;