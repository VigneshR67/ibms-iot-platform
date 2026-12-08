# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE EXTERNAL LOCATION ibms_telemetry_raw
# MAGIC URL 's3://ibms-iot-platform-dev-telemetry-a73e4742/raw/telemetry/'
# MAGIC WITH (STORAGE CREDENTIAL ibms_s3_credential)
# MAGIC COMMENT 'IBMS raw IoT telemetry from AWS S3';

# COMMAND ----------

# DBTITLE 1,Readonly
# MAGIC %sql
# MAGIC CREATE EXTERNAL LOCATION ibms_telemetry_readonly
# MAGIC URL 's3://ibms-iot-platform-dev-telemetry-a73e4742/raw/telemetry/'
# MAGIC WITH (STORAGE CREDENTIAL ibms_s3_credential_test)
# MAGIC COMMENT 'Read-only access to IBMS raw telemetry';

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE EXTERNAL LOCATION IF NOT EXISTS ibms_managed_storage
# MAGIC URL 's3://ibms-iot-platform-dev-telemetry-a73e4742/uc-managed/'
# MAGIC WITH (STORAGE CREDENTIAL ibms_s3_credential)
# MAGIC COMMENT 'Managed storage for the IBMS Unity Catalog';

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE CATALOG ibms_iot
# MAGIC MANAGED LOCATION 's3://ibms-iot-platform-dev-telemetry-a73e4742/uc-managed/ibms_iot/'
# MAGIC COMMENT 'Intelligent Building Management System IoT platform';

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS ibms_iot.bronze
# MAGIC COMMENT 'Raw IoT telemetry ingestion layer';
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS ibms_iot.silver
# MAGIC COMMENT 'Cleansed and validated IoT telemetry layer';
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS ibms_iot.gold
# MAGIC COMMENT 'Business-ready aggregations and ML feature datasets';
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC Describe catalog extended ibms_iot

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE VOLUME IF NOT EXISTS
# MAGIC ibms_iot.bronze.autoloader_state
# MAGIC COMMENT 'Persistent schema and checkpoint storage for IBMS Auto Loader';