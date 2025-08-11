
# scripts/clean_data.py
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.dynamicframe import DynamicFrame

args = getResolvedOptions(sys.argv, ["JOB_NAME", "S3_INPUT_PATH", "S3_OUTPUT_PATH"])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args["JOB_NAME"], args)

# Read raw data from S3
raw_data = glueContext.create_dynamic_frame.from_options(
    connection_type="s3",
    format="csv",
    connection_options={"paths": [args["S3_INPUT_PATH"]], "recurse": True},
    format_options={"withHeader": True, "separator": ","},
    transformation_ctx="raw_data",
)

# Fill missing values: temperature with the mean, humidity with 0
cleaned_data = raw_data.toDF()
mean_temp = cleaned_data.select("temperature").agg({"temperature": "mean"}).collect()[0][0]
cleaned_data = cleaned_data.fillna({"temperature": mean_temp, "humidity": 0})

# Convert back to DynamicFrame
cleaned_dynamic_frame = DynamicFrame.fromDF(cleaned_data, glueContext, "cleaned_dynamic_frame")

# Write the cleaned data to S3 in Parquet format
glueContext.write_dynamic_frame.from_options(
    frame=cleaned_dynamic_frame,
    connection_type="s3",
    format="parquet",
    connection_options={"path": args["S3_OUTPUT_PATH"], "partitionKeys": []},
    transformation_ctx="cleaned_data",
)
job.commit()