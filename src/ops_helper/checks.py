"""Endpoint and certificate checks."""

from __future__ import annotations

import socket
import ssl
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import urlparse


@dataclass
class Target:
    name: str
    url: str
    expect_status: int = 200
    timeout_s: float = 5.0
    cert_warn_days: int = 21
    tags: list[str] = field(default_factory=list)


@dataclass
class Result:
    target: Target
    ok: bool
    status: Optional[int] = None
    latency_ms: Optional[int] = None
    cert_days_left: Optional[int] = None
    error: Optional[str] = None

    @property
    def warnings(self) -> list[str]:
        out = []
        if self.cert_days_left is not None and self.cert_days_left < self.target.cert_warn_days:
            out.append(f"cert expires in {self.cert_days_left}d")
        if self.latency_ms is not None and self.latency_ms > 1500:
            out.append(f"slow ({self.latency_ms} ms)")
        return out


def cert_days_left(host: str, port: int = 443, timeout_s: float = 5.0) -> int:
    ctx = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=timeout_s) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as tls:
            not_after = tls.getpeercert()["notAfter"]
    expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
    return (expires - datetime.now(timezone.utc)).days


def check(target: Target) -> Result:
    started = time.monotonic()
    req = urllib.request.Request(target.url, headers={"User-Agent": "ops-helper/0.3"})
    try:
        with urllib.request.urlopen(req, timeout=target.timeout_s) as resp:
            status = resp.status
    except urllib.error.HTTPError as e:
        status = e.code
    except (urllib.error.URLError, socket.timeout, ConnectionError) as e:
        return Result(target, ok=False, error=str(getattr(e, "reason", e)))
    latency = int((time.monotonic() - started) * 1000)

    days = None
    parsed = urlparse(target.url)
    if parsed.scheme == "https":
        try:
            days = cert_days_left(parsed.hostname or "", parsed.port or 443, target.timeout_s)
        except (OSError, ssl.SSLError) as e:
            return Result(target, ok=False, status=status, latency_ms=latency, error=f"tls: {e}")

    return Result(target, ok=status == target.expect_status, status=status, latency_ms=latency, cert_days_left=days)
