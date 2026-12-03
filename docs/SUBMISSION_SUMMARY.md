# Internship Submission Summary

- **GitHub Repository:** https://github.com/codebyshankarthedev/microservices-devops
- **Application Scope:** Existing 3-microservice Flask application (`user-service`, `product-service`, `order-service`) from [`saqibbutt/python-flask-microservices`](https://github.com/saqibbutt/python-flask-microservices) — zero application feature changes.

## Deliverables Mapping (PDF Section 09)

| # | Required Deliverable | Evidence / File in Repo | Status |
| :--- | :--- | :--- | :--- |
| 1 | GitHub repo URL with DevOps & deployment files | Branches `main`, `develop`, `feature/devops-implementation`; [`.gitignore`](../.gitignore), [`.env.example`](../.env.example), [PR template](../.github/pull_request_template.md) | Complete & pushed |
| 2 | Dockerfiles, Docker Compose & Nginx config | [`user-service/Dockerfile`](../user-service/Dockerfile), [`product-service/Dockerfile`](../product-service/Dockerfile), [`order-service/Dockerfile`](../order-service/Dockerfile), [`docker-compose.yml`](../docker-compose.yml), [`docker-compose.prod.yml`](../docker-compose.prod.yml), [`nginx/nginx.conf`](../nginx/nginx.conf) | Complete & verified live |
| 3 | Jenkinsfile & successful pipeline evidence | [`Jenkinsfile`](../Jenkinsfile), [`jenkins/`](../jenkins), [`jenkins-build-console.txt`](evidence/jenkins-build-console.txt) (Build `#4` `SUCCESS`) | Complete & verified live |
| 4 | Terraform files, plan & deployment evidence | [`terraform/`](../terraform), [`terraform-validate.txt`](evidence/terraform-validate.txt) | Validated locally; live `plan`/`apply` pending active AWS IAM credentials for account `757968054473` |
| 5 | Amazon ECR repositories with versioned images | [`terraform/ecr.tf`](../terraform/ecr.tf), `Push to ECR` stage in [`Jenkinsfile`](../Jenkinsfile) | Pending active AWS IAM credentials for `757968054473` |
| 6 | Evidence of 3 services running on AWS EC2 | Local smoke suite [`tests/test_smoke.py`](../tests/test_smoke.py) passed (`3/3`) | Verified locally; EC2 live check pending `terraform apply` |
| 7 | Prometheus config & Grafana screenshots | [`monitoring/`](../monitoring), [`prometheus-targets.png`](screenshots/prometheus-targets.png), [`grafana-dashboard.png`](screenshots/grafana-dashboard.png) | Complete & verified live |
| 8 | Deployment, rollback/recovery & troubleshooting notes | [`DEPLOYMENT_AND_ROLLBACK.md`](DEPLOYMENT_AND_ROLLBACK.md), [`TROUBLESHOOTING_AND_RCA.md`](TROUBLESHOOTING_AND_RCA.md), [`simulated-failure-output.txt`](evidence/simulated-failure-output.txt) | Complete & verified live |
| 9 | README (prerequisites, architecture, deploy, cleanup) | [`README.md`](../README.md) | Complete |
