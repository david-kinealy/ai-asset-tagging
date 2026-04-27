# POC Runbook: Automated Asset Tagging with Gemini and Terraform

This document provides a step-by-step guide to executing the Proof of Concept. It demonstrates the "Human-in-the-Loop" workflow where AI recommends Data Catalog tags, and Terraform deploys them after human approval via a GitHub CI/CD pipeline.

## Prerequisites
*   A Google Cloud Project with billing enabled.
*   Google Cloud SDK (`gcloud`) installed and configured.
*   Terraform installed (`>= 1.5.0`).
*   Python 3.9+ installed.
*   A GitHub Repository to host this code and run GitHub Actions. **Note: You can create a brand new, empty public or private GitHub repository specifically for this POC. Any repo will work as long as GitHub Actions is enabled and you have push access.**

## Step 1: Initial Setup and Authentication
1.  Open your terminal.
2.  Authenticate with Google Cloud Application Default Credentials (ADC):
    ```bash
    gcloud auth application-default login
    ```
3.  Authenticate your `gcloud` CLI tool:
    ```bash
    gcloud auth login
    ```
4.  Set your GCP Project ID environment variable (used by Terraform):
    ```bash
    export TF_VAR_project_id="YOUR_GCP_PROJECT_ID"
    ```

## Step 2: Initialize Git Repository
To use the CI/CD workflow, you must initialize a local Git repository and push it to GitHub.

1.  Navigate to your workspace root directory.
2.  Initialize the repository and add the files (including the `.github/workflows/terraform_tagging_cicd.yml` file which contains the CI/CD pipeline logic):
    ```bash
    git init
    git add .
    git commit -m "Initial commit of POC files and GitHub Actions"
    ```
3.  Create an empty repository on GitHub and link it:
    ```bash
    git branch -M main
    git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
    git push -u origin main
    ```

## Step 3: Provision Foundational Infrastructure (Terraform)
First, we deploy the dummy BigQuery dataset, table, and the Dataplex Tag Template locally to establish the baseline.

1.  Navigate to the Terraform directory:
    ```bash
    cd phase-two/implementations/terraform-poc-gemini-tagging
    ```
2.  Initialize and Apply:
    ```bash
    terraform init
    terraform apply -auto-approve
    ```
    *Wait for this to complete. It will create the `poc_governance_dataset` and the `customer_data` table.*

## Step 4: Run the AI Discovery Script (Python)
Next, we run the Python script to analyze the schema using Gemini and generate the recommended tags.

1.  Navigate to the implementations directory:
    ```bash
    cd phase-two/implementations
    ```
2.  (Optional) Set up a virtual environment and install dependencies:
    ```bash
    pip install google-cloud-bigquery google-cloud-aiplatform
    ```
3.  Execute the orchestrator script:
    ```bash
    python 02_poc_gemini_asset_tagging.py --table "kinealyd-rnd.asset_tagging_demo.customer_data"
    ```
    *The script will output `ai_recommended_tags.tfvars` inside the terraform directory.*

## Step 5: Human-in-the-Loop Review (GitHub PR)
Now, we push the generated recommendations to GitHub to trigger the CI/CD pipeline for human review.

1.  Create a new branch for the AI recommendations:
    ```bash
    git checkout -b ai-tagging-recommendations
    ```
2.  Commit the newly generated Terraform variables file:
    ```bash
    git add terraform-poc-gemini-tagging/ai_recommended_tags.tfvars
    git commit -m "feat: AI recommended PII tags for customer_data"
    git push origin ai-tagging-recommendations
    ```
3.  **Open a Pull Request** in GitHub from `ai-tagging-recommendations` to `main`.
4.  **Review the PR**: 
    *   The GitHub Actions workflow `.github/workflows/terraform_tagging_cicd.yml` will automatically run.
    *   It executes `terraform plan` and posts the output as a comment on the PR.
    *   As the Data Steward, review the plan to ensure the tags (e.g., `Phone` for `contact_primary`, `Email` for `email_address`) are mapped correctly.

## Step 6: Deploy the Approved Tags (CI/CD)
1.  Once satisfied with the PR, click **Merge pull request**.
2.  The merge event triggers the `push` job in the GitHub Actions workflow.
3.  The pipeline will now run `terraform apply -auto-approve`, executing the deployment of the tags to the GCP Data Catalog.

## Step 7: Verification and Cleanup
1.  Open the Google Cloud Console.
2.  Navigate to **Dataplex** -> **Search**.
3.  Search for the `customer_data` table. You should now see the `PII Governance Template` tags attached to the specific columns with the correct risk levels!
4.  To clean up the POC resources (run locally):
    ```bash
    cd phase-two/implementations/terraform-poc-gemini-tagging
    terraform destroy -auto-approve