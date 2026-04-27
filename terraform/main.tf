# Create BigQuery Dataset
resource "google_bigquery_dataset" "poc_dataset" {
  dataset_id  = var.dataset_id
  description = "Dataset for Data Governance POC"
  location    = var.region
}

# Create a sample BigQuery table with mock columns (some PII, some not)
resource "google_bigquery_table" "sample_customer_data" {
  dataset_id = google_bigquery_dataset.poc_dataset.dataset_id
  table_id   = var.google_bigquery_table

  schema = <<EOF
[
  {
    "name": "customer_id",
    "type": "STRING",
    "mode": "REQUIRED",
    "description": "Unique identifier for the customer"
  },
  {
    "name": "full_name",
    "type": "STRING",
    "mode": "NULLABLE",
    "description": "The customer's first and last name"
  },
  {
    "name": "contact_primary",
    "type": "STRING",
    "mode": "NULLABLE",
    "description": "Primary contact number"
  },
  {
    "name": "email_address",
    "type": "STRING",
    "mode": "NULLABLE",
    "description": "Customer email"
  },
  {
    "name": "purchase_history_total",
    "type": "FLOAT",
    "mode": "NULLABLE",
    "description": "Total amount spent by customer"
  }
]
EOF
}

# Create the Data Catalog Tag Template
resource "google_data_catalog_tag_template" "pii_governance_template" {
  tag_template_id = "pii_governance_template"
  region          = var.region
  display_name    = "PII Governance Template"
  force_delete    = true

  fields {
    field_id     = "pii_type"
    display_name = "PII Type"
    type {
      primitive_type = "STRING"
    }
  }

  fields {
    field_id     = "risk_level"
    display_name = "Risk Level"
    type {
      enum_type {
        allowed_values {
          display_name = "High"
        }
        allowed_values {
          display_name = "Medium"
        }
        allowed_values {
          display_name = "Low"
        }
      }
    }
  }

  fields {
    field_id     = "ai_recommended"
    display_name = "AI Recommended"
    type {
      primitive_type = "BOOL"
    }
  }
}

# The AI script will generate a terraform.tfvars file or another .tf file 
# that populates `var.ai_recommended_tags`.
# We iterate over that map to create the actual tags.
resource "google_data_catalog_tag" "ai_generated_tags" {
  for_each = var.ai_recommended_tags

  # Parent is the Data Catalog entry for the BigQuery table column
  # We construct the linked resource string
  parent   = "projects/${var.project_id}/locations/${var.region}/entryGroups/@bigquery/entries/quickstart_source_entry_id_.../columns/${each.key}" # Note: Constructing exact parent path for columns requires knowing the Entry ID. In a real scenario, we might use a data source to lookup the entry.
  template = google_data_catalog_tag_template.pii_governance_template.id

  fields {
    field_name   = "pii_type"
    string_value = each.value.pii_type
  }

  fields {
    field_name = "risk_level"
    enum_value = each.value.risk_level
  }

  fields {
    field_name = "ai_recommended"
    bool_value = true
  }
}
