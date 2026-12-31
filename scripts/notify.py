"""Send trusted master/tag pipeline notifications using Telegram Bot API (MarkdownV2)."""
import json
import os
import re
import sys
import urllib.error
import urllib.request


def escape_markdown(text: str) -> str:
    return re.sub(r"([_\*\[\]()~`>#+\-=|{}.!\\])", r"\\\1", text)


def main() -> int:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("Telegram is not configured; add the two repository Actions secrets.")
        return 0
    # Bot token may occur in request URLs, so never log exception details.
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
        print("Invalid Telegram bot token format", file=sys.stderr)
        return 1
    esc = escape_markdown
    sha = os.getenv("GITHUB_SHA", "local")
    version = os.getenv("GITHUB_REF_NAME") if os.getenv("GITHUB_REF_TYPE") == "tag" else None
    version = version or f"sha-{sha[:8]}"
    repo = os.getenv("GITHUB_REPOSITORY", "local")
    url_prefix = os.getenv("GITHUB_SERVER_URL", "https://github.com")
    run_url = f"{url_prefix}/{repo}/actions/runs/{os.getenv('GITHUB_RUN_ID', '')}"
    fields = [
        "*Task Manager CI: build/checks finished*",
        f"*Status:* {esc(os.getenv('NOTIFY_STATUS', 'UNKNOWN'))}",
        f"*Project:* {esc(repo)}",
        f"*Ref:* {esc(os.getenv('GITHUB_REF_NAME', 'local'))}",
        f"*Version:* {esc(version)}",
        f"*Workflow:* {esc(run_url)}",
    ]
    data = json.dumps({
        "chat_id": chat_id,
        "text": "\n".join(fields),
        "parse_mode": "MarkdownV2",
        "disable_web_page_preview": True,
    }).encode()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.load(response)
        if not result.get("ok"):
            print("Telegram API rejected the message", file=sys.stderr)
            return 1
    except (urllib.error.URLError, TimeoutError, ValueError):
        print("Telegram notification failed; check variables and network.", file=sys.stderr)
        return 1
    print("Telegram notification sent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
