#!/usr/bin/env python3
"""Read-only scanner for secrets, connection strings, external hosts, risky files
and env var usage. Never prints secret values -- only location, kind, and a
redacted hint.

Safety: only reads files inside <repo-root>. Symlinks are never followed (they
are listed as skipped), nothing is written, no network access, no subprocesses.

Usage: python3 scan_sensitive.py <repo-root> [--json]
"""
import json
import os
import re
import sys
from collections import defaultdict

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", "vendor", "target",
    ".idea", ".vscode", ".next", "coverage", "site-packages",
}
MAX_FILE_BYTES = 1_000_000
MAX_LINE_CHARS = 2_000

# Specific token formats first; the generic assignment rule runs last.
TOKEN_PATTERNS = [
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("openai-style-key", re.compile(r"\bsk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("stripe-live-key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("azure-account-key", re.compile(r"AccountKey=[A-Za-z0-9+/=]{20,}")),
]
ASSIGNMENT = re.compile(
    r"(?i)\b([A-Za-z0-9_.-]*(?:password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?key"
    r"|auth[_-]?token|bearer|private[_-]?key|client[_-]?secret|token)[A-Za-z0-9_.-]*)"
    r"[\"']?\s*[:=]\s*[\"']([^\"'\s]{4,})[\"']"
)
# Unquoted values (KEY=value, key: value) -- only in config-style files, since in
# source code an unquoted right-hand side is usually a variable, not a secret.
UNQUOTED_ASSIGNMENT = re.compile(
    r"(?i)^\s*(?:export\s+)?([A-Za-z0-9_.-]*(?:password|passwd|pwd|secret|api[_-]?key|apikey"
    r"|access[_-]?key|auth[_-]?token|private[_-]?key|client[_-]?secret|token)[A-Za-z0-9_.-]*)"
    r"\s*[:=]\s*([^\s\"'#]{4,})\s*(?:#.*)?$"
)
CONFIG_FILE = re.compile(
    r"(?i)(^\.env(\..+)?$|\.(ini|cfg|conf|properties|ya?ml|env)$|^dockerfile|\.dockerfile$)"
)
CONN_STRING = re.compile(
    r"(?i)\b((?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?|amqps?|mssql|sqlserver"
    r"|oracle|snowflake|clickhouse|kafka)://[^\s\"'<>`]+|jdbc:[a-z0-9]+:[^\s\"'<>`]+)"
)
URL = re.compile(r"\bhttps?://([A-Za-z0-9.-]+)(?::\d+)?")
ENV_PATTERNS = [
    re.compile(r"os\.getenv\(\s*[\"']([A-Za-z_][A-Za-z0-9_]*)[\"']"),
    re.compile(r"os\.environ(?:\.get)?\(\s*[\"']([A-Za-z_][A-Za-z0-9_]*)[\"']"),
    re.compile(r"os\.environ\[\s*[\"']([A-Za-z_][A-Za-z0-9_]*)[\"']\s*\]"),
    re.compile(r"process\.env\.([A-Za-z_][A-Za-z0-9_]*)"),
    re.compile(r"process\.env\[\s*[\"']([A-Za-z_][A-Za-z0-9_]*)[\"']\s*\]"),
    re.compile(r"System\.getenv\(\s*\"([A-Za-z_][A-Za-z0-9_]*)\""),
    re.compile(r"\$\{([A-Z_][A-Z0-9_]*)(?::?-[^}]*)?\}"),
]
RISKY_NAMES = re.compile(
    r"(?i)(^\.env$|^\.env\..+|\.pem$|\.key$|\.p12$|\.pfx$|\.jks$|^id_(rsa|dsa|ecdsa|ed25519)$"
    r"|credentials?\.json$|service[-_]?account.*\.json$|secrets?\.(ya?ml|json|toml)$|\.htpasswd$|\.netrc$|\.pgpass$)"
)
EXAMPLE_FILE = re.compile(r"(?i)(example|sample|template|\.dist$)")
# Test code is full of fixture hosts (a.com, 8.8.8.8); hosts are not collected
# from it. Secrets and env vars still are.
TEST_PATH = re.compile(
    r"(?i)(^|/)(tests?|__tests__|spec|fixtures?)/|(^|/)test_[^/]*$|_test\.[^/]+$|\.(test|spec)\.[^/]+$"
)
PLACEHOLDER = re.compile(
    r"(?i)^(changeme|change_me|xxx+|\*+|todo|none|null|true|false|test|dummy|fake|example"
    r"|password|secret|your[-_].*|<.*>|\$\{.*\}|\{\{.*\}\}|%\(.*\)s|\$[A-Z_]+)$"
)
IGNORED_HOSTS = {
    "localhost", "127.0.0.1", "0.0.0.0", "example.com", "example.org", "www.w3.org",
    "json-schema.org", "schemas.xmlsoap.org", "xmlns.com", "purl.org",
}


def redact(value):
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}…({len(value)} chars)"


def redact_conn(value):
    # Keep scheme/host/db (useful for docs), hide the password.
    return re.sub(r"(://[^/\s:@]+):([^/\s@]+)@", r"\1:****@", value)


def is_placeholder(value):
    return bool(PLACEHOLDER.match(value)) or value.startswith(("os.", "env.", "process.env"))


def iter_files(root, skipped):
    """Yield regular files under root. Symlinks (to files or dirs) are skipped so
    the scan can never leave the repo."""
    real_root = os.path.realpath(root)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        keep = []
        for d in sorted(dirnames):
            full = os.path.join(dirpath, d)
            if os.path.islink(full):
                skipped.append({"file": os.path.relpath(full, root), "reason": "symlink (not followed)"})
            elif d not in SKIP_DIRS:
                keep.append(d)
        dirnames[:] = keep
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or not os.path.isfile(full):
                skipped.append({"file": os.path.relpath(full, root), "reason": "symlink or special file (not read)"})
                continue
            if os.path.commonpath([real_root, os.path.realpath(full)]) != real_root:
                skipped.append({"file": os.path.relpath(full, root), "reason": "outside repo (not read)"})
                continue
            yield full


def read_text(path):
    try:
        if os.path.getsize(path) > MAX_FILE_BYTES:
            return None, "too-large"
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        return None, f"unreadable: {e.strerror}"
    if b"\x00" in data[:8192]:
        return None, "binary"
    return data.decode("utf-8", errors="replace"), None


def scan(root):
    findings = []  # dicts: category, kind, file, line, hint, placeholder
    hosts = defaultdict(list)
    env_vars = defaultdict(list)
    risky_files = []
    skipped = []

    for path in iter_files(root, skipped):
        rel = os.path.relpath(path, root)
        name = os.path.basename(path)
        if RISKY_NAMES.search(name):
            risky_files.append({"file": rel, "example": bool(EXAMPLE_FILE.search(name))})
        text, reason = read_text(path)
        if text is None:
            if reason != "binary":
                skipped.append({"file": rel, "reason": reason})
            continue
        example_file = bool(EXAMPLE_FILE.search(name))
        config_file = bool(CONFIG_FILE.search(name))
        test_file = bool(TEST_PATH.search(rel.replace(os.sep, "/")))
        for lineno, line in enumerate(text.splitlines(), 1):
            if len(line) > MAX_LINE_CHARS:
                line = line[:MAX_LINE_CHARS]
            loc = f"{rel}:{lineno}"
            matched_spans = []

            for kind, pattern in TOKEN_PATTERNS:
                for m in pattern.finditer(line):
                    matched_spans.append(m.span())
                    findings.append({"category": "secret", "kind": kind, "loc": loc,
                                     "hint": redact(m.group(0)), "placeholder": example_file})

            for m in CONN_STRING.finditer(line):
                matched_spans.append(m.span())
                value = m.group(1)
                has_creds = bool(re.search(r"://[^/\s:@]+:[^/\s@]+@", value))
                findings.append({"category": "secret" if has_creds else "connection",
                                 "kind": "connection-string-with-password" if has_creds else "connection-string",
                                 "loc": loc, "hint": redact_conn(value), "placeholder": example_file})

            for m in ASSIGNMENT.finditer(line):
                if any(s <= m.start(2) < e for s, e in matched_spans):
                    continue
                value = m.group(2)
                findings.append({"category": "secret", "kind": f"assignment:{m.group(1)}",
                                 "loc": loc, "hint": redact(value),
                                 "placeholder": example_file or is_placeholder(value)})

            if config_file:
                m = UNQUOTED_ASSIGNMENT.match(line)
                if m and not any(s <= m.start(2) < e for s, e in matched_spans):
                    value = m.group(2)
                    findings.append({"category": "secret", "kind": f"assignment:{m.group(1)}",
                                     "loc": loc, "hint": redact(value),
                                     "placeholder": example_file or is_placeholder(value)})

            for m in ([] if test_file else URL.finditer(line)):
                host = m.group(1).lower().rstrip(".")
                # Dotless names (h, x, testserver) are placeholders, not hosts.
                if ("." in host and host not in IGNORED_HOSTS
                        and not host.endswith((".example.com", ".local"))):
                    hosts[host].append(loc)

            for pattern in ENV_PATTERNS:
                for m in pattern.finditer(line):
                    env_vars[m.group(1)].append(loc)

    return {
        "root": os.path.abspath(root),
        "findings": findings,
        "hosts": {h: locs for h, locs in sorted(hosts.items())},
        "env_vars": {v: locs for v, locs in sorted(env_vars.items())},
        "risky_files": risky_files,
        "skipped": skipped,
    }


def print_markdown(r):
    def locs(items, n=3):
        more = f" (+{len(items) - n} more)" if len(items) > n else ""
        return ", ".join(items[:n]) + more

    real = [f for f in r["findings"] if f["category"] == "secret" and not f["placeholder"]]
    placeholders = [f for f in r["findings"] if f["category"] == "secret" and f["placeholder"]]
    conns = [f for f in r["findings"] if f["category"] == "connection"]

    print(f"# Sensitive scan: {r['root']}\n")
    print("Values are redacted. These are candidates — read the surrounding code to classify each one.\n")
    print(f"- Possible secrets: {len(real)}\n- Likely placeholders/examples: {len(placeholders)}"
          f"\n- Connection strings (no password): {len(conns)}\n- External hosts: {len(r['hosts'])}"
          f"\n- Env vars referenced: {len(r['env_vars'])}\n- Risky file names: {len(r['risky_files'])}\n")

    sections = [("Possible secrets", real), ("Connection strings", conns),
                ("Likely placeholders / example files", placeholders)]
    for title, items in sections:
        print(f"## {title}")
        if not items:
            print("None.\n")
            continue
        for f in items:
            print(f"- `{f['loc']}` — {f['kind']} — `{f['hint']}`")
        print()

    print("## Risky file names")
    if r["risky_files"]:
        for f in r["risky_files"]:
            print(f"- `{f['file']}`" + (" (example/template)" if f["example"] else ""))
    else:
        print("None.")
    print("\n## External hosts")
    if r["hosts"]:
        for host, l in r["hosts"].items():
            print(f"- `{host}` — {len(l)} refs: {locs(l)}")
    else:
        print("None.")
    print("\n## Env vars referenced")
    if r["env_vars"]:
        for var, l in r["env_vars"].items():
            print(f"- `{var}` — {locs(l, 2)}")
    else:
        print("None.")
    if r["skipped"]:
        print("\n## Not scanned")
        for s in r["skipped"]:
            print(f"- `{s['file']}` — {s['reason']}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not os.path.isdir(args[0]):
        sys.exit("usage: scan_sensitive.py <repo-root> [--json]")
    result = scan(args[0])
    if "--json" in sys.argv:
        json.dump(result, sys.stdout, indent=2)
    else:
        print_markdown(result)


if __name__ == "__main__":
    main()
