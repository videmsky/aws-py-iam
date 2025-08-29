"""An AWS Python Pulumi program with IAM Role and RDS Policy"""

import json
import yaml
import pulumi
from pulumi_aws import iam, get_caller_identity
from pulumi_pulumiservice import Environment

# Get current AWS account ID
config = pulumi.Config()
account_id = config.require_secret("account_id")
organization = pulumi.get_organization()
project = pulumi.get_project()

# Create IAM Policy for full RDS access
rds_policy_document = {
	"Version": "2012-10-17",
	"Statement": [
		{
			"Sid": "VisualEditor0",
			"Effect": "Allow",
			"Action": "rds:*",
			"Resource": "*"
		}
	]
}

rds_policy = iam.Policy("rds-full-access-policy",
	description="Full access to RDS services",
	policy=json.dumps(rds_policy_document)
)

# Create IAM Role with Web Identity trust policy
def create_trust_policy(account_id_val):
	return json.dumps({
		"Version": "2012-10-17",
		"Statement": [
			{
				"Effect": "Allow",
				"Principal": {
					"Federated": f"arn:aws:iam::{account_id_val}:oidc-provider/api.pulumi.com/oidc"
				},
				"Action": "sts:AssumeRoleWithWebIdentity",
				"Condition": {
					"StringEquals": {
						"api.pulumi.com/oidc:aud": [
							"team-ce",
							"aws:team-ce"
						]
					}
				}
			}
		]
	})

trust_policy_document = account_id.apply(create_trust_policy)

oidc_role = iam.Role("pulumi-oidc-role",
	assume_role_policy=trust_policy_document,
	description="Role for Pulumi ESC OIDC authentication"
)

# Attach the RDS policy to the role
role_policy_attachment = iam.RolePolicyAttachment("rds-policy-attachment",
	role=oidc_role.name,
	policy_arn=rds_policy.arn
)

# Create ESC Environment configuration using Output.all() to handle async values
def create_esc_config(role_arn):
	return yaml.dump({
		"values": {
			"aws": {
				"creds": {
					"fn::open::aws-login": {
						"oidc": {
							"duration": "1h",
							"roleArn": role_arn,
							"sessionName": "pulumi-environments-session"
						}
					}
				}
			},
			"environmentVariables": {
				"AWS_ACCESS_KEY_ID": "${aws.creds.accessKeyId}",
				"AWS_SECRET_ACCESS_KEY": "${aws.creds.secretAccessKey}",
				"AWS_SESSION_TOKEN": "${aws.creds.sessionToken}"
			}
		}
	})

# Create ESC Environment
esc_environment = Environment("aws-oidc-environment",
	name="oidc-test-two",
	organization=organization,
	project=project,
	yaml=oidc_role.arn.apply(lambda arn: pulumi.StringAsset(create_esc_config(arn)))
)

# Exports
pulumi.export('iam_role_arn', oidc_role.arn)
pulumi.export('rds_policy_arn', rds_policy.arn)
pulumi.export('esc_environment_name', esc_environment.name)
pulumi.export('esc_environment_revision', esc_environment.revision)
