# Wellio Deployment Specification

Version: 1.0

---

# Goal

This document defines the production deployment architecture for Wellio.

Deployment objectives:

- High Availability
- Scalability
- Fault Tolerance
- Observability
- Zero Downtime Deployment
- Automated Rollback
- Secure Infrastructure
- Easy Disaster Recovery

---

# Production Stack

```text
Internet
    │
Cloud Firewall
    │
Load Balancer
    │
Nginx
    │
───────────────
│             │
FastAPI    FastAPI
│             │
───────────────
       │
Redis
       │
PostgreSQL
       │
Object Storage
       │
Vector Database
       │
LLM Gateway
       │
Background Workers
```

---

# Infrastructure

Production consists of:

- Reverse Proxy
- API Servers
- Worker Servers
- PostgreSQL
- Redis
- Vector Database
- Object Storage
- Monitoring
- Logging
- Backup Service

---

# Recommended Server Layout

## API

2 Instances

```text
4 CPU

8 GB RAM
```

---

## Worker

2 Instances

```text
4 CPU

8 GB RAM
```

---

## PostgreSQL

```text
8 CPU

16 GB RAM

NVMe SSD
```

---

## Redis

```text
2 CPU

4 GB RAM
```

---

## Vector Database

```text
4 CPU

8 GB RAM
```

---

## Object Storage

S3 Compatible

Examples

- MinIO
- Cloudflare R2
- AWS S3

---

# Docker

Every service runs inside Docker.

No application runs directly on host.

---

# Containers

```text
frontend

backend

worker

scheduler

redis

postgres

vector-db

minio

nginx

watchtower(optional)
```

---

# Docker Network

Separate internal network.

Only nginx exposes ports publicly.

Example

```text
frontend_net

backend_net

storage_net
```

---

# Environment Variables

Never hardcode.

Loaded from

```text
.env.production
```

Examples

```text
DATABASE_URL

REDIS_URL

JWT_SECRET

OPENAI_API_KEY

OBJECT_STORAGE_KEY

SMTP_PASSWORD
```

---

# Secrets

Production uses

- Docker Secrets
- HashiCorp Vault

Preferred:

Vault

---

# Reverse Proxy

Nginx responsibilities

- HTTPS
- Compression
- HTTP/2
- Static files
- Proxy
- Rate Limiting
- Security Headers

---

# HTTPS

TLS 1.3

Certificates

Let's Encrypt

Automatic Renewal

---

# HTTP

Always redirect

HTTP

↓

HTTPS

---

# Compression

Enable

- gzip
- brotli

---

# Cache Headers

Static assets

```text
1 year
```

API

```text
no-cache
```

---

# Frontend Deployment

Build

↓

Generate static files

↓

Serve via Nginx

---

# Backend Deployment

Run using

```text
gunicorn
```

Workers

```text
uvicorn.workers.UvicornWorker
```

Example

```text
4 workers
```

Dynamic scaling supported.

---

# Worker Deployment

Background workers execute

- OCR
- Embedding
- Reminder Engine
- Email
- Notifications
- Report Generation
- Trend Analysis
- Medical Dashboard Updates

Workers must be independent from API.

---

# Scheduler

Dedicated Scheduler service.

Responsibilities

- Reminder Jobs
- Cleanup
- Backup
- Periodic Health Checks
- Medical Follow-ups
- Lab Reminder Generation

---

# Queue

Redis Queue

or

RabbitMQ

Supported.

Default

Redis.

---

# Storage

Medical reports

Images

PDFs

Stored in Object Storage.

Never inside database.

---

# PostgreSQL

Daily

VACUUM

ANALYZE

Autovacuum enabled.

---

Indexes monitored.

Unused indexes removed.

---

# Connection Pool

PgBouncer recommended.

---

# Database Migration

Alembic

Startup

↓

Migration Check

↓

Run

↓

Start API

---

# Rollback

Every deployment tagged.

Rollback command restores previous version.

Database migrations must support downgrade whenever possible.

---

# CI/CD

Pipeline

```text
Lint

↓

Unit Tests

↓

Integration Tests

↓

Security Scan

↓

Docker Build

↓

Push Image

↓

Deploy

↓

Smoke Test

↓

Health Check
```

Deployment stops immediately on failure.

---

# Git Strategy

Main

Production

Develop

Development

Feature Branches

Every feature merged via Pull Request.

---

# Image Registry

Private Registry

Examples

- GitHub Container Registry
- GitLab Registry
- Harbor

---

# Versioning

Semantic Versioning

Example

```text
1.4.2
```

Every deployment tagged.

---

# Health Checks

Every service exposes

```text
/health
```

and

```text
/ready
```

---

Health includes

- Database
- Redis
- Vector DB
- Storage
- LLM Gateway

---

# Monitoring

Prometheus

Metrics

- CPU
- RAM
- Requests
- Latency
- Error Rate
- Queue Size
- Embedding Jobs
- Reminder Jobs

---

# Dashboards

Grafana

Create dashboards for

- API
- Workers
- Database
- AI
- Crawler
- Reminder Engine

---

# Logging

Structured JSON Logs.

Collected by

Loki

or

ELK Stack.

---

# Log Retention

Application

30 Days

Audit

7 Years

Security

1 Year

---

# Error Tracking

Sentry

Capture

- Backend Exceptions
- Frontend Errors
- Worker Failures

Sensitive information removed before sending.

---

# Alerting

Send alerts for

- High Error Rate
- High Latency
- Failed Deployments
- Queue Overflow
- PostgreSQL Failure
- Redis Failure
- Vector DB Failure
- Object Storage Failure
- Reminder Failure
- LLM Timeout

---

# Backup

Database

Daily Full Backup

Hourly WAL Archive

---

Object Storage

Incremental Backup

Daily

---

Vector Database

Snapshot

Daily

---

Redis

Persistence enabled.

---

# Backup Validation

Backups are restored automatically into staging every week.

Unverified backups are considered invalid.

---

# Disaster Recovery

Recovery Objectives

RPO

```text
≤ 1 hour
```

RTO

```text
≤ 2 hours
```

---

# Scaling

Horizontal

Supported for

- API
- Workers
- Crawler
- OCR

Vertical

Supported for

- PostgreSQL
- Redis
- Vector Database

---

# Autoscaling

Based on

- CPU
- Queue Size
- Active Users
- Response Time

---

# Blue-Green Deployment

Supported.

Flow

Blue

↓

Deploy Green

↓

Health Check

↓

Switch Traffic

↓

Remove Blue

---

# Rolling Deployment

Alternative strategy.

Replace one instance at a time.

No downtime.

---

# Maintenance Mode

Admin toggle.

Users receive friendly maintenance page.

Critical reminder jobs continue running.

---

# Feature Flags

Support gradual rollout.

Examples

- New AI Model
- New Reminder Engine
- OCR Improvements
- Doctor Dashboard

---

# Object Storage Lifecycle

Temporary uploads

Delete after

```text
24 hours
```

if unused.

Deleted user files removed permanently after retention policy.

---

# Email

SMTP Provider configurable.

Support

- Password Reset
- Reminder Notifications
- Verification
- Medical Reports

---

# Notification Providers

Support

- Email
- Push Notification
- SMS
- In-App Notification

Through unified Notification Service.

---

# Timezone

All timestamps stored in UTC.

Frontend converts to user's timezone.

---

# Localization

Deployment supports

- Persian
- English

Architecture prepared for additional languages.

---

# Production Checklist

Before release

- Docker images built.
- Tests passed.
- Security scans passed.
- Migrations validated.
- Health checks passed.
- Monitoring active.
- Alerts configured.
- HTTPS verified.
- Backups verified.
- Rollback tested.
- Environment variables validated.
- Secrets rotated if required.

---

# Deployment Checklist

1. Pull latest images.
2. Validate environment variables.
3. Apply database migrations.
4. Start infrastructure services.
5. Start backend.
6. Start workers.
7. Start scheduler.
8. Start frontend.
9. Execute smoke tests.
10. Verify monitoring.
11. Enable traffic.
12. Tag release.

---

# Definition of Done

Deployment is considered successful only if:

- All containers are healthy.
- API readiness checks pass.
- Frontend is accessible.
- Database migrations complete successfully.
- Reminder engine is operational.
- Vector search is functional.
- Object storage is reachable.
- Monitoring and alerting are active.
- Logs are collected correctly.
- HTTPS is enforced.
- Security headers are present.
- Automated backups are enabled.
- Smoke tests pass.
- Rollback path has been validated.
- Zero Critical deployment issues remain.