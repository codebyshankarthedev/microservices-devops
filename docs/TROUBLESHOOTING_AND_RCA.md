# Troubleshooting, Logging, and Simulated Failure RCA

## 1. Logging & Diagnostic Commands

| Scope | Command | Purpose |
| :--- | :--- | :--- |
| Service container logs | `docker compose logs -f --tail=100 user-api` | Inspect Python/Flask stack traces and DB init output |
| Nginx reverse proxy logs | `docker logs cnginx-gateway --tail=50` | Inspect HTTP status codes, upstream timing (`rt`, `uct`, `urt`), and DNS errors |
| Database readiness | `docker exec cuser_dbase mysqladmin ping -uappuser -p<pass>` | Verify MySQL health independently of Flask |
| Container-to-container DNS | `docker exec corder-service python -c "import urllib.request; print(urllib.request.urlopen('http://cuser-service:5001/api/users').status)"` | Verify `micro_network` alias resolution (`cuser-service`) |
| Host & Linux system logs (EC2) | `journalctl -u docker --since "1 hour ago"`, `df -h`, `free -m`, `top` | Check host disk/CPU/memory and Docker daemon health |

---

## 2. Simulated Failure & Root Cause Analysis (RCA)

To validate observability and recovery (Section 07 of the assignment), a live container outage was executed against `cuser-service` while Prometheus, Blackbox Exporter, Nginx Exporter, and Grafana were scraping the stack.

Full captured terminal & Prometheus output is saved in [simulated-failure-output.txt](evidence/simulated-failure-output.txt).

### Incident Timeline & Observed Evidence
1. **Baseline (Healthy):**
   - All 7 application containers (`cuser_dbase`, `cproduct_dbase`, `corder_dbase`, `cuser-service`, `cproduct-service`, `corder-service`, `cnginx-gateway`) reported `(healthy)`.
   - Prometheus `probe_success{job="microservices-http"}` returned `1` for `/health`, `/api/users`, `/api/products`, and `/api/orders`.
2. **Fault Injection:**
   - Executed `docker stop cuser-service` to simulate an unexpected container crash/stop.
3. **Detection & Symptoms:**
   - Client request `GET http://127.0.0.1:8088/api/users` failed with **HTTP `502 Bad Gateway`**.
   - Prometheus query `probe_success` immediately reflected `http://nginx:80/api/users = 0` while `/health`, `/api/products`, and `/api/orders` remained `1`.
   - Nginx logs showed:
     - `GET /api/users HTTP/1.1" 502 157 ... rt=4.002`
     - `[error] 45#45: *430 user-api could not be resolved (2: Server failure)`
     - `[error] 45#45: *431 user-api could not be resolved (3: Host not found)`
   - Container inspection (`docker ps -a --filter "name=cuser-service"`) showed: `Exited (137)`.
4. **Root Cause:**
   - The `cuser-service` container stopped (`Exited (137)`), removing its service DNS record (`user-api` / `cuser-service`) from Docker's embedded DNS (`127.0.0.11`). Because `order-service` also calls `http://cuser-service:5001/api/user` for user authentication, any authenticated order actions depending on `user-service` are impacted during the outage while `product-service` stays isolated.
5. **Resolution & Verification:**
   - Executed `docker start cuser-service`.
   - `entrypoint.py` verified MySQL connectivity and `cuser-service` returned to `healthy` status.
   - Because `nginx/nginx.conf` configures `resolver 127.0.0.11 valid=5s` with dynamic upstream variables, Nginx automatically resolved the restored container IP without requiring a manual Nginx reload.
   - `GET http://127.0.0.1:8088/api/users` returned **HTTP `200`** and Prometheus `probe_success` recovered to `1` across all four monitored endpoints.

### Preventive Actions
- `restart: unless-stopped` is configured on all services in `docker-compose.yml` and `docker-compose.prod.yml` so unexpected crashes auto-restart.
- Container `HEALTHCHECK` directives and `depends_on: condition: service_healthy` prevent upstream traffic before DB schema readiness.
- Dynamic DNS re-resolution (`resolver 127.0.0.11 valid=5s`) in Nginx prevents stale container IP caching after restarts or rolling updates.
