# Expected Deliverables Checklist (Section 09)

| Deliverable | Status | Location / Notes |
| :--- | :--- | :--- |
| GitHub repository structure, branch workflow (`main`, `develop`, `feature/*`), PR template, no committed secrets | Completed locally (push pending `gh auth login`) | `.gitignore`, `.env.example`, `.github/pull_request_template.md` |
| Dockerfiles, Docker Compose configuration, and Nginx configuration | Completed & tested live | `user-service/Dockerfile`, `product-service/Dockerfile`, `order-service/Dockerfile`, `nginx/nginx.conf`, `nginx/Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml` |
| Jenkinsfile and Jenkins setup | Completed & configured locally | `Jenkinsfile`, `jenkins/Dockerfile`, `jenkins/docker-compose.jenkins.yml`, `jenkins/init.groovy.d/01-create-pipeline-job.groovy` |
| Terraform files and validation output | Completed & validated (`terraform validate` passed); live `apply` blocked by IAM user permissions (`apkstore888-s3` lacks EC2/ECR/IAM) | `terraform/*.tf`, `terraform/scripts/ec2_user_data.sh`, `docs/evidence/terraform-validate.txt` |
| Amazon ECR repositories with versioned images | Pending AWS IAM permissions | Defined in `terraform/ecr.tf`; push automated in `Jenkinsfile` `Push to ECR` stage |
| Evidence of the three services running (and integration tested) | Verified locally via Docker Compose + Nginx + unittest smoke suite | `tests/test_smoke.py`, `docs/evidence/simulated-failure-output.txt` |
| Prometheus configuration and Grafana dashboard + screenshots | Completed & verified live | `monitoring/`, `docs/screenshots/` |
| Deployment, rollback/recovery, and troubleshooting notes | Completed with live RCA | `docs/DEPLOYMENT_AND_ROLLBACK.md`, `docs/TROUBLESHOOTING_AND_RCA.md` |
| Complete README documenting prerequisites, architecture, deployment steps, and cleanup | Completed | `README.md` |
