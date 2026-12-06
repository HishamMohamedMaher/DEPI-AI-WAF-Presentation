"""AI-WAF Core FastAPI Application and Gateway Entrypoint."""

from __future__ import annotations
from contextlib import asynccontextmanager
import logging
from typing import AsyncGenerator

from fastapi import FastAPI, Request, Response
from waf.context import build_context
from waf.detector import detect
from waf.models import Action, AttackType, Layer, WAFEvent
from waf.proxy import close_client, forward, init_client
import waf.ai_engine as ai_engine
import waf.blacklist as blacklist
import waf.db as db
import waf.event_queue as event_queue
import waf.signatures as signatures

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("ai_waf")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Initializing HTTPX Client...")
    await init_client()

    logger.info("Initializing SQLite telemetry database...")
    try:
        db.init_db()
    except Exception as exc:
        logger.error("Failed to initialize database: %s", exc)

    logger.info("Loading signature detection rules...")
    try:
        rules_count = signatures.load_rules()
        logger.info("Loaded %d signature rules successfully.", rules_count)
    except Exception as exc:
        logger.warning("Could not load signatures from rules.json: %s", exc)

    logger.info("Loading active blacklist from database...")
    try:
        blacklist.load_from_db()
    except Exception as exc:
        logger.warning("Could not load blacklist entries: %s", exc)

    logger.info("Starting background event queue writer...")
    try:
        event_queue.init_queue()
        event_queue.start_background_writer()
    except Exception as exc:
        logger.error("Failed to start background writer: %s", exc)

    logger.info("Loading AI models and executing warmup...")
    try:
        ai_engine.load_models()
        ai_engine.warmup()
    except Exception as exc:
        logger.warning("AI Engine warmup or model loading skipped: %s", exc)

    try:
        yield
    finally:
        logger.info("Shutting down AI-WAF Gateway...")
        try:
            await event_queue.stop_background_writer()
        except Exception as exc:
            logger.warning("Error stopping background writer: %s", exc)

        try:
            db.close_db()
        except Exception as exc:
            logger.warning("Error closing database: %s", exc)

        logger.info("Closing HTTPX Client...")
        await close_client()


app = FastAPI(title="AI-WAF Security Gateway", version="1.0.0", lifespan=lifespan)


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def catch_all(request: Request, path: str) -> Response:
    # 1. Build and sanitize request context
    ctx = await build_context(request)

    # 2. Inspect through multi-tiered detection pipeline
    result = detect(ctx)

    # 3. Create telemetry audit event
    snippet = ""
    if ctx.query_string:
        snippet = ctx.query_string[:200]
    elif ctx.path:
        snippet = ctx.path[:200]

    event = WAFEvent.from_context_and_result(ctx, result, payload_snippet=snippet)

    # 4. Dispatch audit event to asynchronous non-blocking queue
    event_queue.put(event)

    # 5. Enforce blocking decisions
    if result.action == Action.BLOCK:
        # Record violation strike against offending client IP
        try:
            blacklist.record_strike(ctx.client_ip)
        except Exception as exc:
            logger.debug("Failed to record blacklist strike: %s", exc)

        headers = {
            "X-WAF-Action": "block",
            "X-WAF-Layer": result.layer.value if hasattr(result.layer, "value") else str(result.layer),
            "X-WAF-Reason": result.reason,
        }
        if result.rule_id:
            headers["X-WAF-Rule"] = result.rule_id
        if result.attack_type:
            atk_val = result.attack_type.value if hasattr(result.attack_type, "value") else str(result.attack_type)
            headers["X-WAF-Attack-Type"] = atk_val

        # Rate limit block -> HTTP 429
        if result.layer == Layer.RATE_LIMIT:
            headers["Retry-After"] = "60"
            return Response(
                content=f"429 Too Many Requests: {result.reason}\n",
                status_code=429,
                headers=headers,
                media_type="text/plain",
            )

        # Security threat block -> HTTP 403 Forbidden
        return Response(
            content=f"403 Forbidden: Request blocked by AI-WAF ({result.reason})\n",
            status_code=403,
            headers=headers,
            media_type="text/plain",
        )

    # 6. Forward legitimate traffic to upstream backend
    return await forward(request, ctx)
