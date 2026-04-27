variable "project_id" {
  type        = string
  description = "The GCP project ID"
  default     = "kinealyd-rnd" # Replace with your project ID
}

variable "region" {
  type        = string
  description = "The GCP region"
  default     = "europe-west2"
}

variable "google_bigquery_table" {
  type = string
  description = "inital biquery table"
  default = "customer_data"
  
}

variable "dataset_id" {
  type        = string
  description = "The BigQuery dataset ID for the POC"
  default     = "asset_tagging_demo"
}

# The following variable will be populated by the AI script
variable "ai_recommended_tags" {
  description = "A map of column names to their AI recommended tags"
  type = map(object({
    pii_type   = string
    risk_level = string
  }))
  default = {}
}
