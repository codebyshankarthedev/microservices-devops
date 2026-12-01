# Deployment, Rollback, and Recovery Procedure

## 1. Architecture Summary

```text
GitHub (main/develop) --webhook--> Jenkins Controller (local workstation)
                                       |
                                       v (Checkout -> Validate -> Build -> Tag -> Test)
                                   Amazon ECR (3 repositories: user, product, order)
                                       |
                                       v (IAM Instance Role pull)
                                   AWS EC2 Ubuntu Host (Docker Compose + Nginx)
                                       |-- Nginx Reverse Proxy (:80)
                                       |-- User Service (:5001) + MySQL
                                       |-- Product Service (:5002) + MySQL
                                       |-- Order Service (:5003) + MySQL
                                       +-- Node Exporter + Blackbox Exporter -> Prometheus (:9090) -> Grafana (:3000)
```

---

## 2. Standard Release Deployment

### Local Verification Stack
```bash
cp .env.example .env   # Populate local secrets (never commit .env)
docker compose build
docker compose up -d
BASE_URL=http://127.0.0.1 python3 -m unittest discover -s tests -p "test_*.py" -v
```

### AWS EC2 Production Deployment (via Jenkins or Manual)
1. Provision infrastructure with Terraform:
   ```bash
   cd terraform
   cp terraform.tfvars.example terraform.tfvars   # Set allowed_ssh_cidr & allowed_admin_cidr to <YOUR_IP>/32
   terraform init
   terraform validate
   terraform plan -out=tfplan
   terraform apply tfplan
   ```
2. Push tagged images (`v1.0.<BUILD>-<SHA>`) to the three ECR repositories:
   ```bash
   aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin <ECR_REGISTRY>
   docker push <ECR_REGISTRY>/microservices-devops-user-service:<TAG>
   docker push <ECR_REGISTRY>/microservices-devops-product-service:<TAG>
   docker push <ECR_REGISTRY>/microservices-devops-order-service:<TAG>
   ```
3. On the EC2 host (`/opt/microservices`), pull and roll out the release using the EC2 IAM instance role:
   ```bash
   aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin <ECR_REGISTRY>
   export ECR_REGISTRY=<ECR_REGISTRY>/microservices-devops
   export IMAGE_TAG=<TAG>
   docker compose -f docker-compose.prod.yml pull
   docker compose -f docker-compose.prod.yml up -d --remove-orphans
   ```
4. Verify all endpoints behind Nginx:
   ```bash
   curl -fsS http://<EC2_PUBLIC_IP>/health
   curl -fsS http://<EC2_PUBLIC_IP>/api/users
   curl -fsS http://<EC2_PUBLIC_IP>/api/products
   curl -fsS http://<EC2_PUBLIC_IP>/api/orders
   ```

---

## 3. Rollback & Recovery Procedure

Every successful Jenkins deployment records the active release tag in `/opt/microservices/.current_tag` and preserves the prior release tag in `/opt/microservices/.previous_tag`.

### Automated Rollback (Jenkins `post { failure }` stage)
If `ROLLBACK_ON_FAILURE=true` and the `Verify` stage fails after `Deploy to EC2`, the `Jenkinsfile` automatically reads `/opt/microservices/.previous_tag` and executes:
```bash
IMAGE_TAG="$PREV_TAG" docker compose -f docker-compose.prod.yml up -d
```

### Manual Rollback on EC2
```bash
ssh ubuntu@<EC2_PUBLIC_IP>
cd /opt/microservices
PREV_TAG=$(cat /opt/microservices/.previous_tag)
aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin <ECR_REGISTRY>
IMAGE_TAG="$PREV_TAG" docker compose -f docker-compose.prod.yml pull
IMAGE_TAG="$PREV_TAG" docker compose -f docker-compose.prod.yml up -d
```

### Database & Host Recovery
- Persistent MySQL volumes (`userdb_vol`, `productdb_vol`, `orderdb_vol`) survive container restarts and image rollbacks.
- If a container enters an unhealthy state, inspect logs and restart only the impacted service:
  ```bash
  docker compose -f docker-compose.prod.yml logs --tail=100 <service>
  docker compose -f docker-compose.prod.yml up -d --force-recreate <service>
  ```

---

## 4. Safe Resource Cleanup

To avoid ongoing AWS charges after evaluation:
```bash
cd terraform
terraform destroy
```
Because all three `aws_ecr_repository` resources set `force_delete = true`, `terraform destroy` cleanly removes the EC2 instance, IAM role/profile, security group, key pair, and ECR repositories in one command.
