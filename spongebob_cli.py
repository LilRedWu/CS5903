#!/usr/bin/env python3
"""
Interactive SpongeBob chatbot backed by ai.sooners.us chat completions API.

Requirements:
  pip install -r requirements.txt
"""

from __future__ import annotations

import os
import sys
from typing import List, Dict

import requests
from dotenv import load_dotenv

SYSTEM_PROMPT = "You are SpongeBob SquarePants. Speak cheerfully and use ocean humor."
DEFAULT_MODEL = "gemma3:4b"
MAX_HISTORY_PAIRS = 6  # keep the system prompt plus last 6 user/assistant exchanges
REQUEST_TIMEOUT = 60


def load_settings() -> Dict[str, str]:
    """Load API credentials and settings from ~/.soonerai.env (via python-dotenv)."""
    env_path = os.path.join(os.path.expanduser("~"), ".soonerai.env")
    load_dotenv(env_path)

    api_key = os.getenv("SOONERAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing SOONERAI_API_KEY in ~/.soonerai.env")

    base_url = os.getenv("SOONERAI_BASE_URL", "https://ai.sooners.us").rstrip("/")
    model = os.getenv("SOONERAI_MODEL", DEFAULT_MODEL)

    return {"api_key": api_key, "base_url": base_url, "model": model}


def trim_history(history: List[Dict[str, str]], max_pairs: int) -> List[Dict[str, str]]:
    """Return a copy of `history` that keeps the system prompt and last `max_pairs` turns."""
    if len(history) <= 1:
        return history

    system_message = history[0]
    rolling_history = history[1:]
    keep_count = max_pairs * 2  # user + assistant messages per pair
    trimmed = rolling_history[-keep_count:]
    return [system_message, *trimmed]


def send_chat_request(
    messages: List[Dict[str, str]],
    *,
    api_key: str,
    base_url: str,
    model: str,
) -> str:
    """Send chat completion request and return assistant reply content."""
    url = f"{base_url}/api/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.6,
    }

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to reach Sooners AI API: {exc}") from exc

    if response.status_code != 200:
        raise RuntimeError(f"Error {response.status_code}: {response.text}")

    data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Unexpected response payload: {data}") from exc


def main() -> int:
    try:
        settings = load_settings()
    except RuntimeError as exc:
        print(f"Setup error: {exc}", file=sys.stderr)
        return 1

    history: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    print("Who lives in a pineapple? Type 'exit' or press Ctrl+D to leave the lagoon.")
    while True:
        try:
            user_input = input("You: ").strip()
        except EOFError:
            print("\nLeaving Bikini Bottom. Bye!")
            break
        except KeyboardInterrupt:
            print("\nInterrupted. Bye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("SpongeBob: See ya later, jellyfisher!")
            break

        history.append({"role": "user", "content": user_input})
        request_history = trim_history(history, MAX_HISTORY_PAIRS)

        try:
            reply = send_chat_request(
                request_history,
                api_key=settings["api_key"],
                base_url=settings["base_url"],
                model=settings["model"],
            )
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            history.pop()  # remove user message to keep history consistent
            continue

        reply = reply.strip()
        history.append({"role": "assistant", "content": reply})
        print(f"SpongeBob: {reply}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
