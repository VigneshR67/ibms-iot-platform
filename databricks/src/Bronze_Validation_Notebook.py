# Databricks notebook source
# MAGIC %sql
# MAGIC DESCRIBE TABLE EXTENDED ibms_iot.bronze.device_telemetry;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     COUNT(*) AS total_records,
# MAGIC     COUNT(DISTINCT device_id) AS unique_devices,
# MAGIC     COUNT(DISTINCT event_id) AS unique_events,
# MAGIC     MIN(ingested_at) AS first_ingestion,
# MAGIC     MAX(ingested_at) AS latest_ingestion
# MAGIC FROM ibms_iot.bronze.device_telemetry;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     COUNT(*) AS total_records,
# MAGIC     SUM(CASE WHEN device_id IS NULL THEN 1 ELSE 0 END) AS missing_device_id,
# MAGIC     SUM(CASE WHEN temperature IS NULL THEN 1 ELSE 0 END) AS missing_temperature,
# MAGIC     SUM(CASE WHEN humidity IS NULL THEN 1 ELSE 0 END) AS missing_humidity,
# MAGIC     SUM(CASE WHEN event_id IS NULL THEN 1 ELSE 0 END) AS missing_event_id,
# MAGIC     SUM(CASE WHEN timestamp IS NULL THEN 1 ELSE 0 END) AS missing_timestamp
# MAGIC FROM ibms_iot.bronze.device_telemetry;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     event_id,
# MAGIC     COUNT(*) AS occurrences
# MAGIC FROM ibms_iot.bronze.device_telemetry
# MAGIC GROUP BY event_id
# MAGIC HAVING COUNT(*) > 1
# MAGIC ORDER BY occurrences DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC     COUNT(*) AS rescued_records
# MAGIC FROM ibms_iot.bronze.device_telemetry
# MAGIC WHERE _rescued_data IS NOT NULL;

# COMMAND ----------

