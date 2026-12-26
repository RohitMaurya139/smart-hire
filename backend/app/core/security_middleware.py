from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Apply baseline HTTP security headers across all API responses."""

    def __init__(self, app, *, is_production: bool = False) -> None:  # type: ignore[no-untyped-def]
        super().__init__(app)
        self.is_production = is_production

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=()",
        )
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        if self.is_production:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        return response


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window limiter (zero external Redis dependency)."""

    def __init__(self) -> None:
        self._hits: dict[tuple[str, str], deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()

    def allow(
        self,
        *,
        bucket: str,
        client_key: str,
        limit: int,
        window_seconds: int,
    ) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - window_seconds
        key = (bucket, client_key)
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= limit:
                retry_after = max(1, int(window_seconds - (now - q[0])) + 1)
                return False, retry_after
            q.append(now)
            return True, 0


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Apply conservative rate limits to public auth and application submission endpoints."""

    def __init__(
        self,
        app,  # type: ignore[no-untyped-def]
        *,
        limiter: SlidingWindowRateLimiter | None = None,
        enabled: bool = True,
        auth_limit_per_minute: int = 30,
        public_apply_limit_per_minute: int = 20,
    ) -> None:
        super().__init__(app)
        self.limiter = limiter or SlidingWindowRateLimiter()
        self.enabled = enabled
        self.auth_limit_per_minute = auth_limit_per_minute
        self.public_apply_limit_per_minute = public_apply_limit_per_minute

    def _match_rule(self, method: str, path: str) -> tuple[str, int] | None:
        if method == "POST" and path.endswith("/auth/login"):
            return ("auth_login", self.auth_limit_per_minute)
        if method == "POST" and path.endswith("/auth/register"):
            return ("auth_register", self.auth_limit_per_minute)
        if method == "GET" and path.endswith("/auth/google/start"):
            return ("auth_google_start", self.auth_limit_per_minute)
        if method == "POST" and "/public/jobs/" in path and path.endswith("/apply"):
            return ("public_apply", self.public_apply_limit_per_minute)
        return None

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if not self.enabled:
            return await call_next(request)
        rule = self._match_rule(request.method, request.url.path)
        if rule is None:
            return await call_next(request)

        bucket, limit = rule
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = self.limiter.allow(
            bucket=bucket,
            client_key=client_ip,
            limit=limit,
            window_seconds=60,
        )
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Too many requests. Please wait before trying again.",
                    "code": "RATE_LIMITED",
                },
                headers={"Retry-After": str(retry_after)},
            )
        return await call_next(request)


def validate_production_settings(*, app_env: str, jwt_secret_key: str) -> None:
    """Prevent booting in production with default or weak JWT secrets."""
    if app_env.strip().lower() != "production":
        return
    insecure_markers = ("dev-only-change-me", "change-me", "replace-with")
    secret = jwt_secret_key.strip()
    if len(secret) < 32 or any(marker in secret.lower() for marker in insecure_markers):
        raise RuntimeError(
            "Refusing to start in production: JWT_SECRET_KEY must be a unique "
            "random value of at least 32 characters."
        )
