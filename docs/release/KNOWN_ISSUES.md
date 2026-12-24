# Known Issues

1. Local auth uses development headers and a static ingestion key.
2. The ingestion endpoint is JSON-based and is not a final OTLP implementation.
3. PostgreSQL RLS and production migrations are not implemented.
4. Docker Compose includes Redis but no Celery worker or maintenance job implementation.
5. The frontend agent list is live; core filter and trace routes are presentation states until tenant selectors and full workflow UI are completed.
6. Cost root-key and rate semantics require final contract review.
7. No retention, legal hold or backup policy is implemented.
