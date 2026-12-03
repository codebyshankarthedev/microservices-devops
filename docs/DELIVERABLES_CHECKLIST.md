# Expected Deliverables Checklist (Section 09)

| Deliverable | Status | Location / Notes |
| :--- | :--- | :--- |
| GitHub repository structure, branch workflow (`main`, `develop`, `feature/*`), PR template, no committed secrets | Completed locally (push pending `gh auth login`) | `.gitignore`, `.env.example`, `.github/pull_request_template.md` |
| Dockerfiles, Docker Compose configuration, and Nginx configuration | Completed & tested live | `user-service/Dockerfile`, `product-service/Dockerfile`, `order-service/Dockerfile`, `nginx/nginx.conf`, `nginx/Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml` |
| Jenkinsfile and Jenkins setup + successful execution | Completed & verified (`build #4` `SUCCESS`, tag `v1.0.4-47acbb2`) | `Jenkinsfile`, `jenkins/`, `docs/evidence/jenkins-build-console.txt` |
| Terraform files, plan output and infrastructure deployment evidence | Validated & partially applied (`3` ECR repos, lifecycle policies, IAM role + instance profile + policy attachment live in `757968054473`); EC2/SG blocked by account `OptInRequired` | `terraform/*.tf`, `terraform/scripts/ec2_user_data.sh`, `docs/evidence/terraform-validate.txt` |
| Amazon ECR repositories with versioned images | Completed & verified live in `757968054473` (`v1.0.4-47acbb2` & `latest` across all 3 services) | `docs/evidence/ecr-images.txt` |
| Evidence of the three services running (and integration tested) | Verified locally via Docker Compose + Nginx + unittest smoke suite | `tests/test_smoke.py`, `docs/evidence/simulated-failure-output.txt` |
| Prometheus configuration and Grafana dashboard + screenshots | Completed & verified live | `monitoring/`, `docs/screenshots/` |
| Deployment, rollback/recovery, and troubleshooting notes | Completed with live RCA | `docs/DEPLOYMENT_AND_ROLLBACK.md`, `docs/TROUBLESHOOTING_AND_RCA.md` |
| Complete README documenting prerequisites, architecture, deployment steps, and cleanup | Completed | `README.md` |
