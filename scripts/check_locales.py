#!/usr/bin/env python3

import collections
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "locales"
VARIABLE = re.compile(r"\{([^{}]+)\}")
errors = []


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def parse(text, label):
    try:
        data = json.loads(text, object_pairs_hook=unique_object)
        if not isinstance(data, dict):
            raise ValueError("root must be an object")
        return data
    except (ValueError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: invalid JSON: {exc}")
        return None


def flatten(data, label, prefix=()):
    result = {}
    for key, value in data.items():
        path = (*prefix, key)
        if isinstance(value, dict):
            result.update(flatten(value, label, path))
        elif isinstance(value, str):
            result[path] = value
        else:
            errors.append(f"{label}: {'.'.join(path)} must be a string or object")
    return result


def object_paths(data, prefix=()):
    paths = set()
    for key, value in data.items():
        path = (*prefix, key)
        if isinstance(value, dict):
            paths.add(path)
            paths.update(object_paths(value, path))
    return paths


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/check_locales.py <base-commit>")
    base = sys.argv[1]
    try:
        changed = set(git("diff", "--name-only", "--no-renames", "-z", base, "HEAD").decode("utf-8").split("\0"))
        base_files = set(git("ls-tree", "-r", "--name-only", "-z", base, "--", "locales").decode("utf-8").split("\0")) - {""}
    except subprocess.CalledProcessError as exc:
        sys.exit(f"Could not inspect PR base: {exc.stderr.decode('utf-8', errors='replace')}")

    if "locales/en.json" in changed:
        errors.append("locales/en.json: the English reference must not be changed in a PR")

    if not (LOCALES / "en.json").is_file():
        print("locales/en.json: reference file is missing")
        return 1
    reference = parse((LOCALES / "en.json").read_text(encoding="utf-8-sig"), "locales/en.json")
    if reference is None:
        print("\n".join(errors))
        return 1
    ref = flatten(reference, "locales/en.json")
    current_files = {p.relative_to(ROOT).as_posix() for p in LOCALES.glob("*.json")}
    for name in sorted(changed & ((base_files | current_files) - {"locales/en.json"})):
        if not name.endswith(".json"):
            continue
        if name not in base_files or name not in current_files:
            errors.append(f"{name}: translation files cannot be added or removed in a PR")
            continue
        data = parse((ROOT / name).read_text(encoding="utf-8-sig"), name)
        if data is None:
            continue
        values = flatten(data, name)
        for key in sorted(ref.keys() - values.keys()):
            errors.append(f"{name}: missing reference key {'.'.join(key)}")
        if name not in changed:
            continue
        try:
            old = parse(git("show", f"{base}:{name}").decode("utf-8-sig"), f"base:{name}")
        except subprocess.CalledProcessError:
            errors.append(f"{name}: could not read base version")
            continue
        if old is None:
            continue
        previous = flatten(old, f"base:{name}")
        for key in sorted(object_paths(old) ^ object_paths(data)):
            errors.append(f"{name}: object structure changed: {'.'.join(key)}")
        for key in sorted(previous.keys() - values.keys() - ref.keys()):
            errors.append(f"{name}: key removed or structure changed: {'.'.join(key)}")
        for key in sorted(values.keys() - previous.keys()):
            errors.append(f"{name}: key added or structure changed: {'.'.join(key)}")
        for key in sorted(values.keys() & previous.keys()):
            if values[key] == previous[key]:
                continue
            expected = collections.Counter(VARIABLE.findall(ref.get(key, previous[key])))
            actual = collections.Counter(VARIABLE.findall(values[key]))
            if expected != actual:
                errors.append(f"{name}: {'.'.join(key)}: variables differ; expected {dict(expected)}, found {dict(actual)}")
    if errors:
        print("Translation validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Translation validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
