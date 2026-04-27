# AI Asset Tagging POC

## Overview
This repository contains a Proof of Concept (POC) demonstrating the use of GCP's Gemini (Agentic AI) to automatically generate descriptive business and technical tags for BigQuery assets. These generated tags are then applied to the infrastructure via Terraform and an automated GitHub Actions CI/CD pipeline.

## Repository Structure

*   **`src/`**: Contains the core Python script (`02_poc_gemini_asset_tagging.py`) that interacts with the BigQuery Data Catalog and Gemini Pro to analyze table schemas and data, generating recommended tags.
*   **`terraform/`**: Contains the Terraform configuration files used to provision the BigQuery tables and apply the generated tags using the `google_tags_tag_value` and `google_tags_tag_binding` resources.
*   **`docs/`**: Includes the detailed project plan (`02_poc_gemini_asset_tagging_plan.md`) and the step-by-step runbook (`02_poc_gemini_asset_tagging_runbook.md`) explaining how to execute the POC from end to end.
*   **`.github/workflows/`**: Holds the GitHub Actions CI/CD pipeline (`terraform_tagging_cicd.yml`) that automates the Terraform deployment and tag application upon pull requests or pushes to the `main` branch.

## How it Works

1.  **Tag Generation**: The Python script analyzes the metadata and sample data of a target BigQuery dataset/table. It constructs a prompt and calls the Gemini Pro API to generate a JSON list of recommended tags.
2.  **Terraform Integration**: The script outputs the generated tags into a `.tfvars` file (`ai_recommended_tags.tfvars`), which is then picked up by Terraform.
3.  **Deployment**: The Terraform configuration reads the `ai_recommended_tags.tfvars` file and dynamically creates the corresponding tag keys and values in GCP, binding them to the targeted BigQuery assets.

## Getting Started

Please refer to the `docs/02_poc_gemini_asset_tagging_runbook.md` for detailed instructions on setting up the environment, authenticating with GCP, running the Python script, and executing the Terraform deployment.
