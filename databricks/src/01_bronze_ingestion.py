# Databricks notebook source
dbutils.widgets.text("catalog", "ibms_iot")
dbutils.widgets.text("source_path", "s3://ibms-iot-platform-dev-telemetry-a73e4742/raw/telemetry/")
dbutils.widgets.text("target_schema", "bronze")
dbutils.widgets.text("target_table", "device_telemetry")
dbutils.widgets.text(
    "state_volume",
    "/Volumes/ibms_iot/bronze/autoloader_state"
)

CATALOG = dbutils.widgets.get("catalog")
SOURCE_PATH = dbutils.widgets.get("source_path")
TARGET_SCHEMA = dbutils.widgets.get("target_schema")
TARGET_TABLE = dbutils.widgets.get("target_table")
STATE_VOLUME = dbutils.widgets.get("state_volume")

BRONZE_TABLE = f"{CATALOG}.{TARGET_SCHEMA}.{TARGET_TABLE}"

SCHEMA_LOCATION = f"{STATE_VOLUME}/schema"
CHECKPOINT_LOCATION = f"{STATE_VOLUME}/checkpoint"

print(f"Source      : {SOURCE_PATH}")
print(f"Target      : {BRONZE_TABLE}")
print(f"Schema path : {SCHEMA_LOCATION}")
print(f"Checkpoint  : {CHECKPOINT_LOCATION}")

# COMMAND ----------

files = dbutils.fs.ls(SOURCE_PATH)

display(files)

# COMMAND ----------

from pyspark.sql.functions import (
    col,
    current_timestamp
)

telemetry_stream = (
    spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", SCHEMA_LOCATION)
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
        .option("cloudFiles.includeExistingFiles", "true")
        .option("rescuedDataColumn", "_rescued_data")
        .load(SOURCE_PATH)
)

# COMMAND ----------

bronze_stream = (
    telemetry_stream
        .withColumn(
            "source_file",
            col("_metadata.file_path")
        )
        .withColumn(
            "source_file_modification_time",
            col("_metadata.file_modification_time")
        )
        .withColumn(
            "ingested_at",
            current_timestamp()
        )
)

# COMMAND ----------

query = (
    bronze_stream.writeStream
        .format("delta")
        .option("checkpointLocation", CHECKPOINT_LOCATION)
        .option("mergeSchema", "true")
        .trigger(availableNow=True)
        .toTable(BRONZE_TABLE)
)

query.awaitTermination()

print(f"Bronze ingestion completed: {BRONZE_TABLE}")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM ibms_iot.bronze.device_telemetry
# MAGIC LIMIT 10;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS total_records
# MAGIC FROM ibms_iot.bronze.device_telemetry;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     device_id,
# MAGIC     COUNT(*) AS reading_count,
# MAGIC     AVG(temperature) AS avg_temperature,
# MAGIC     AVG(humidity) AS avg_humidity
# MAGIC FROM ibms_iot.bronze.device_telemetry
# MAGIC GROUP BY device_id;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     device_id,
# MAGIC     timestamp,
# MAGIC     ingested_at,
# MAGIC     source_file
# MAGIC FROM ibms_iot.bronze.device_telemetry
# MAGIC LIMIT 10;

# COMMAND ----------

