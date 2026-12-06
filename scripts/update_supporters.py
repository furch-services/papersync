"""Write the number of Buy Me a Coffee supporters into README.md.

Only the count is published, never names or e-mail addresses.

Usage: BMC_TOKEN=... python scripts/update_supporters.py [README.md]
Exit code 0 also when nothing changed; the workflow checks `git diff`.
"""

import json
import os
import re
import sys
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path

API_URL = "https://developers.buymeacoffee.com/api/v1/supporters"
START = "<!-- supporters:start -->"
END = "<!-- supporters:end -->"
PAGE_URL = "https://buymeacoffee.com/furch.services"

Fetch = Callable[[int], dict]


def fetch_page(page: int) -> dict:
    token = os.environ["BMC_TOKEN"]
    request = urllib.request.Request(
        f"{API_URL}?page={page}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 (fixed https URL)
        return json.load(response)


def iter_supports(fetch: Fetch = fetch_page) -> Iterator[dict]:
    page = 1
    while True:
        data = fetch(page)
        yield from data.get("data") or []
        if page >= int(data.get("last_page") or 1):
            return
        page += 1


def count_supporters(supports: Iterator[dict]) -> int:
    """Distinct supporters; refunded supports don't count.

    People are told apart by e-mail address when the API provides one (kept in memory
    only), otherwise every support counts once.
    """
    seen: set[str] = set()
    anonymous = 0
    for support in supports:
        if support.get("is_refunded"):
            continue
        email = (support.get("payer_email") or support.get("supporter_email") or "").strip()
        if email:
            seen.add(email.lower())
        else:
            anonymous += 1
    return len(seen) + anonymous


def render(count: int) -> str:
    if count == 0:
        return f"Be the first to [buy me a coffee]({PAGE_URL}) ☕"
    people = "person has" if count == 1 else "people have"
    link = f"[Buy Me a Coffee]({PAGE_URL})"
    return f"☕ **{count}** {people} supported PaperSync on {link}. Thank you!"


def update_readme(text: str, count: int) -> str:
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(text):
        raise ValueError(f"Markers {START} / {END} not found in README")
    return pattern.sub(f"{START}\n{render(count)}\n{END}", text)


def main() -> None:
    readme = Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
    count = count_supporters(iter_supports())
    readme.write_text(update_readme(readme.read_text(encoding="utf-8"), count), encoding="utf-8")
    print(f"Supporters: {count}")


if __name__ == "__main__":
    main()
