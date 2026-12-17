# Deployment Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start how-it-deploys -->
Pushes to `main` run `.github/workflows/deploy.yml`, which builds the API image (if there is a backend) and deploys the SPA to AWS Amplify. Commits touching only `docs/sdlc/**` don't deploy. Deployments can also be started from the platform's Deployment tab.
<!-- sdlc:auto:end how-it-deploys -->

<!-- sdlc:auto:start environments -->
| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Frontend Host (SPA origin) | React static site served from S3 behind CloudFront | Static build (Vite), served as static assets | CDN edge caching | dev |
| API Service (API origin) | FastAPI on AWS (ECS Fargate or EC2 behind an Application Load Balancer) | Python 3.12 with Uvicorn | 1 task in dev, horizontally scalable | dev |
| Database | Amazon RDS for PostgreSQL 16 | PostgreSQL 16 | Single instance (db.t-class) in dev, automated backups | dev |
<!-- sdlc:auto:end environments -->

<!-- sdlc:auto:start live -->
**Frontend URL:** https://pa7f8fed7fae7.d3j61xaup4zgrx.amplifyapp.com

**Backend URL:** https://54-201-237-3.sslip.io/apps/a7f8fed7fae7/

**Database:** PostgreSQL · app

**Version:** 6f2657da138c

**Commit:** `6f2657d`

**Finished:** 2026-12-17
<!-- sdlc:auto:end live -->

<!-- sdlc:auto:start topology -->
```mermaid
graph LR
  n_Frontend_Host__SPA_origin_["Frontend Host (SPA origin)<br/>React static site served from S3 behind CloudFront"]
  n_API_Service__API_origin_["API Service (API origin)<br/>FastAPI on AWS (ECS Fargate or EC2 behind an Application Load Balancer)"]
  n_Database["Database<br/>Amazon RDS for PostgreSQL 16"]
  n_Frontend_Host__SPA_origin_ -->|"HTTPS"| n_API_Service__API_origin_
  n_API_Service__API_origin_ -->|"TLS (PostgreSQL wire protocol)"| n_Database
```
<!-- sdlc:auto:end topology -->
