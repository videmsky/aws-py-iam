# IAM Policy Resource Filtering and Exclusion Options

## 1. NotResource - Exclude Specific ARNs
Explicitly exclude certain resources while allowing access to everything else:

```json
{
  "Effect": "Allow",
  "Action": "rds:*",
  "NotResource": [
    "arn:aws:rds:*:*:db:production-db",
    "arn:aws:rds:*:*:cluster:prod-cluster"
  ]
}
```

## 2. Resource with Wildcards - Include Only Specific Patterns
Allow access only to resources matching specific naming patterns:

```json
{
  "Effect": "Allow", 
  "Action": "rds:*",
  "Resource": [
    "arn:aws:rds:*:*:db:dev-*",
    "arn:aws:rds:*:*:db:test-*",
    "arn:aws:rds:*:*:cluster:staging-*"
  ]
}
```

## 3. Condition Blocks - Filter by Tags, Names, or Attributes
Use conditions to dynamically filter resources:

### By Resource Tags
```json
{
  "Effect": "Allow",
  "Action": "rds:*", 
  "Resource": "*",
  "Condition": {
    "StringNotEquals": {
      "aws:ResourceTag/Environment": "production"
    }
  }
}
```

### By Resource Name Pattern
```json
{
  "Effect": "Allow",
  "Action": "rds:*", 
  "Resource": "*",
  "Condition": {
    "StringLike": {
      "rds:db-tag/Name": ["dev-*", "test-*"]
    }
  }
}
```

### By Time of Day (for sensitive operations)
```json
{
  "Effect": "Allow",
  "Action": "rds:DeleteDBInstance", 
  "Resource": "*",
  "Condition": {
    "DateGreaterThan": {
      "aws:CurrentTime": "08:00:00Z"
    },
    "DateLessThan": {
      "aws:CurrentTime": "18:00:00Z"
    }
  }
}
```

## 4. Deny Statements - Explicit Blocking
Use explicit deny statements to override allow permissions:

```json
[
  {
    "Effect": "Allow",
    "Action": "rds:*",
    "Resource": "*"
  },
  {
    "Effect": "Deny",
    "Action": [
      "rds:DeleteDBInstance", 
      "rds:DeleteDBCluster",
      "rds:ModifyDBInstance"
    ],
    "Resource": "arn:aws:rds:*:*:db:production-*"
  }
]
```

## 5. Combining Multiple Filters
Mix different approaches for fine-grained control:

```json
{
  "Effect": "Allow",
  "Action": "rds:*",
  "NotResource": [
    "arn:aws:rds:*:*:db:prod-*"
  ],
  "Condition": {
    "StringEquals": {
      "aws:ResourceTag/Team": "engineering"
    },
    "IpAddress": {
      "aws:SourceIp": "203.0.113.0/24"
    }
  }
}
```

## Common Use Cases
- **Development environments**: Use resource name patterns (`dev-*`, `test-*`)
- **Production protection**: Use `NotResource` or `Deny` statements
- **Team-based access**: Filter by resource tags (`Team`, `Owner`, `Project`)
- **Cost control**: Restrict instance types or regions using conditions
- **Time-based restrictions**: Limit destructive actions to business hours