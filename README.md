# Data Warehouse and Analytics Project

This project is a hands-on showcase of what I’ve built and learned in data engineering and analytics. I designed and implemented a modern data warehouse from scratch, using Redshift and Airflow to orchestrate everything—from raw data ingestion to business-ready analytics. Every step, from architecting the layers to writing ETL scripts and automating workflows, reflects my practical experience and growth in the field.

---

## 🏗️ Data Architecture

The data architecture for this project follows Medallion Architecture **Bronze**, **Silver**, and **Gold** layers:
![Data Architecture](docs/DWH_Architecture_RS.png)

1. **Bronze Layer**: Stores raw data as-is from the source systems. Data is ingested from CSV files into Redshift using S3 and COPY commands.
2. **Silver Layer**: This layer includes data cleansing, standardization, and normalization processes to prepare data for analysis.
3. **Gold Layer**: Houses business-ready data modeled into a star schema required for reporting and analytics.

---

## 🔗 Integration Model

This image illustrates how different source systems (ERP, CRM) are integrated into the warehouse:

![Integration Model](docs/DWH_Integration_Model.png)

---

## 🔄 Dataflow

The following diagram visualizes the flow of data from raw ingestion to analytics-ready tables:

![Dataflow](docs/DWH_Dataflow.png)

---

## 📊 Data Mart

This image represents the final business-facing data mart, designed for reporting and analytics:

![Data Mart](docs/DWH_Data_Mart_RS.png)

---

## 📖 Project Overview

Here’s what I actually did in this project:

1. **Data Architecture**: I designed a modern data warehouse using the Medallion Architecture—Bronze, Silver, and Gold layers.
2. **ETL Pipelines**: I built and automated ETL pipelines to extract, transform, and load data from source systems into Redshift.
3. **Data Modeling**: I developed fact and dimension tables, optimized for analytical queries, all using Redshift-compatible SQL.
4. **Analytics & Reporting**: I created business-ready views and queries for actionable insights, leveraging Redshift’s performance features.

🎯 This project has been a valuable learning experience where I developed hands-on skills in:

- Redshift SQL Development
- Data Architecture
- Data Engineering
- ETL Pipeline Development
- Data Modeling
- Data Analytics

---

## 🚀 Technical Requirements

## Prerequisites

- AWS account with Redshift Serverless enabled
- Astro CLI installed (for Airflow orchestration)
- Source data in CSV format (see `docs/` for data model diagrams)

## Steps to Run the Project

1. **Create Redshift Serverless Workgroup and Namespace**

   - Go to AWS Console > Redshift Serverless
   - Create a namespace and workgroup
   - Note the workgroup and namespace names
   - Pass these names in `dwh_airflow/include/config/dwh_config.ini`

2. **Start Astro (Airflow) Locally**

   - Open terminal in `redshift-DWH/dwh_airflow`
   - Run:
     ```
     astro dev start
     ```

3. **Configure AWS Credentials and Redshift Connection in Airflow UI**

   - Add your AWS credentials (for S3 and Redshift access)
   - Add Redshift connection:
     - **Host:** `mydb.abcdefgh1234.us-east-1.redshift-serverless.amazonaws.com`
     - **DB:** `dev` (default)
     - **Port:** `5439`
     - **Login:** Username you set
     - **Password:** Password you set (or auto-generated)
   - Set these in Airflow UI under "Connections"

4. **Run the DAG**

   - Trigger the DAG (`sql_dwh_dag`) from Airflow UI
   - The DAG will:
     - Start Redshift workspace
     - Run all ETL scripts in order (bronze → silver → gold)
     - Load and transform data in Redshift
     - Optionally delete workspace at end

5. **Connect with DBeaver or pgAdmin (Optional)**
   - In AWS Console, edit your Redshift workgroup configuration
   - Turn on "Public Access"
   - In Security Group, add your IP to inbound rules
   - Use the same host, port, db, username, and password to connect

## 📂 Repository Structure

```
Redshift_DWH/
├── .gitignore
├── docs
│   ├── DWH _Integration_Model.png
│   ├── DWH_Architecture_RS.png
│   ├── DWH_Dataflow.png
│   └── DWH_Data_Mart_RS.png
├── dwh_airflow
│   ├── .dockerignore
│   ├── .env
│   ├── airflow_settings.yaml
│   ├── docker-compose.override.yml
│   ├── Dockerfile
│   ├── packages.txt
│   ├── requirements.txt
│   ├── dags
│   │   ├── .airflowignore
│   │   └── sql-dwh-dag.py
│   └── include
│       ├── config
│       │   └── dwh_config.ini
│       └── scripts
│           ├── init_schema.sql
│           ├── bronze
│           │   ├── ddl_bronze.sql
│           │   └── sp_load_bronze.sql
│           ├── gold
│           │   ├── data_catalog.md
│           │   └── ddl_gold.sql
│           ├── silver
│           │   ├── ddl_silver.sql
│           │   └── sp_load_silver.sql
│           └── test
│               ├── data_validation_silver.sql
│               ├── quality_check_bronze.sql
│               └── quality_check_gold.sql
│
│
└── README.md


```

---

## ☕ Stay Connected

Let's stay in touch! Feel free to connect with me on the following platforms:
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/braneshp24)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=google-chrome&logoColor=white)](https://braneshp24.netlify.app/)
