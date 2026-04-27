# GitHub Actions Workflow: Terraform Dataplex Tags CI/CD

This document provides a visual and text-based overview of the CI/CD pipeline defined in `.github/workflows/terraform_tagging_cicd.yml`. This workflow automates the "Human-in-the-Loop" process for deploying Data Catalog tags recommended by AI.

## Workflow Overview

The pipeline handles two main events related to the `terraform/` directory on the `main` branch:
1. **Pull Requests (Review Phase):** Automatically runs a `terraform plan` and attaches the output to the Pull Request. This allows Data Stewards to review the AI's tag recommendations safely before they are applied.
2. **Push/Merge (Deploy Phase):** Once the PR is approved and merged, the pipeline runs `terraform apply -auto-approve` to provision the approved tags in Google Cloud.

## Sequence and Architecture Diagram

The following Mermaid diagram illustrates the end-to-end flow from the AI generating tags to the GitHub Actions workflow deploying them to GCP.

```mermaid
sequenceDiagram
    participant AI as AI Script (Python)
    participant Dev as Developer / Git
    participant GH as GitHub Actions (CI/CD)
    participant TF as Terraform CLI
    participant GCP as Google Cloud (Dataplex)

    Note over AI,Dev: 1. Generate Recommendations
    AI->>Dev: Generates `ai_recommended_tags.tfvars`
    Dev->>Dev: Commits to new branch (`ai-tagging-recommendations`)
    Dev->>GH: Opens Pull Request to `main`
    
    Note over GH,TF: 2. Review Phase (PR Trigger)
    GH->>TF: terraform init & validate
    GH->>TF: terraform plan -var-file="ai_recommended_tags.tfvars"
    TF-->>GH: Plan Output
    GH->>Dev: Posts Plan as PR Comment
    
    Note over Dev,GH: 3. Human Approval
    Dev->>Dev: Reviews Tags in PR Comment
    Dev->>GH: Approves & Merges PR into `main`
    
    Note over GH,GCP: 4. Deploy Phase (Push Trigger)
    GH->>TF: terraform init
    GH->>TF: terraform apply -auto-approve -var-file="ai_recommended_tags.tfvars"
    TF->>GCP: Provisions Tags to Data Catalog/Dataplex
    GCP-->>TF: Success
    TF-->>GH: Deployment Complete
```

## Workflow Job Steps Breakdown

The workflow contains a single job named **`terraform`** which runs on `ubuntu-latest`. Below is a breakdown of the steps executed within the GitHub Action.

```mermaid
flowchart TD
    Start((Trigger)) --> CheckTrigger{Is PR or Push?}
    
    CheckTrigger -->|Both| Checkout[Checkout Repository]
    Checkout --> SetupTF[Setup Terraform v1.5.0]
    SetupTF --> TFFmt[Terraform Format Check]
    TFFmt --> TFInit[Terraform Init]
    TFInit --> TFVal[Terraform Validate]
    
    TFVal --> Branch{Event Type?}
    
    Branch -->|Pull Request| TFPlan[Terraform Plan]
    TFPlan --> PRComment[Update Pull Request with Plan Comment]
    PRComment --> EndPR((End PR Run))
    
    Branch -->|Push to main| TFApply[Terraform Apply]
    TFApply --> EndPush((End Deploy Run))

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef highlight fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    class TFPlan,PRComment,TFApply highlight;
```

### Step Descriptions

*   **Checkout Repository:** Pulls the source code into the GitHub Actions runner.
*   **Setup Terraform:** Installs the specific version of Terraform required (v1.5.0).
*   **Terraform Format / Init / Validate:** Standard Terraform lifecycle commands to ensure the code is formatted correctly, dependencies are downloaded, and syntax is valid.
*   **Terraform Plan (PR Only):** If the workflow was triggered by a Pull Request, it runs a plan. It specifically checks for the existence of `ai_recommended_tags.tfvars` to include the AI recommendations.
*   **Update Pull Request (PR Only):** Uses `github-script` to take the standard output of the `terraform plan` step and post it as a readable, formatted comment directly on the PR thread.
*   **Terraform Apply (Push Only):** If the workflow was triggered by a merge to the `main` branch, it runs `terraform apply -auto-approve`, committing the infrastructure changes (the new Dataplex tags) directly to Google Cloud.