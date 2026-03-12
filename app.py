import boto3
import pandas as pd
from sqlalchemy import create_engine

# S3 Configuration
S3_BUCKET = "student-data-bucket-p3"
FILE_KEY = "students.csv"

# RDS Configuration
RDS_ENDPOINT = "studentdb-p3.cxuiiukgok9e.ap-south-1.rds.amazonaws.com"
USER = "admin"
PASSWORD = "Pass1234"
DB = "studentdb"

try:
    print("Connecting to S3...")

    s3 = boto3.client('s3')
    obj = s3.get_object(Bucket=S3_BUCKET, Key=FILE_KEY)

    print("Reading CSV file...")

    df = pd.read_csv(obj['Body'])

    print("Connecting to RDS...")

    engine = create_engine(
        f"mysql+pymysql://{USER}:{PASSWORD}@{RDS_ENDPOINT}/{DB}"
    )

    print("Inserting data into RDS...")

    df.to_sql(
        "students",
        engine,
        if_exists="append",
        index=False
    )

    print("✅ Data inserted into RDS successfully!")

except Exception as e:

    print("❌ RDS Failed. Switching to AWS Glue")
    print("Error:", e)

    glue = boto3.client("glue")

    try:

        glue.create_table(
            DatabaseName="student-glue-db",
            TableInput={
                "Name": "students",
                "StorageDescriptor": {
                    "Columns": [
                        {"Name": "id", "Type": "int"},
                        {"Name": "name", "Type": "string"},
                        {"Name": "email", "Type": "string"},
                        {"Name": "age", "Type": "int"},
                        {"Name": "course", "Type": "string"}
                    ],
                    "Location": "s3://student-data-bucket/",
                    "InputFormat": "org.apache.hadoop.mapred.TextInputFormat",
                    "OutputFormat": "org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat",
                    "SerdeInfo": {
                        "SerializationLibrary": "org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe"
                    }
                },
                "TableType": "EXTERNAL_TABLE"
            }
        )

        print("✅ Table created in AWS Glue Catalog")

    except Exception as glue_error:

        print("❌ Glue Table creation failed")
        print(glue_error)
