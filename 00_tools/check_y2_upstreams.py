#!/usr/bin/env python3
"""Report upstream Y2/Rockbox changes without downloading or applying them."""

from __future__ import annotations

import argparse
import datetime as dt
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config/upstream-watch.json"
DEFAULT_OUTPUT = ROOT / "local-state/upstream-checks"
USER_AGENT = "SPYCEMAGIC-Y2-RBOX-upstream-check/1"


class Y2FirmwareParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_y2 = False
        self.article_depth = 0
        self.in_title = False
        self.title_parts: list[str] = []
        self.labels: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "article" and attributes.get("data-support-type") == "y-2":
            self.in_y2 = True
            self.article_depth = 1
            return
        if self.in_y2 and tag == "article":
            self.article_depth += 1
        if self.in_y2 and tag == "h3" and "sc-details__file-title" in classes:
            self.in_title = True
            self.title_parts = []

    def handle_endtag(self, tag: str) -> None:
        if self.in_y2 and tag == "h3" and self.in_title:
            label = " ".join("".join(self.title_parts).split())
            if label:
                self.labels.append(label)
            self.in_title = False
        if self.in_y2 and tag == "article":
            self.article_depth -= 1
            if self.article_depth == 0:
                self.in_y2 = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)


def fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def git_lines(url: str, *patterns: str) -> list[str]:
    command = ["git", "ls-remote", url, *patterns]
    result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=45)
    return [line for line in result.stdout.splitlines() if line.strip()]


def check_source(source: dict[str, object]) -> str:
    kind = source["kind"]
    url = str(source["url"])
    if kind == "innioasis_y2_firmware_label":
        parser = Y2FirmwareParser()
        parser.feed(fetch_text(url))
        labels = [label for label in parser.labels if label.upper().startswith("Y2")]
        if not labels:
            raise ValueError("No Y2 firmware label found on the official support page")
        return " | ".join(labels)
    if kind == "git_head":
        branch = str(source["branch"])
        lines = git_lines(url, f"refs/heads/{branch}")
        if len(lines) != 1:
            raise ValueError(f"Expected one {branch} branch result, found {len(lines)}")
        return lines[0].split()[0]
    if kind == "git_latest_final_tag":
        lines = git_lines(url, "refs/tags/v*-final")
        versions: list[tuple[tuple[int, ...], str]] = []
        for line in lines:
            ref = line.split()[1]
            match = re.fullmatch(r"refs/tags/(v(\d+(?:\.\d+)*)-final)(?:\^\{\})?", ref)
            if match:
                versions.append((tuple(int(part) for part in match.group(2).split(".")), match.group(1)))
        if not versions:
            raise ValueError("No official final Rockbox tags found")
        return max(versions)[1]
    raise ValueError(f"Unsupported upstream source kind: {kind}")


def render_markdown(report: dict[str, object]) -> str:
    lines = [
        "# Y2 Upstream Check",
        "",
        f"Checked: {report['checked_at']}",
        f"Attention required: {'yes' if report['attention_required'] else 'no'}",
        "",
        "| Source | Observed | Known | Result |",
        "| --- | --- | --- | --- |",
    ]
    for item in report["sources"]:  # type: ignore[union-attr]
        observed = str(item.get("observed") or item.get("error") or "-").replace("|", "\\|")
        known = str(item.get("known_observation") or "-").replace("|", "\\|")
        lines.append(f"| `{item['id']}` | `{observed}` | `{known}` | {item['status']} |")
    lines.extend(
        [
            "",
            "## Policy",
            "",
            "This is a report-only check. It does not download firmware, update Git refs,",
            "modify build profiles, build packages, or flash a device.",
            "",
        ]
    )
    reviews = [item for item in report["sources"] if item.get("manual_review")]  # type: ignore[union-attr]
    if reviews:
        lines.extend(["## Manual Review", ""])
        for item in reviews:
            lines.append(f"- `{item['id']}`: {item['manual_review']}")
        lines.append("")
    return "\n".join(lines)


def notify(report: dict[str, object]) -> None:
    if not report["attention_required"]:
        return
    message = "Y2 or Rockbox upstream review is required. See the local upstream report."
    subprocess.run(
        ["osascript", "-e", f'display notification "{message}" with title "Y2-RBOX upstream check"'],
        check=False,
        capture_output=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--notify", action="store_true")
    args = parser.parse_args()
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if config.get("schema_version") != 1 or not config["policy"].get("report_only"):
        raise ValueError("Upstream watch policy must remain schema 1 and report-only")

    results: list[dict[str, object]] = []
    for source in config["sources"]:
        item = {
            "id": source["id"],
            "url": source["url"],
            "known_observation": source.get("known_observation"),
            "manual_review": source.get("manual_review"),
        }
        try:
            observed = check_source(source)
            item["observed"] = observed
            item["status"] = "unchanged" if observed == source.get("known_observation") else "changed"
        except Exception as error:  # A failed source must remain visible in the combined report.
            item["status"] = "error"
            item["error"] = str(error)
        results.append(item)

    attention = any(item["status"] != "unchanged" or item.get("manual_review") for item in results)
    report = {
        "schema_version": 1,
        "checked_at": dt.datetime.now().astimezone().isoformat(),
        "report_only": True,
        "attention_required": attention,
        "sources": results,
    }
    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "latest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (output_dir / "latest.md").write_text(render_markdown(report), encoding="utf-8")
    timestamp = dt.datetime.now().astimezone().strftime("%Y%m%d-%H%M%S")
    (output_dir / f"check-{timestamp}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(render_markdown(report), end="")
    if args.notify:
        notify(report)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
