#!/usr/bin/env python3
"""Validate and sync EV powertrain survey metadata across JSON, CSV, and README."""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "benchmark_data.json"
CSV_PATH = ROOT / "comparison_matrix.csv"
README_PATH = ROOT / "README.md"

CSV_FIELDS = [
    "Index",
    "Repository",
    "URL",
    "Language",
    "Stars",
    "Forks",
    "License",
    "Updated",
    "Category",
    "Description",
]

REQUIRED_REPO_KEYS = {
    "full_name",
    "html_url",
    "description",
    "language",
    "stargazers_count",
    "forks_count",
    "license",
    "updated_at",
    "topics",
    "category",
}


def load_json() -> dict:
    with JSON_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_breakdowns(repos: list[dict]) -> dict[str, dict[str, int]]:
    return {
        "category_breakdown": dict(Counter(r["category"] for r in repos)),
        "language_breakdown": dict(Counter(r["language"] for r in repos)),
        "license_breakdown": dict(Counter(r["license"] for r in repos)),
    }


def validate_json(data: dict) -> list[str]:
    errors: list[str] = []
    meta = data.get("survey_metadata", {})
    repos = data.get("repositories", [])

    if meta.get("total_repositories") != len(repos):
        errors.append(
            f"total_repositories ({meta.get('total_repositories')}) != len(repositories) ({len(repos)})"
        )

    seen_names: set[str] = set()
    seen_urls: set[str] = set()
    for i, repo in enumerate(repos, 1):
        missing = REQUIRED_REPO_KEYS - set(repo.keys())
        if missing:
            errors.append(f"Repo #{i} missing keys: {sorted(missing)}")
        name = repo.get("full_name", "")
        url = repo.get("html_url", "")
        if name in seen_names:
            errors.append(f"Duplicate repository full_name: {name}")
        if url in seen_urls:
            errors.append(f"Duplicate repository html_url: {url}")
        seen_names.add(name)
        seen_urls.add(url)

    expected = compute_breakdowns(repos)
    for key, counts in expected.items():
        if meta.get(key) != counts:
            errors.append(f"survey_metadata.{key} mismatch: {meta.get(key)} != {counts}")

    return errors


def validate_csv(repos: list[dict]) -> list[str]:
    errors: list[str] = []
    if not CSV_PATH.exists():
        return [f"Missing {CSV_PATH.name}"]

    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != CSV_FIELDS:
            errors.append(f"CSV header mismatch: {reader.fieldnames} != {CSV_FIELDS}")
            return errors
        rows = list(reader)

    if len(rows) != len(repos):
        errors.append(f"CSV row count ({len(rows)}) != JSON repo count ({len(repos)})")
        return errors

    for idx, (repo, row) in enumerate(zip(repos, rows), 1):
        checks = {
            "Index": str(idx),
            "Repository": repo["full_name"],
            "URL": repo["html_url"],
            "Language": repo["language"],
            "Stars": str(repo["stargazers_count"]),
            "Forks": str(repo["forks_count"]),
            "License": repo["license"],
            "Updated": repo["updated_at"],
            "Category": repo["category"],
        }
        for col, expected_val in checks.items():
            if row[col] != expected_val:
                errors.append(f"CSV row {idx} {col}: {row[col]!r} != {expected_val!r}")
    return errors


def split_gfm_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", stripped)]


def validate_readme(repos: list[dict]) -> list[str]:
    errors: list[str] = []
    lines = README_PATH.read_text(encoding="utf-8").splitlines()

    # Verify all markdown tables have consistent column counts and no raw `||` cell splits
    in_table = False
    expected_cols = 0
    for lineno, line in enumerate(lines, 1):
        if line.lstrip().startswith("|"):
            if "||" in line:
                errors.append(f"README.md:{lineno} contains unescaped '||' inside table row")
            cols = split_gfm_row(line)
            if not in_table:
                in_table = True
                expected_cols = len(cols)
            elif len(cols) != expected_cols:
                errors.append(
                    f"README.md:{lineno} has {len(cols)} columns, expected {expected_cols}"
                )
        else:
            in_table = False
            expected_cols = 0

    # Verify Section 5 repository table entries match JSON
    entry_re = re.compile(
        r"^\|\s*(\d+)\s*\|\s*\[([^\]]+)\]\(([^)]+)\)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|"
    )
    table_entries = []
    for line in lines:
        m = entry_re.match(line)
        if m:
            table_entries.append(m.groups())

    if len(table_entries) != len(repos):
        errors.append(
            f"README Section 5 table has {len(table_entries)} rows, expected {len(repos)}"
        )
        return errors

    for idx, (repo, entry) in enumerate(zip(repos, table_entries), 1):
        row_num, name, url, lang, stars, lic, _cat = entry
        if int(row_num) != idx:
            errors.append(f"README row {idx} index is {row_num}")
        if name != repo["full_name"] or url != repo["html_url"]:
            errors.append(f"README row {idx} repo mismatch: {name} vs {repo['full_name']}")
        if int(stars) != repo["stargazers_count"]:
            errors.append(
                f"README row {idx} ({name}) stars {stars} != JSON {repo['stargazers_count']}"
            )
        if lic != repo["license"]:
            errors.append(f"README row {idx} ({name}) license {lic} != JSON {repo['license']}")
        if lang != repo["language"]:
            errors.append(f"README row {idx} ({name}) lang {lang} != JSON {repo['language']}")

    return errors


def write_csv(repos: list[dict]) -> None:
    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, lineterminator="\r\n")
        writer.writeheader()
        for idx, repo in enumerate(repos, 1):
            writer.writerow(
                {
                    "Index": idx,
                    "Repository": repo["full_name"],
                    "URL": repo["html_url"],
                    "Language": repo["language"],
                    "Stars": repo["stargazers_count"],
                    "Forks": repo["forks_count"],
                    "License": repo["license"],
                    "Updated": repo["updated_at"],
                    "Category": repo["category"],
                    "Description": repo["description"],
                }
            )


def refresh_from_github(data: dict) -> dict:
    repos = data["repositories"]
    for repo in repos:
        full_name = repo["full_name"]
        res = subprocess.run(
            ["gh", "api", f"repos/{full_name}"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            print(f"WARN: failed to fetch {full_name}: {res.stderr.strip()}", file=sys.stderr)
            continue
        info = json.loads(res.stdout)
        lic_obj = info.get("license")
        repo["stargazers_count"] = info["stargazers_count"]
        repo["forks_count"] = info["forks_count"]
        repo["language"] = info["language"] or "Unknown"
        repo["license"] = lic_obj["spdx_id"] if lic_obj else "None"
        repo["updated_at"] = (info.get("pushed_at") or info["updated_at"])[:10]
        if info.get("description"):
            repo["description"] = info["description"]
        repo["topics"] = info.get("topics", [])

    repos.sort(key=lambda r: (-r["stargazers_count"], r["full_name"].lower()))
    data["survey_metadata"]["date"] = date.today().isoformat()
    data["survey_metadata"]["total_repositories"] = len(repos)
    data["survey_metadata"].update(compute_breakdowns(repos))
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate or sync survey dataset files.")
    parser.add_argument("--sync-csv", action="store_true", help="Rewrite comparison_matrix.csv from JSON")
    parser.add_argument(
        "--refresh-github",
        action="store_true",
        help="Refresh GitHub metadata in benchmark_data.json via gh CLI and sync CSV",
    )
    args = parser.parse_args()

    data = load_json()
    if args.refresh_github:
        data = refresh_from_github(data)
        JSON_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        write_csv(data["repositories"])
        print("Refreshed benchmark_data.json and comparison_matrix.csv.")
        return 0

    if args.sync_csv:
        write_csv(data["repositories"])
        print("Synced comparison_matrix.csv from benchmark_data.json.")

    repos = data["repositories"]
    errors = validate_json(data) + validate_csv(repos) + validate_readme(repos)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: {len(repos)} repositories validated across JSON, CSV, and README.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
