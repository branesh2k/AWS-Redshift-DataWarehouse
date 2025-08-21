import os
import time
import configparser
from loguru import logger
from datetime import datetime

from airflow.decorators import dag, task
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.providers.amazon.aws.sensors.s3 import S3KeysUnchangedSensor
from airflow.hooks.base import BaseHook

import boto3


config_path = os.path.join(os.path.dirname(
    __file__), "../include/config/dwh_config.ini")

config = configparser.ConfigParser()
config.read(config_path)

WORKGROUP_NAME = config["redshift"]["workgroup_name"]
NAMESPACE_NAME = config["redshift"]["namespace_name"]

conn = BaseHook.get_connection("aws_default")


@dag(
    dag_id='sql_dwh_dag',
    schedule=None,
    start_date=datetime(2025, 8, 16),
    catchup=False,
    default_args={
        'owner': 'airflow',
        'start_date': datetime(2023, 1, 1),
    }
)
def sql_dwh_dag():

    wait_for_source_crm = S3KeysUnchangedSensor(
        task_id="wait_for_source_crm",
        bucket_name="dwh-project-s3-redshift",
        prefix="datasets/source_crm/",
        inactivity_period=2,
        poke_interval=10,
        min_objects=3,
        aws_conn_id="aws_default"
    )

    wait_for_source_erp = S3KeysUnchangedSensor(
        task_id="wait_for_source_erp",
        bucket_name="dwh-project-s3-redshift",
        prefix="datasets/source_erp/",
        inactivity_period=2,
        poke_interval=10,
        min_objects=3,
        aws_conn_id="aws_default"
    )

    @task
    def start_redshift_workspace():
        client = boto3.client("redshift-serverless", aws_access_key_id=conn.login,
                              aws_secret_access_key=conn.password, region_name='us-east-1')

        namespaces = client.list_namespaces()["namespaces"]
        if not any(ns["namespaceName"] == NAMESPACE_NAME for ns in namespaces):
            client.create_namespace(namespaceName=NAMESPACE_NAME)
            logger.info(f"Namespace '{NAMESPACE_NAME}' created.")
        else:
            logger.info(f"Namespace '{NAMESPACE_NAME}' already exists.")

        workgroups = client.list_workgroups()["workgroups"]
        if not any(wg["workgroupName"] == WORKGROUP_NAME for wg in workgroups):
            client.create_workgroup(
                workgroupName=WORKGROUP_NAME,
                namespaceName=NAMESPACE_NAME,
                baseCapacity=8,
                publiclyAccessible=True
            )
            logger.info(f"Workgroup '{WORKGROUP_NAME}' created.")
        else:
            logger.info(f"Workgroup '{WORKGROUP_NAME}' already exists.")

        max_wait = 600
        elapsed = 0
        while True:
            wg = client.get_workgroup(workgroupName=WORKGROUP_NAME)[
                "workgroup"]
            status = wg["status"]
            logger.info(f"Workgroup '{WORKGROUP_NAME}' status: {status}")
            if status == "AVAILABLE":
                break
            time.sleep(20)
            elapsed += 20
            if elapsed >= max_wait:
                raise TimeoutError(
                    f"Workgroup '{WORKGROUP_NAME}' not ready after {max_wait}s")

        logger.info(
            f"Redshift workgroup '{WORKGROUP_NAME}' is AVAILABLE and ready fr work")

    init_schema = SQLExecuteQueryOperator(
        task_id='init_schema',
        conn_id='redshift_default',
        sql='include/scripts/init_schema.sql',
        split_statements=True
    )

    bronze_ddl = SQLExecuteQueryOperator(
        task_id='bronze_ddl',
        conn_id='redshift_default',
        sql='include/scripts/bronze/ddl_bronze.sql',
        split_statements=True
    )

    bronze_load_proc = SQLExecuteQueryOperator(
        task_id='bronze_load',
        conn_id='redshift_default',
        sql="include/scripts/bronze/sp_load_bronze.sql",
        split_statements=True,
    )

    bronze_exec_proc = SQLExecuteQueryOperator(
        task_id='bronze_exec_proc',
        conn_id='redshift_default',
        sql="CALL bronze.load_bronze();",
        autocommit=True
    )

    silver_ddl = SQLExecuteQueryOperator(
        task_id='silver_ddl',
        conn_id='redshift_default',
        sql='include/scripts/silver/ddl_silver.sql',
        split_statements=True
    )

    silver_load_proc = SQLExecuteQueryOperator(
        task_id='silver_load_proc',
        conn_id='redshift_default',
        sql="include/scripts/silver/sp_load_silver.sql",
        split_statements=True,
    )

    silver_exec_proc = SQLExecuteQueryOperator(
        task_id='silver_exec_proc',
        conn_id='redshift_default',
        sql="CALL silver.load_silver();",
        autocommit=True
    )

    gold_ddl = SQLExecuteQueryOperator(
        task_id='gold_ddl',
        conn_id='redshift_default',
        sql='include/scripts/gold/ddl_gold.sql',
        split_statements=True
    )

    # @task
    # def delete_redshift_workspace():
    #     client = boto3.client("redshift-serverless", aws_access_key_id=conn.login,
    #                           aws_secret_access_key=conn.password, region_name='us-east-1')
    #     client.delete_workgroup(workgroupName=WORKGROUP_NAME)
    #     logger.info(f"Deleted workgroup '{WORKGROUP_NAME}'")

    # delete_redshift_workspace = delete_redshift_workspace.override(
    #     trigger_rule="all_done"
    # )()

    wait_for_source_crm >> wait_for_source_erp >> start_redshift_workspace(
        # >> delete_redshift_workspace
    ) >> init_schema >> bronze_ddl >> bronze_load_proc >> bronze_exec_proc >> silver_ddl >> silver_load_proc >> silver_exec_proc >> gold_ddl


sql_dwh_dag = sql_dwh_dag()
