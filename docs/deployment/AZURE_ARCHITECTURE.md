# Azure Deployment Architecture

Production Azure readiness requires approval and provisioning, but the target topology is:

```mermaid
flowchart LR
    DNS["Azure Front Door / App Gateway"]
    WEB["Azure Container Apps - frontend"]
    API["Azure Container Apps - backend"]
    DB["Azure Database for PostgreSQL"]
    REDIS["Azure Managed Redis, optional"]
    KV["Azure Key Vault"]
    ID["Microsoft Entra ID"]
    MON["Azure Monitor"]

    DNS --> WEB
    DNS --> API
    WEB --> API
    API --> DB
    API -. "Approved maintenance jobs" .-> REDIS
    API --> KV
    WEB --> ID
    API --> MON
```

No Azure resources are provisioned or claimed production-ready. Identity, RLS, backup, network, WAF, secret rotation and RPO/RTO require approval.
