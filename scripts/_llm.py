#!/usr/bin/env python3
"""Optional model access for re-running the LLM stages.

The results in this repository were produced once, by five models, and are
frozen in ``data/``, ``oas/`` and ``taxonomy/``. Re-running any of those stages
will **not** reproduce them: the models are non-deterministic, and the version
of the taxonomy that this repository documents is the one those particular runs
produced. Nothing here is used by the analysis scripts in this directory, and
nothing here overwrites the shipped results.

What this module is for
-----------------------
Giving a reader the *ability* to re-run a stage with their own API access, so
they can see how the pipeline works, try a different model, or check how
sensitive a step is to the model behind it.

Configuration
-------------
Model roles live in ``config.json5`` at the repository root. It ships with empty
``endpoint`` and ``api_key`` fields; fill in your own. Nothing is read from the
environment except an optional ``ATTOM_CONFIG`` pointing at a different file.

Guard rail
----------
Nothing in this module contacts a network unless the caller explicitly passes
``allow_llm=True``. Scripts expose that as a ``--allow-llm`` flag, off by
default, and refuse to write into the repository unless ``--overwrite`` is also
given.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = Path(os.environ.get("ATTOM_CONFIG", REPO_ROOT / "config.json5"))


class LLMNotConfigured(RuntimeError):
    """Raised when a caller asks for model access without usable credentials."""


# --------------------------------------------------------------------------
# config
# --------------------------------------------------------------------------

def _strip_json5_comments(text: str) -> str:
    """Minimal JSON5 → JSON shim.

    config.json5 uses ``//`` comments, unquoted keys and trailing commas, none of
    which ``json`` accepts. Pulling in a JSON5 dependency for three cosmetic
    features is not worth it, so normalise them here. String contents are
    respected throughout, so a ``//`` or a colon inside a value survives.
    """
    # pass 1: drop // and /* */ comments, tracking string state
    stripped = []
    i = 0
    in_string = False
    quote = ""
    n = len(text)
    while i < n:
        ch = text[i]
        if in_string:
            stripped.append(ch)
            if ch == "\\" and i + 1 < n:
                stripped.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                in_string = False
            i += 1
            continue
        if ch in ('"', "'"):
            in_string = True
            quote = ch
            stripped.append('"')
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue
        stripped.append(ch)
        i += 1
    cleaned = "".join(stripped)

    # pass 2: quote unquoted keys (a bare identifier followed by a colon)
    out = []
    i = 0
    in_string = False
    while i < len(cleaned):
        ch = cleaned[i]
        if in_string:
            out.append(ch)
            if ch == "\\" and i + 1 < len(cleaned):
                out.append(cleaned[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch.isalpha() or ch in "_$":
            j = i
            while j < len(cleaned) and (cleaned[j].isalnum() or cleaned[j] in "_$"):
                j += 1
            word = cleaned[i:j]
            k = j
            while k < len(cleaned) and cleaned[k] in " \t":
                k += 1
            if k < len(cleaned) and cleaned[k] == ":":
                out.append(f'"{word}"')
            else:
                out.append(word)
            i = j
            continue
        out.append(ch)
        i += 1
    cleaned = "".join(out)

    # pass 3: strip trailing commas before } or ]
    result = []
    for idx, ch in enumerate(cleaned):
        if ch == ",":
            rest = cleaned[idx + 1:].lstrip()
            if rest[:1] in ("}", "]"):
                continue
        result.append(ch)
    return "".join(result)


def load_config(path: Path | None = None) -> dict:
    path = Path(path) if path else CONFIG_PATH
    if not path.exists():
        raise LLMNotConfigured(
            f"no configuration at {path}\n"
            "  Copy the shipped config.json5 and fill in endpoint and api_key."
        )
    raw = path.read_text(encoding="utf-8")
    try:
        return json.loads(_strip_json5_comments(raw))
    except json.JSONDecodeError as exc:
        raise LLMNotConfigured(f"{path}: not parseable as JSON5 ({exc})") from exc


def list_roles(config: dict) -> list[str]:
    """Role names configured at the root of the config."""
    clients = config.get("llm_clients") or {}
    if isinstance(clients, dict):
        return sorted(clients)
    if isinstance(clients, list):
        return [c.get("role") or f"role_{i}" for i, c in enumerate(clients)]
    return []


def _client_entry(config: dict, role: str) -> dict:
    clients = config.get("llm_clients") or {}
    if isinstance(clients, dict):
        entry = clients.get(role)
    else:
        entry = next((c for c in clients if c.get("role") == role), None)
    if entry is None:
        raise LLMNotConfigured(
            f"role {role!r} not found in config; available: {list_roles(config)}"
        )
    return entry


# --------------------------------------------------------------------------
# client
# --------------------------------------------------------------------------

class Client:
    """A thin OpenAI-compatible chat client.

    Deliberately minimal: one method, no retry framework, no streaming. The
    pipeline stages needed batching and concurrency when they ran; anyone
    re-running them can build that around this.
    """

    def __init__(self, role: str, config: dict | None = None, *, timeout: float = 120.0):
        cfg = config or load_config()
        entry = _client_entry(cfg, role)
        self.role = role
        self.model = entry.get("model_name") or entry.get("model")
        self.endpoint = entry.get("endpoint") or ""
        self.api_key = entry.get("api_key") or ""
        self.api_format = entry.get("api_format") or "openai_compatible"
        self.timeout = timeout
        if not self.model:
            raise LLMNotConfigured(f"role {role!r} has no model_name in config")
        if not self.endpoint or not self.api_key:
            missing = [f for f, v in (("endpoint", self.endpoint),
                                      ("api_key", self.api_key)) if not v]
            raise LLMNotConfigured(
                f"role {role!r}: {' and '.join(missing)} not set in config"
            )

    def __repr__(self) -> str:
        return f"Client(role={self.role!r}, model={self.model!r})"

    def chat(self, system: str, user: str, *, temperature: float = 0.0,
             max_tokens: int = 2048, retries: int = 2) -> str:
        """Send one system+user turn and return the assistant text."""
        import urllib.error
        import urllib.request

        if self.api_format != "openai_compatible":
            raise LLMNotConfigured(
                f"api_format {self.api_format!r} is not implemented here; "
                "add the request shape for it"
            )

        url = self.endpoint.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        body = json.dumps(payload).encode("utf-8")

        last: Exception | None = None
        for attempt in range(retries + 1):
            req = urllib.request.Request(
                url,
                data=body,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
            except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
                last = exc
                if attempt < retries:
                    time.sleep(2 ** attempt)
        raise RuntimeError(f"chat failed after {retries + 1} attempts: {last}")


# --------------------------------------------------------------------------
# guard
# --------------------------------------------------------------------------

def require_opt_in(allow_llm: bool) -> None:
    """Every re-run script calls this first."""
    if not allow_llm:
        raise SystemExit(
            "This script re-runs a model-dependent stage and will not reproduce\n"
            "the results shipped in this repository (models are non-deterministic).\n"
            "\n"
            "Pass --allow-llm to proceed, after filling endpoint and api_key in\n"
            "config.json5. To recompute the paper's numbers from the frozen\n"
            "results instead, use the s1..s8 analysis scripts."
        )


def describe_config() -> None:
    """Print what roles are configured and whether they are usable."""
    try:
        cfg = load_config()
    except LLMNotConfigured as exc:
        print(exc)
        return
    print(f"config: {CONFIG_PATH}")
    roles = list_roles(cfg)
    if not roles:
        print("  no llm_clients entries")
        return
    for role in roles:
        entry = _client_entry(cfg, role)
        ready = bool(entry.get("endpoint")) and bool(entry.get("api_key"))
        mark = "ready" if ready else "needs endpoint + api_key"
        print(f"  {role:<10s} {str(entry.get('model_name')):<24s} {mark}")


if __name__ == "__main__":
    describe_config()
