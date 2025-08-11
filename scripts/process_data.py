# scripts/process_data.py
import sys
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql.functions import window, avg, col

args = getResolvedOptions(sys.argv, ["JOB_NAME", "S3_INPUT_PATH", "S3_OUTPUT_PATH"])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args["JOB_NAME"], args)

# Read cleaned data and convert to DataFrame
df = glueContext.create_dynamic_frame.from_options(
    connection_type="s3", format="parquet", connection_options={"paths": [args["S3_INPUT_PATH"]]}
).toDF()

# Perform aggregation
processed_df = df.withColumn("timestamp", col("timestamp").cast("timestamp")) \
    .groupBy(window(col("timestamp"), "5 minutes")) \
    .agg(
        avg("temperature").alias("avg_temperature"),
        avg("humidity").alias("avg_humidity")
    ) \
    .select(
        "avg_temperature",  # Target variable (label)
        col("window.start").cast("long").alias("start_timestamp"), # Feature 1
        "avg_humidity" # Feature 2
    )

# Write to a single CSV file with no header
processed_df.coalesce(1).write.mode("overwrite").csv(args["S3_OUTPUT_PATH"])

job.commit()