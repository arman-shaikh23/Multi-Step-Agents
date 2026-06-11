"""API integration tests."""

import pytest


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


@pytest.mark.asyncio
async def test_settings_endpoint(client):
    response = await client.get("/api/settings")
    assert response.status_code == 200
    data = response.json()
    assert "default_model" in data


@pytest.mark.asyncio
async def test_memory_list(client):
    response = await client.get("/api/memory/long-term")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_memory_save_and_search(client):
    save_resp = await client.post("/api/memory/long-term", json={
        "session_id": "test-session",
        "content": "User likes Python programming",
        "category": "preference",
    })
    assert save_resp.status_code == 200

    search_resp = await client.post("/api/memory/search", json={
        "query": "Python",
        "session_id": "test-session",
    })
    assert search_resp.status_code == 200
    results = search_resp.json()
    assert len(results) >= 1


@pytest.mark.asyncio
async def test_knowledge_stats(client):
    response = await client.get("/api/knowledge/stats")
    assert response.status_code == 200
    data = response.json()
    assert "document_count" in data


@pytest.mark.asyncio
async def test_metrics_summary(client):
    response = await client.get("/api/metrics/summary")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_agent_run_validation(client):
    response = await client.post("/api/agents/run", json={"query": ""})
    assert response.status_code == 422
