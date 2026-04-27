# Example End-to-End Walkthrough: Automated Asset Tagging

This document provides a concrete example of what you will see at each step when running through the POC Runbook (`docs/02_poc_gemini_asset_tagging_runbook.md`). 

---

## 1. Foundation Deployment (Terraform)
*Runbook Step 3*

You run `terraform apply -auto-approve` in the `terraform` directory.
**Expected Outcome:**
Terraform connects to GCP and provisions:
- A Dataplex Tag Template called `PII Governance Template`.
- A BigQuery Dataset.
- A BigQuery Table `customer_data` with columns like `name`, `email_address`, `contact_primary`, etc., but **no tags are applied yet.**

---

## 2. AI Discovery & Recommendation (Python)
*Runbook Step 4*

You run the Python script to analyze the `customer_data` table.
```bash
python 02_poc_gemini_asset_tagging.py --table "kinealyd-rnd.asset_tagging_demo.customer_data"
```

**Expected Outcome:**
The script fetches the schema from BigQuery, sends it to the Gemini API, and asks for PII classifications. 
The script then outputs a new file `terraform/ai_recommended_tags.tfvars` containing Terraform variable definitions.

**Example `ai_recommended_tags.tfvars` Output:**
```hcl
ai_column_tags = {
  "name" = {
    pii_type   = "Name"
    risk_level = "High"
  }
  "email_address" = {
    pii_type   = "Email"
    risk_level = "High"
  }
  "contact_primary" = {
    pii_type   = "Phone"
    risk_level = "High"
  }
}
```
*Note: The AI identified that `contact_primary` contains phone numbers based on context, even though the column name doesn't explicitly say "phone".*

---

## 3. Human-in-the-Loop Review (GitHub PR)
*Runbook Step 5*

You commit `ai_recommended_tags.tfvars` to a new branch and open a Pull Request in GitHub.

**Expected Outcome:**
The GitHub Actions workflow triggers. It runs `terraform plan` using the new variable file and automatically posts a comment on your Pull Request.

**Example PR Comment from GitHub Actions Bot:**
> #### Terraform Format and Style 🖌`success`
> #### Terraform Initialization ⚙️`success`
> #### Terraform Validation 🤖`success`
> #### Terraform Plan 📖`success`
> 
> <details><summary>Show Plan</summary>
> 
> ```hcl
> terraform
> Terraform used the selected providers to generate the following execution plan.
> 
>   # google_data_catalog_tag.pii_tags["email_address"] will be created
>   + resource "google_data_catalog_tag" "pii_tags" {
>       + column   = "email_address"
>       + template = "projects/kinealyd-rnd/locations/us-central1/tagTemplates/pii_governance_template"
>       + fields {
>           + field_name   = "pii_type"
>           + string_value = "Email"
>         }
>       + fields {
>           + field_name   = "risk_level"
>           + string_value = "High"
>         }
>     }
> 
> Plan: 3 to add, 0 to change, 0 to destroy.
> ```
> </details>
> 
> *Pusher: @kinealyd, Action: `pull_request`*

As the Data Steward, you review this comment. You see the AI correctly mapped `email_address` to `Email` and `High` risk. You approve the tags.

---

## 4. Deployment (GitHub Actions)
*Runbook Step 6*

You click **"Merge pull request"** on GitHub.

**Expected Outcome:**
The PR is merged into `main`. The GitHub Actions workflow triggers again, this time running `terraform apply -auto-approve`. 

In the GitHub Actions logs, you will see Terraform successfully applying the tags to Google Cloud.

---

## 5. Verification
*Runbook Step 7*

You open the Google Cloud Console and search for your `customer_data` table in Dataplex.

**Expected Outcome:**
When viewing the table schema in Dataplex, you will see the `PII Governance Template` attached directly to the `name`, `email_address`, and `contact_primary` columns, displaying the `High` risk levels exactly as the AI recommended and you approved.