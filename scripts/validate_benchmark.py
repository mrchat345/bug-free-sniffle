#!/usr/bin/env python3
"""Validate the community result format without external dependencies."""
import argparse
import json
import math
from pathlib import Path


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["Expected a JSON object"]
    expected = {"format_version", "environment", "tasks", "synthetic"}
    if set(data) != expected:
        errors.append("Root must contain only format_version, environment, tasks, synthetic")
    if type(data.get("format_version")) is not int or data["format_version"] != 1:
        errors.append("Unsupported format_version")
    if type(data.get("synthetic")) is not bool:
        errors.append("synthetic must be a boolean")
    env = data.get("environment")
    fields = {"os", "hardware", "components", "route"}
    if not isinstance(env, dict) or set(env) != fields:
        errors.append("environment must contain os, hardware, components, route")
    elif any(v is not None and (not isinstance(v, str) or not v.strip() or len(v) > 200) for v in env.values()):
        errors.append("Environment values must be short strings or null")
    tasks = data.get("tasks")
    if not isinstance(tasks, list):
        return errors + ["tasks must be an array"]
    seen = set()
    for row in tasks:
        if not isinstance(row, dict) or set(row) != {"id", "status", "human_seconds", "machine_seconds"}:
            errors.append("Invalid task fields")
            continue
        number = row["id"]
        if type(number) is not int or not 1 <= number <= 20 or number in seen:
            errors.append("Task IDs must be unique integers from 1 to 20")
        else:
            seen.add(number)
        if row["status"] not in ("pass", "fail", "blocked", "not_run"):
            errors.append("Invalid task status")
        for key in ("human_seconds", "machine_seconds"):
            value = row[key]
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
                errors.append(key + " must be nonnegative or null")
    if seen != set(range(1, 21)):
        errors.append("Include all 20 task IDs, using not_run when appropriate")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        errors = validate(json.loads(args.file.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print("Cannot read valid JSON:", exc)
        return 1
    if errors:
        for error in errors:
            print(error)
        return 1
    print("Valid benchmark format")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
