## Summary
Describe the DevOps, infrastructure, or pipeline change in this pull request.

## Checklist
- [ ] No secrets, `.env`, `.tfvars`, or private keys are committed
- [ ] `docker compose config` passes cleanly
- [ ] `terraform fmt -check` and `terraform validate` pass (if Terraform files changed)
- [ ] Pipeline stages (`Validate`, `Build`, `Test`) verified
- [ ] Documentation (`README.md` / runbooks) updated if needed
