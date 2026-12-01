# Microservices CI/CD Automation, AWS Deployment & Monitoring

End-to-end DevOps implementation taking an existing three-microservice application (**User Service**, **Product Service**, **Order Service** from [`saqibbutt/python-flask-microservices`](https://github.com/saqibbutt/python-flask-microservices)) from source control through containerization, Nginx reverse-proxy routing, Terraform AWS provisioning, Jenkins CI/CD automation, and Prometheus/Grafana observability.

> **Scope Note:** Per the internship specification, application business logic and feature development are out of scope; only DevOps/infrastructure/configuration wrappers (`Dockerfile`, `entrypoint.py`, env-var fallback in `config.py`, Compose, Nginx, Terraform, Jenkins, Monitoring, Tests, and Docs) were added.

---

## Architecture

```mermaid
flowchart LR
    Dev[Developer Commit / PR] --> GH[GitHub Repo]
    GH -->|Webhook| J[Jenkins Controller<br/>Checkout -> Validate -> Build -> Tag -> Test]
    J -->|Push versioned images| ECR[Amazon ECR x3<br/>user / product / order]
    J -->|SSH deploy| EC2[AWS EC2 Ubuntu Host<br/>Docker Compose + IAM Role]
    ECR -->|Pull via IAM Instance Role| EC2

    subgraph EC2_Host [EC2 / Local Docker Stack]
        NGINX[Nginx Reverse Proxy :80]
        US[User Service :5001] --> UDB[(MySQL user-db)]
        PS[Product Service :5002] --> PDB[(MySQL product-db)]
        OS[Order Service :5003] --> ODB[(MySQL order-db)]
        OS -->|http://cuser-service:5001| US
        NGINX --> US
        NGINX --> PS
        NGINX --> OS
        NE[Node Exporter] --> PROM[Prometheus :9090]
        BBE[Blackbox Exporter] --> PROM
        NXE[Nginx Exporter] --> PROM
        PROM --> GRAF[Grafana :3000]
    end
```

---

## Repository Structure

```text
.
├── user-service/                 # Existing User microservice + Dockerfile & entrypoint.py
├── product-service/              # Existing Product microservice + Dockerfile & entrypoint.py
├── order-service/                # Existing Order microservice + Dockerfile & entrypoint.py
├── nginx/                        # Nginx reverse proxy config & Dockerfile
├── monitoring/                   # Prometheus, Node Exporter, Blackbox Exporter, Nginx Exporter, Grafana
├── jenkins/                      # Local Jenkins controller Dockerfile, Compose, & Groovy init job
├── terraform/                    # AWS EC2, 3x ECR, Security Groups, IAM Role/Profile, Budget alert
├── tests/                        # Automated end-to-end smoke & inter-service integration tests
├── docs/                         # Deployment/rollback guide, RCA report, deliverables & evidence
├── docker-compose.yml            # Local full-stack build & run definition
├── docker-compose.prod.yml       # Production EC2 Compose pulling versioned ECR images
├── Jenkinsfile                   # 8-stage CI/CD pipeline with ECR push, EC2 deploy, & rollback
└── .env.example                  # Parameterized environment template (no secrets committed)
```

---

## Prerequisites

- **Docker Engine & Docker Compose v2**
- **Terraform >= 1.5**
- **AWS CLI v2** and an AWS IAM identity with EC2, VPC/SecurityGroup, ECR, and IAM permissions
- **Git & GitHub CLI (`gh`)** (authenticated for repository creation/push and webhooks)
- **SSH key pair** (`~/.ssh/id_rsa.pub`)

---

## 1. Local Deployment & Verification

1. **Configure environment variables** (never commit `.env`):
   ```bash
   cp .env.example .env
   ```
   *(If local port `80`, `9090`, `3000`, or `8080` is occupied on your workstation, set `NGINX_PORT`, `PROMETHEUS_PORT`, `GRAFANA_PORT`, and `JENKINS_PORT` in `.env`.)*

2. **Build and start the 3 microservices, 3 MySQL databases, and Nginx gateway:**
   ```bash
   docker compose build
   docker compose up -d
   docker compose ps
   ```

3. **Run the automated integration test suite:**
   ```bash
   docker run --rm --network micro_network -i -e BASE_URL=http://nginx python:3.7-slim python - < tests/test_smoke.py
   ```

4. **Start Prometheus + Node Exporter + Blackbox Exporter + Nginx Exporter + Grafana:**
   ```bash
   docker compose -f monitoring/docker-compose.monitoring.yml --env-file .env up -d
   ```

---

## 2. AWS Infrastructure Provisioning (Terraform)

1. Copy and edit variables with **your restricted public IP** (`/32` — `variables.tf` rejects `0.0.0.0/0` for SSH and admin ports):
   ```bash
   cd terraform
   cp terraform.tfvars.example terraform.tfvars
   ```
2. Validate and apply:
   ```bash
   terraform init
   terraform fmt -check -recursive
   terraform validate
   terraform plan -out=tfplan
   terraform apply tfplan
   ```
3. Provisioned resources:
   - **1 Ubuntu 22.04 EC2 instance** (`t3.small` default, encrypted `gp3` root volume, `user_data` installs Docker, Compose v2, AWS CLI v2, and 2 GiB swap)
   - **3 Amazon ECR repositories** (`microservices-devops-user-service`, `product-service`, `order-service`) with `scan_on_push = true` and lifecycle cleanup policies
   - **IAM Role + Instance Profile** (`AmazonEC2ContainerRegistryReadOnly`) so EC2 pulls from ECR without static AWS keys
   - **Security Group** allowing port `80` for HTTP traffic, port `22` restricted to `allowed_ssh_cidr`, and ports `3000`/`9090` restricted to `allowed_admin_cidr`
   - **Optional AWS Budget Alert** (`create_budget_alert = true`)

---

## 3. Jenkins CI/CD Pipeline

1. Start the local Jenkins controller (bound to `127.0.0.1` only):
   ```bash
   docker compose -f jenkins/docker-compose.jenkins.yml --env-file .env up -d --build
   ```
2. Retrieve the initial admin password:
   ```bash
   docker exec cjenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
   ```
3. Configure Jenkins credentials for AWS deployment (`aws-region-id`, `aws-ecr-registry`, `aws-ecr-push-creds`, `ec2-host-ip`, `ec2-ssh-key`), and optionally connect a GitHub webhook (`http://<jenkins-url>/github-webhook/`).
4. Pipeline stages in [`Jenkinsfile`](Jenkinsfile):
   `Checkout -> Validate -> Build -> Tag -> Test -> Push to ECR -> Deploy to EC2 -> Verify`

---

## 4. Monitoring, Troubleshooting & Rollback

- **Grafana Dashboard (`Microservices & Host Monitoring`):** Auto-provisioned with Prometheus datasource showing Service Availability (`probe_success`), HTTP Probe Latency, Host CPU %, Host Memory %, and Root Disk Usage %.
- **Troubleshooting & Simulated Failure RCA:** See [docs/TROUBLESHOOTING_AND_RCA.md](docs/TROUBLESHOOTING_AND_RCA.md).
- **Deployment & Rollback Guide:** See [docs/DEPLOYMENT_AND_ROLLBACK.md](docs/DEPLOYMENT_AND_ROLLBACK.md).
- **Deliverables Matrix:** See [docs/DELIVERABLES_CHECKLIST.md](docs/DELIVERABLES_CHECKLIST.md).

---

## 5. Safe Resource Cleanup

Always destroy AWS resources after completing verification to avoid ongoing charges:
```bash
cd terraform
terraform destroy
```
Local cleanup:
```bash
docker compose -f monitoring/docker-compose.monitoring.yml down -v
docker compose -f jenkins/docker-compose.jenkins.yml down -v
docker compose down -v
```
