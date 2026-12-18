# Andaaz Se — AWS Deployment Guide

> **Important**: No billable AWS resources have been provisioned automatically. Review costs and account permissions before running deployment commands.

## 1. Current Observed AWS Account Status (`andaazse` profile, `ap-south-1`)

- **Amazon S3 (`andaazse-audio-063298174660`)**: Accessible (`HEAD 200`, `PublicAccessBlock` all `True`, audio & WebP image `PutObject`, presigned URL `200`, unauthenticated public GET blocked `403` — all live-verified).
- **Amazon DynamoDB (`andaazse-recipes`)**: **ACTIVE** (`PAY_PER_REQUEST`, PK `recipe_id` String); live CRUD (`put_item`, `get_item`, `update`, paginated `scan`, `delete_item`) and `108` curated recipe seed verified against AWS.
- **Amazon Transcribe**: Still blocked by `SubscriptionRequiredException` on the configured AWS account (`andaazse-dev`). The backend preserves S3 audio uploads and automatically surfaces the clearly labeled Demonstration Fallback workflow until Amazon Transcribe is subscribed.
- **Cloud Hosting & Qwen Inference (`App Runner` / `CloudFront` / `Ollama GPU`)**: CloudFormation blueprint and Dockerfile are ready; no paid hosting stack or GPU inference endpoint has been provisioned automatically (awaiting deployment approval).

## 2. Prepared Infrastructure Artifacts

- CloudFormation Blueprint: [cloudformation-template.yaml](file:///D:/AI_PROJECTS/Andaaz-Se/infra/cloudformation-template.yaml)
  - Private S3 frontend bucket + CloudFront Distribution (OAC, HTTPS redirect, SPA 403/404 fallback)
  - Private encrypted S3 audio bucket with CORS & versioning
  - DynamoDB `andaazse-recipes-<env>` (with `language-index` and `region-index` GSIs + point-in-time recovery) and `andaazse-users-<env>`
  - Least-privilege `BackendRuntimeRole`
- IAM Policy Reference: [iam-policy-least-privilege.json](file:///D:/AI_PROJECTS/Andaaz-Se/infra/iam-policy-least-privilege.json)
- Backend Container Image: [Dockerfile](file:///D:/AI_PROJECTS/Andaaz-Se/backend/Dockerfile)

## 3. Deployment Steps (After Approval)

1. Deploy CloudFormation stack (`infra/cloudformation-template.yaml`) with a strong `AuthSecretParam` and your production `AllowedOrigin`.
2. Build and push `backend/Dockerfile` to ECR and launch on AWS App Runner or ECS Fargate behind HTTPS, setting `ANDAAZ_STORAGE_BACKEND=dynamodb`, `DYNAMODB_TABLE_NAME`, `S3_BUCKET_NAME`, `CORS_ORIGINS`, `ANDAAZ_AUTH_SECRET`, and `OLLAMA_BASE_URL` (pointing to a GPU EC2/ECS Ollama host serving `qwen2.5:3b`).
3. Build frontend with `VITE_API_BASE_URL=https://api.yourdomain.com npm run build`, sync `frontend/dist/` to the S3 frontend bucket, and invalidate CloudFront.
4. Run `ANDAAZ_STORAGE_BACKEND=dynamodb python scripts/seed_recipes.py` once to populate the curated 108-recipe archive.
