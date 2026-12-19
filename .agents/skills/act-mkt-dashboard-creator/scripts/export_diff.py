import argparse
import hashlib
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"{value} is not a JSON number")


def read_export(path):
    raw = path.read_bytes()
    try:
        document = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_keys,
                              parse_int=Decimal, parse_float=Decimal, parse_constant=reject_constant)
        if not isinstance(document, (dict, list)):
            raise ValueError("expected a JSON object or array")
    except (ValueError, InvalidOperation, RecursionError) as error:
        raise ValueError(f"{path}: {error}") from error
    return document, hashlib.sha256(raw).hexdigest()


def changes(before, after, pointer=""):
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            child = pointer + "/" + key.replace("~", "~0").replace("/", "~1")
            if key not in before:
                yield "add", child
            elif key not in after:
                yield "remove", child
            else:
                yield from changes(before[key], after[key], child)
    elif isinstance(before, list) and isinstance(after, list):
        for index in range(max(len(before), len(after))):
            child = f"{pointer}/{index}"
            if index >= len(before):
                yield "add", child
            elif index >= len(after):
                yield "remove", child
            else:
                yield from changes(before[index], after[index], child)
    elif type(before) is not type(after) or before != after:
        yield "replace", pointer


def main():
    parser = argparse.ArgumentParser(description="Read a JSON export and report its byte digest and changed paths.")
    parser.add_argument("export", type=Path)
    parser.add_argument("--base", type=Path, help="Accepted JSON export to compare by key and array position.")
    parser.add_argument("--all-paths", action="store_true", help="Print all changes instead of the first 12.")
    args = parser.parse_args()
    try:
        final, digest = read_export(args.export)
        result = {"sha256": digest}
        if args.base is not None:
            base, result["baseSha256"] = read_export(args.base)
            paths = []
            count = 0
            for change in changes(base, final):
                count += 1
                if args.all_paths or count <= 12:
                    paths.append(change)
            result.update(changeCount=count, paths=paths, omitted=count - len(paths))
    except (ValueError, OSError, RecursionError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
