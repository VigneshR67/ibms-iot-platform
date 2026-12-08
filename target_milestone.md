M1 - AWS Foundation
Terraform
   │
   ├── VPC
   ├── Subnets
   ├── Security Groups
   └── IAM

ibms-iot-telemetry
sheet based calculation in easy dashboards

M2 - IOT
AWS IoT Core
   │
   ├── Thing
   ├── Certificate
   ├── Policy
   └── IoT Rule

M3 - Storage
IoT Core
    │
    ▼
    S3

Python simulator
      ↓
AWS IoT Core
      ↓
S3

M4 - Databricks
S3
 ↓
Unity Catalog
 ↓
Auto Loader
 ↓
Bronze
 ↓
Silver
 ↓
Gold

M5 - ML
Gold
 ↓
Feature Table
 ↓
Point-in-time Training Set
 ↓
Logistic Regression
 ↓
MLflow
 ↓
Model Registry

M6 - Kafka/MSK
Terraform
   ↓
VPC
   ↓
MSK
   ↓
EC2 Kafka client
   ↓
Kafka topic
   ↓
Producer / Consumer

M7 - Real Time Architecture
IoT Core
   ↓
MSK
   ↓
Spark Structured Streaming
   ↓
Delta

M8 - Online ML
IoT event
   ↓
Kafka
   ↓
Streaming features
   ↓
Model
   ↓
Prediction
   ↓
Device control

M9 - Production ML Concepts ( Break/Test to learn)
Point-in-time correctness
Data leakage
Feature drift
Data drift
Concept drift
Model monitoring
Retraining
Model versioning
A/B or champion/challenger

M10 - Final
GitHub
   ↓
GitHub Actions
   ↓
Terraform CI/CD
   ↓
AWS OIDC
   ↓
Databricks deployment
