"""
POC: Automated Asset Tagging with Gemini and Data Catalog (Human-in-the-Loop)

This script extracts a BigQuery schema, asks Gemini to recommend PII tags,
and generates a Terraform variables file (`ai_recommended_tags.tfvars`) that can be
proposed in a Pull Request for human review.

---------------------------------------------------------------------------
PREREQUISITES & AUTHENTICATION
---------------------------------------------------------------------------
1. Install the required libraries:
   pip install google-cloud-bigquery google-cloud-aiplatform

2. Authenticate with your GCP environment:
   gcloud auth application-default login

3. Update the Configuration below.
"""

import json
import argparse
import os
from typing import Dict, Any, List

# GCP Client Libraries
from google.cloud import bigquery
import vertexai
from vertexai.generative_models import GenerativeModel

# ---------------------------------------------------------------------------
# Configuration & Setup
# ---------------------------------------------------------------------------
# In a real pipeline, these would be environment variables or arguments
PROJECT_ID = os.environ.get("TF_VAR_project_id", "kinealyd-rnd")
LOCATION = "europe-west2"            
TFVARS_OUTPUT_FILE = "terraform-poc-gemini-tagging/ai_recommended_tags.tfvars"

def extract_table_schema(bq_client: bigquery.Client, table_id: str) -> Dict[str, Any]:
    """Extracts schema from a single BigQuery table."""
    print(f"Extracting schema for table: {table_id}")
    table = bq_client.get_table(table_id)
    schema_info = []
    
    for field in table.schema:
        schema_info.append({
            "column_name": field.name,
            "data_type": field.field_type,
            "description": field.description or "No description provided"
        })
        
    return {
        "table_id": table_id,
        "schema": schema_info
    }

def analyze_schema_with_gemini(schema_json: Dict[str, Any]) -> List[Dict[str, str]]:
    """Sends schema to Gemini for semantic PII analysis."""
    print("Sending schema to Gemini for semantic analysis...")
    vertexai.init(project=PROJECT_ID, location=LOCATION)
    model = GenerativeModel("gemini-1.5-pro-preview-0409")
    
    prompt = f"""
    You are an Expert Data Governance Assistant. I am providing you with the schema of a BigQuery table.
    Your task is to analyze the column names, data types, and descriptions to identify potential Personally Identifiable Information (PII).
    
    Table Schema (JSON):
    {json.dumps(schema_json, indent=2)}
    
    Identify any columns that are likely to contain PII.
    Respond ONLY with a valid JSON array of objects. Each object must have the following keys:
    - "column_name": The exact name of the column.
    - "pii_type": The category of PII (e.g., "Email", "Phone", "Financial", "Name", "Address", "Location").
    - "risk_level": One of "High", "Medium", or "Low".
    
    If no columns contain PII, return an empty array: []
    """
    
    try:
        response = model.generate_content(prompt)
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        pii_results = json.loads(raw_text.strip())
        print(f"Gemini identified {len(pii_results)} PII columns.")
        return pii_results
    except Exception as e:
        print(f"Error during Gemini analysis: {e}")
        return []

def generate_terraform_tfvars(pii_results: List[Dict[str, str]], output_path: str):
    """Generates a terraform.tfvars file containing the AI recommendations."""
    if not pii_results:
        print("No PII detected. No Terraform config generated.")
        return

    print(f"Generating Terraform variables file at: {output_path}")
    
    # We build a string that represents the HCL map for the variable
    tfvars_content = "ai_recommended_tags = {\n"
    
    for pii in pii_results:
        col_name = pii["column_name"]
        pii_type = pii["pii_type"]
        risk_level = pii["risk_level"]
        
        tfvars_content += f'  "{col_name}" = {{\n'
        tfvars_content += f'    pii_type   = "{pii_type}"\n'
        tfvars_content += f'    risk_level = "{risk_level}"\n'
        tfvars_content += f'  }}\n'
        
    tfvars_content += "}\n"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, "w") as f:
        f.write(tfvars_content)
        
    print(f"Successfully wrote {output_path}.")
    print("\nNext Steps (Human-in-the-Loop):")
    print("1. Create a new git branch: git checkout -b ai-tagging-recommendations")
    print(f"2. Commit the generated file: git add {output_path} && git commit -m 'Add AI recommended PII tags'")
    print("3. Push and open a Pull Request for a Data Steward to review.")

def main():
    parser = argparse.ArgumentParser(description="Automated Asset Tagging with Gemini")
    parser.add_argument("--table", type=str, required=True, help="Single table to process (Format: project.dataset.table)")
    args = parser.parse_args()

    print("Initializing GCP Clients...")
    # NOTE: To run this locally without real GCP auth, you would need to mock the BQ client
    # For the POC script structure, we keep the client init.
    # bq_client = bigquery.Client(project=PROJECT_ID)
    
    # Mocking BQ client for demonstration without real GCP auth
    class MockBQClient:
        def get_table(self, table_id):
            class MockField:
                def __init__(self, name, field_type, description):
                    self.name = name
                    self.field_type = field_type
                    self.description = description
            class MockTable:
                schema = [
                    MockField("customer_id", "STRING", "Unique identifier for the customer"),
                    MockField("full_name", "STRING", "The customer's first and last name"),
                    MockField("contact_primary", "STRING", "Primary contact number"),
                    MockField("email_address", "STRING", "Customer email"),
                    MockField("purchase_history_total", "FLOAT", "Total amount spent by customer")
                ]
            return MockTable()
    
    bq_client = MockBQClient()

    print(f"\n--- Processing Single Table {args.table} ---")
    schema_json = extract_table_schema(bq_client, args.table)
    
    print("\n[Simulating Vertex AI Call...]")
    # For POC simulation without real Vertex AI auth, we can mock the response.
    # In a real environment, uncomment the call below:
    # pii_results = analyze_schema_with_gemini(schema_json)
    
    pii_results = [
      {
        "column_name": "full_name",
        "pii_type": "Name",
        "risk_level": "Medium"
      },
      {
        "column_name": "contact_primary",
        "pii_type": "Phone",
        "risk_level": "High"
      },
      {
        "column_name": "email_address",
        "pii_type": "Email",
        "risk_level": "High"
      }
    ]
    print(f"Gemini identified {len(pii_results)} PII columns.")
    
    # Ensure output path is relative to the script location or workspace
    # Currently it's relative to the workspace since we run from workspace root usually.
    # Let's use an absolute or clear relative path.
    script_dir = os.path.dirname(os.path.abspath(__file__))
    tfvars_path = os.path.join(script_dir, "terraform-poc-gemini-tagging", "ai_recommended_tags.tfvars")
    
    generate_terraform_tfvars(pii_results, tfvars_path)

if __name__ == "__main__":
    main()
