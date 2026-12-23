"""Local and Space WSGI entry point. No external requests or persistent sessions."""
import argparse
import json
import re
import sys
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from recursive_ai import Project, schedule, solve  # noqa: E402

POLICIES = ("A", "B", "One", "R")
ASSETS = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/transport.js": ("transport.js", "text/javascript"), "/app.js": ("app.js", "text/javascript"), "/icon.svg": ("icon.svg", "image/svg+xml"),
          "/model.md": ("model.md", "text/plain"), "/README.md": ("README.md", "text/plain")}
cached = lru_cache(maxsize=48)(solve)


def present(data):
    if not isinstance(data, dict) or not set(data) <= {"project", "policy", "plan", "path"}:
        raise ValueError("Expected project plus optional policy, plan and path")
    params = data.get("project", {})
    if not isinstance(params, dict) or not set(params) <= {"C", "T", "q", "d", "g", "eta", "f", "locked"}:
        raise ValueError("Unknown project input")
    for key in ("g", "eta"):
        if key in params and not re.fullmatch(r"(?:[0-9]{1,5}(?:[.][0-9]{1,6}|/[0-9]{1,6})?|[.][0-9]{1,6})",
                                              str(params[key])):
            raise ValueError("Use a decimal or fraction with at most six digits after . or /")
    p = Project(**params)
    if p.T > 2000 or p.C > 1000 or p.f > 1000 or p.d > 2000 or p.g > 4:
        raise ValueError("Simulator limits: C and fee up to 1,000, T and wait up to 2,000, gain up to 4")
    policy = data.get("policy", "R")
    i, k = data.get("plan", 0), data.get("path", 0)
    if policy not in POLICIES or not all(type(x) is int and x >= 0 for x in (i, k)):
        raise ValueError("Choose A, B, One or R and nonnegative indices")
    result = cached(p)
    choices = getattr(result, policy).plans
    if i >= len(choices) or k >= choices[i].count:
        raise ValueError("Plan or path out of range")
    r = choices[i]
    return {
        "values": {key: str(getattr(result, key).value) for key in POLICIES},
        "premium": str(result.premium), "lift": str(result.lift),
        "plans": [dict(n=s.n, J=s.J, D=s.D, S=s.S, count=s.count) for s in choices],
        "cuts": r.cuts(k), "release": r.D + p.validation(r.n) + p.d * r.J,
        "calendar": [asdict(span) for span in schedule(p, r, k)],
    }


def application(env, start_response):
    method, url = env["REQUEST_METHOD"], env["PATH_INFO"]
    status, mime, payload = "200 OK", "application/json", None
    try:
        if method in ("GET", "HEAD") and url in ASSETS:
            name, mime = ASSETS[url]
            path = ROOT / "web" / name
            if url == "/README.md":
                path = ROOT / name
            payload = path.read_bytes()
        elif method == "POST" and url == "/api/solve":
            if env.get("CONTENT_TYPE", "").split(";")[0] != "application/json":
                raise ValueError("Expected application/json")
            size = int(env.get("CONTENT_LENGTH") or "0")
            if not 1 <= size <= 2048:
                raise ValueError("Expected a JSON request of up to 2048 bytes")
            payload = present(json.loads(env["wsgi.input"].read(size)))
        elif method == "GET" and url == "/health":
            payload = {"status": "ok"}
        else:
            status, payload = "404 Not Found", {"error": "Unknown resource"}
    except (ValueError, RecursionError) as exc:
        status, payload = "400 Bad Request", {"error": str(exc)}
    if not isinstance(payload, bytes):
        payload = json.dumps(payload, allow_nan=False).encode()
    start_response(status, [("Content-Type", mime + "; charset=utf-8"),
                            ("Content-Length", str(len(payload))),
                            ("Cache-Control", "no-store"),
                            ("X-Content-Type-Options", "nosniff"),
                            ("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                             "object-src 'none'; base-uri 'none'; form-action 'none'")])
    return [b"" if method == "HEAD" else payload]


if __name__ == "__main__":
    from waitress import serve
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=7860, type=int)
    args = parser.parse_args()
    print(f"Simulator on http://{args.host}:{args.port}", flush=True)
    serve(application, host=args.host, port=args.port, threads=2,
          max_request_body_size=8192, channel_timeout=30)
