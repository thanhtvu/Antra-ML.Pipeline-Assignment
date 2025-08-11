# scripts/sagemaker_pipeline.py
import boto3
import sagemaker
from sagemaker.image_uris import retrieve

# --- ⚠️ UPDATE THESE VALUES ---
# You can get these from the `terraform output` command or AWS console
PROJECT_NAME = "ml-pipeline" # Should match your terraform variable
DATA_BUCKET_NAME = "ml-pipeline-data-6wjy0cch" # e.g., ml-pipeline-demo-data-a1b2c3d4
ARTIFACTS_BUCKET_NAME = "ml-pipeline-artifacts-6wjy0cch" # e.g., ml-pipeline-demo-artifacts-a1b2c3d4
SAGEMAKER_ROLE_ARN = "arn:aws:iam::897782980781:role/ml-pipeline-sagemaker-role" # Find this in the IAM console
# -----------------------------

# Initialize Boto3 and SageMaker sessions
region = boto3.Session().region_name
sagemaker_session = sagemaker.Session()

# Define S3 paths
processed_data_s3_path = f"s3://{DATA_BUCKET_NAME}/processed/"
sagemaker_output_path = f"s3://{ARTIFACTS_BUCKET_NAME}/training-output/"

# Get the Linear Learner algorithm container image URI
container = retrieve("linear-learner", region)

print("Starting SageMaker Training Job...")

# Configure the estimator
linear = sagemaker.estimator.Estimator(
    container,
    SAGEMAKER_ROLE_ARN,
    instance_count=1,
    instance_type="ml.m5.large", # A small, common training instance
    output_path=sagemaker_output_path,
    sagemaker_session=sagemaker_session,
)

# Set hyperparameters for regression
linear.set_hyperparameters(
    predictor_type="regressor",
    feature_dim=2, # We have 2 features: avg_humidity and a timestamp component
    mini_batch_size=100
)

# Define the input data channels
s3_input_train = sagemaker.inputs.TrainingInput(
    processed_data_s3_path, 
    content_type="text/csv",
    distribution='ShardedByS3Key'
)

# Start the training job
# The 'target' label is assumed to be the first column in the CSV (avg_temperature)
linear.fit({"train": s3_input_train})

print("Training Job Completed. Deploying model...")

# Deploy the model to an endpoint
# Use the smallest recommended instance for hosting: ml.t2.medium
linear_predictor = linear.deploy(
    initial_instance_count=1,
    instance_type="ml.t2.medium",
    endpoint_name=f"{PROJECT_NAME}-endpoint"
)

print(f"✅ Model deployed successfully to endpoint: {linear_predictor.endpoint_name}")
print("You can now invoke the endpoint to get predictions.")