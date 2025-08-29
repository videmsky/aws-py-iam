# AWS IAM OIDC Role for Pulumi ESC

This Pulumi project creates an AWS IAM role with OIDC trust policy and RDS permissions, along with a Pulumi ESC environment for secure credential management.

## Overview

This project provisions:
- IAM role with Web Identity trust policy for Pulumi ESC OIDC authentication
- IAM policy granting full RDS access
- Pulumi ESC environment configured with AWS credential provider

## Prerequisites

- AWS account with IAM permissions
- AWS credentials configured (AWS CLI or environment variables)
- Python 3.13+ installed
- Pulumi CLI installed and logged in
- UV package manager installed

## Getting Started

1. Install dependencies:
   ```bash
   uv sync
   ```

2. Set required configuration:
   ```bash
   pulumi config set --secret account_id YOUR_AWS_ACCOUNT_ID
   ```

3. Preview the deployment:
   ```bash
   pulumi preview
   ```

4. Deploy the infrastructure:
   ```bash
   pulumi up
   ```

5. Use the ESC environment:
   ```bash
   pulumi env open lotctl/aws-oidc-env
   ```

## Configuration

Required configuration values:

- `account_id` (secret string) - Your AWS account ID for OIDC provider ARN

To set the account ID as a secret:
```bash
pulumi config set --secret account_id YOUR_AWS_ACCOUNT_ID
```

Or if you need to find your account ID first:
```bash
aws sts get-caller-identity --query Account --output text
```

## Outputs

The stack exports:

- `iam_role_arn` - ARN of the created IAM role
- `rds_policy_arn` - ARN of the RDS access policy
- `esc_environment_name` - Name of the Pulumi ESC environment
- `esc_environment_revision` - Current revision of the ESC environment

View outputs:
```bash
pulumi stack output
```

## Usage

After deployment, the ESC environment provides AWS credentials that can be used in other Pulumi projects:

```yaml
# In your Pulumi.<stack>.yaml
environment:
  - lotctl/aws-oidc-env
```

## Clean Up

To tear down all resources:
```bash
pulumi destroy
```