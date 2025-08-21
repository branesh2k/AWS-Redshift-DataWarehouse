/*
------------------------------------------------------------------------
CREATE SCHEMAS FOR MEDALLION ARCHITECTURE
------------------------------------------------------------------------
SCRIPT PURPOSE:
 * This script creates three schemas (bronze, silver, gold) for the Medallion Architecture in your specified database Redshift cluster.
 * Run this script in your target database to initialize the schema structure.
*/


--create schemas
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;