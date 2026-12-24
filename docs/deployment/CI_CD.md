# CI/CD

GitHub Actions runs backend pytest and frontend test/type/build jobs.

Production release additionally requires:

- PostgreSQL migration rehearsal;
- container image signing;
- dependency and secret scanning;
- environment-specific approvals;
- backup/restore verification;
- rollout and rollback runbook.
