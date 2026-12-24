# Retention and Deletion

Retention periods are not approved. No automatic deletion policy is implemented.

Before production:

- define tenant-specific retention for spans, findings and audit records;
- define backup expiry and tenant-safe restore;
- define deletion cascades and legal hold behavior;
- verify deletion against a representative restore;
- document RPO/RTO and recovery tests.
