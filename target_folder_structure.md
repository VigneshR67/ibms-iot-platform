ibms-iot-platform/
│
├── README.md
├── .gitignore
├── .env.example
│
├── docs/
│   ├── architecture.md
│   └── aws-setup.md
│
├── infrastructure/
│   └── terraform/
│       ├── providers.tf
│       ├── variables.tf
│       ├── locals.tf
│       ├── outputs.tf
│       ├── vpc.tf
│       ├── subnets.tf
│       ├── security_groups.tf
│       ├── s3.tf
│       ├── iam.tf
│       ├── iot.tf
│       ├── iot_rules.tf
│       ├── msk.tf
│       └── ec2.tf
│
├── device/
│   └── simulator/
│       ├── simulator.py
│       ├── requirements.txt
│       └── README.md
│
├── kafka/
│   ├── producer/
│   ├── consumer/
│   └── README.md
│
├── streaming/
│   └── spark/
│       ├── bronze/
│       ├── silver/
│       └── gold/
│
├── databricks/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   ├── features/
│   ├── ml/
│   └── serving/
│
├── tests/
│   ├── infrastructure/
│   ├── simulator/
│   └── streaming/
│
└── scripts/
    ├── setup.sh
    ├── deploy.sh
    └── destroy.sh