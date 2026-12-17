<!-- sdlc:auto:start adr -->
# ADR-0004: Use AWS for Cloud

Status: Accepted  
Date: 2026-12-08

## Context and Problem Statement

Which Cloud technology does the project use? Decided in architecture v1.

## Considered Options

- AWS
- Google Cloud
- Azure

## Decision Outcome

Chosen option: AWS, because Approved stack. Hosts the SPA (S3/CloudFront), the FastAPI service (Fargate/ALB) and managed PostgreSQL (RDS) in one place with pay-as-you-go pricing and managed backups, reducing ops for a small team.

## Consequences

Some AWS-specific configuration (ALB, RDS, IAM); mitigated by using managed services and keeping the dev footprint small.
<!-- sdlc:auto:end adr -->