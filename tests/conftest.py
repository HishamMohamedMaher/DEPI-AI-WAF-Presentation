"""Pytest test configuration and shared fixtures for AI-WAF."""

import asyncio
from typing import AsyncGenerator, Dict, Any
from dataclasses import dataclass, field
import httpx
from httpx import ASGITransport
import pytest

from waf.main import app
from waf.models import RequestContext
from waf.config_manager import WAFConfig
from waf.proxy import init_client, close_client
from waf.signatures import load_rules

pytest_plugins = ["pytest_asyncio"]


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_config() -> WAFConfig:
    """Fixture providing a WAFConfig instance with test defaults."""
    return WAFConfig(
        backend_url="http://127.0.0.1:3000",
        body_max_size=1048576,
        paranoia_level=1,
        enable_rate_limit=True,
        enable_ai=True,
        enable_signatures=True,
    )


@pytest.fixture
def sample_request_context() -> RequestContext:
    """Fixture providing a benign sample GET RequestContext."""
    return RequestContext(
        method="GET",
        path="/rest/products/search",
        query_string="q=apple",
        headers={"host": "localhost", "user-agent": "test-client"},
        client_ip="192.168.1.100",
        body_raw=b"",
        body_fields={},
        path_normalized="/rest/products/search",
        query_normalized="q=apple",
        body_fields_normalized={},
    )


@pytest.fixture
def malicious_context() -> RequestContext:
    """Fixture providing a malicious RequestContext with a SQLi payload in query."""
    return RequestContext(
        method="GET",
        path="/rest/products/search",
        query_string="q=' OR 1=1--",
        headers={"host": "localhost", "user-agent": "sqlmap/1.5"},
        client_ip="192.168.1.200",
        body_raw=b"",
        body_fields={},
        path_normalized="/rest/products/search",
        query_normalized="q=' or 1=1--",
        body_fields_normalized={},
    )


@pytest.fixture
async def app_client(sample_config) -> AsyncGenerator[httpx.AsyncClient, None]:
    """Asynchronous HTTP test client fixture wrapping the FastAPI application."""
    await init_client()
    try:
        load_rules()
    except Exception:
        pass

    async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        yield client

    await close_client()
