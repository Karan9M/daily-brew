"""Opt-in OpenAI-compatible chat completions, using only Python's standard library."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward authorization to a different origin on redirect.
        return None


class ProviderError(RuntimeError):
    pass


def configuration():
    key = os.environ.get("BREW_API_KEY", "").strip()
    model = os.environ.get("BREW_MODEL", "").strip()
    base = os.environ.get("BREW_API_BASE", "https://api.openai.com/v1").rstrip("/")
    url = urlsplit(base)
    if not key or not model:
        raise ProviderError(
            "Live runs require BREW_API_KEY and BREW_MODEL. Use --mode smoke for offline checks."
        )
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.query
        or url.fragment
    ):
        raise ProviderError(
            "BREW_API_BASE must be an HTTPS API base URL without credentials, query, or fragment."
        )
    return key, model, base


def call_llm(system, user):
    """Return answer and measured provider usage; never estimate missing live usage."""
    key, model, base = configuration()
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0,
        "max_tokens": 240,
    }
    if urlsplit(base).hostname == "api.groq.com":
        body.pop("max_tokens")
        body["max_completion_tokens"] = (
            768 if model.startswith("openai/gpt-oss-") else 240
        )
        if model in ("openai/gpt-oss-20b", "openai/gpt-oss-120b"):
            body["reasoning_effort"] = "low"
    request = Request(
        base + "/chat/completions",
        method="POST",
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "DailyBrewBenchmark/1.0",
        },
        data=json.dumps(body).encode("utf-8"),
    )
    try:
        with build_opener(NoRedirectHandler()).open(request, timeout=35) as response:
            data = json.load(response)
        choice = data["choices"][0]
        answer = choice["message"]["content"]
        usage = data["usage"]
        input_tokens, output_tokens = usage["prompt_tokens"], usage["completion_tokens"]
        if choice.get("finish_reason") == "length":
            raise ProviderError(
                "Provider answer hit the output cap. Choose a model that answers within the configured completion limit."
            )
        if (
            not isinstance(answer, str)
            or not answer.strip()
            or not all(type(n) is int and n >= 0 for n in (input_tokens, output_tokens))
        ):
            raise ValueError("missing non-empty answer or integer token counts")
        return answer, input_tokens, output_tokens
    except HTTPError as e:
        raise ProviderError(
            f"Provider returned HTTP {e.code}. Check configuration, quota, and model compatibility."
        ) from None
    except (URLError, TimeoutError, OSError) as e:
        raise ProviderError("Provider connection failed or timed out.") from e
    except (KeyError, TypeError, ValueError, IndexError) as e:
        raise ProviderError(
            "Provider response did not have usable answer text and precise token counts."
        ) from e


def smoke_provider(system, user):
    """Offline transport stand-in. No model answers, token usage, or quality claim."""
    return "[OFFLINE SMOKE] No model called.", None, None
