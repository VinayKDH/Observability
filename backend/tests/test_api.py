from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=__import__("sqlalchemy").pool.StaticPool)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)
headers = {"X-Tenant-ID": "tenant-a", "X-Role": "admin", "X-User-ID": "user-a"}


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_register_duplicate_names_are_distinct():
    first = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name": "Agent", "owner": "team-a"})
    second = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name": "Agent", "owner": "team-b"})
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]

    listed = client.get("/api/v1/tenants/tenant-a/agents", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()["items"]) == 2


def test_ingest_duplicate_and_conflict():
    created = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name": "Agent", "owner": "team-a"})
    agent_id = created.json()["id"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    record = {
        "trace_id": "trace-1",
        "span_id": "span-1",
        "agent_id": agent_id,
        "name": "Root",
        "started_at": now.isoformat(),
        "ended_at": (now + timedelta(seconds=1)).isoformat(),
        "is_root": True,
        "status": "error",
        "error_category": "timeout",
    }
    ingest_headers = {"X-Ingest-Key": "dev-ingest-key"}
    first = client.post("/api/v1/tenants/tenant-a/telemetry/spans", headers=ingest_headers, json=[record])
    second = client.post("/api/v1/tenants/tenant-a/telemetry/spans", headers=ingest_headers, json=[record])
    changed = dict(record, name="Different")
    third = client.post("/api/v1/tenants/tenant-a/telemetry/spans", headers=ingest_headers, json=[changed])

    assert first.json()["accepted"] == 1
    assert second.json()["duplicate"] == 1
    assert third.json()["conflict"] == 1


def test_analytics_nearest_rank_and_unknown_status():
    created = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name": "Agent", "owner": "team-a"})
    agent_id = created.json()["id"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    records = []
    durations = [100, 200, 300, 400]
    statuses = ["success", "success", "success", "error"]
    for index, (duration, root_status) in enumerate(zip(durations, statuses), start=1):
        started = now - timedelta(milliseconds=duration)
        records.append({
            "trace_id": f"trace-{index}",
            "span_id": f"span-{index}",
            "agent_id": agent_id,
            "name": f"Root {index}",
            "started_at": started.isoformat(),
            "ended_at": (started + timedelta(milliseconds=duration)).isoformat(),
            "is_root": True,
            "status": root_status,
        })
    client.post(
        "/api/v1/tenants/tenant-a/telemetry/spans",
        headers={"X-Ingest-Key": "dev-ingest-key"},
        json=records,
    )
    result = client.get(
        f"/api/v1/tenants/tenant-a/agents/{agent_id}/analytics",
        headers=headers,
        params={"start": (now - timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=1)).isoformat()},
    )
    assert result.status_code == 200
    body = result.json()
    assert body["completed_count"] == 4
    assert body["p95_duration_ms"] == "400"
    assert body["failure_rate_percent"] == "25"


def test_cross_tenant_read_is_denied():
    created = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name": "Agent", "owner": "team-a"})
    agent_id = created.json()["id"]
    other = {"X-Tenant-ID": "tenant-b", "X-Role": "viewer", "X-User-ID": "user-b"}
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    result = client.get(
        f"/api/v1/tenants/tenant-a/agents/{agent_id}/executions",
        headers=other,
        params={"start": (now - timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=1)).isoformat()},
    )
    assert result.status_code == 403


def test_trace_reconstructs_parent_and_missing_parent():
    created = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name":"Trace Agent","owner":"team-a"})
    agent_id = created.json()["id"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    records = [
        {"trace_id":"trace-a","span_id":"root-a","agent_id":agent_id,"name":"Root","started_at":now.isoformat(),"ended_at":(now+timedelta(seconds=2)).isoformat(),"is_root":True,"status":"error","error_category":"timeout"},
        {"trace_id":"trace-a","span_id":"child-a","parent_span_id":"root-a","agent_id":agent_id,"name":"Child","started_at":(now+timedelta(seconds=1)).isoformat(),"ended_at":(now+timedelta(seconds=2)).isoformat(),"step_type":"tool"},
        {"trace_id":"trace-a","span_id":"orphan-a","parent_span_id":"missing-parent","agent_id":agent_id,"name":"Orphan","started_at":(now+timedelta(seconds=1)).isoformat(),"ended_at":(now+timedelta(seconds=2)).isoformat()},
    ]
    ingest = client.post("/api/v1/tenants/tenant-a/telemetry/spans", headers={"X-Ingest-Key":"dev-ingest-key"}, json=records)
    assert ingest.json()["accepted"] == 3
    result = client.get(
        f"/api/v1/tenants/tenant-a/agents/{agent_id}/executions/trace-a/root-a/trace",
        headers=headers,
    )
    assert result.status_code == 200
    body = result.json()
    assert body["incomplete"] is True
    assert "missing-parent" in body["missing_parent_ids"]


def test_repeated_failure_requires_three_distinct_roots():
    created = client.post("/api/v1/tenants/tenant-a/agents", headers=headers, json={"name":"Finding Agent","owner":"team-a"})
    agent_id = created.json()["id"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    records = []
    for index in range(3):
        records.append({
            "trace_id":f"finding-trace-{index}",
            "span_id":f"finding-root-{index}",
            "agent_id":agent_id,
            "name":"Failed root",
            "started_at":(now-timedelta(seconds=index+1)).isoformat(),
            "ended_at":now.isoformat(),
            "is_root":True,
            "status":"error",
            "error_category":"timeout",
        })
    client.post("/api/v1/tenants/tenant-a/telemetry/spans", headers={"X-Ingest-Key":"dev-ingest-key"}, json=records)
    result = client.post(
        "/api/v1/tenants/tenant-a/recommendation-evaluations",
        headers=headers,
        params={"agent_id": agent_id},
    )
    assert result.status_code == 200
    body = result.json()
    assert len(body["findings"]) == 1
    finding = body["findings"][0]
    assert finding["execution_count"] == 3
    assert len(finding["executions"]) == 3
