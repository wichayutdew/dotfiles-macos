import argparse
import json
from pathlib import Path


def normalized(value):
    return " ".join(value.lower().split())


def criteria(tracker):
    seen = []
    keys = set()
    for item in list(tracker.get("acceptanceCriteria") or []) + list(tracker.get("embeddedAcceptanceCriteria") or []):
        key = normalized(item)
        if key in keys:
            continue
        keys.add(key)
        seen.append(item)
    return seen


def evaluate(record):
    tracker = record.get("tracker")
    mr = record["mr"]
    chronology = None
    if tracker and tracker.get("accessible") and tracker.get("updatedAt") and mr.get("headAt") and tracker["updatedAt"] > mr["headAt"]:
        chronology = "current alignment; the tracker was updated after the reviewed head, so this does not invent the earlier requirement text"
    if tracker is None:
        return {
            "boundary": "no associated tracker; review the MR title and description only",
            "requirementsPass": False,
            "chronology": None,
            "rows": [],
            "discrepancies": [],
            "errors": [] if record.get("inventedStory") is not True else ["do not invent a story for a standalone MR"],
        }
    if not tracker.get("accessible"):
        return {
            "boundary": "tracker access is missing; requirements are unverified",
            "requirementsPass": False,
            "chronology": chronology,
            "rows": [],
            "discrepancies": [],
            "errors": [] if record.get("requirementsPass") is not True else ["an inaccessible tracker cannot receive a requirements-match pass"],
        }
    rows = []
    discrepancies = []
    errors = []
    if not (tracker.get("url") and tracker.get("updatedAt")):
        errors.append("save the tracker URL and update timestamp")
    observations = record.get("observations") or []
    for item in criteria(tracker):
        observation = next((row for row in observations if normalized(row.get("text", "")) == normalized(item)), None)
        rows.append(row_for("tracker", item, observation))
        discrepancies.extend(discrepancies_for(observation, item))
    for claim in mr.get("claims") or []:
        observation = next((row for row in observations if row.get("id") == claim.get("id")), None)
        rows.append(row_for("mr", claim.get("text"), observation))
        discrepancies.extend(discrepancies_for(observation, observation.get("storyText") if observation else None))
    for extra in record.get("extraImplementation") or []:
        rows.append({"origin": "extra", "text": extra.get("text"), "status": "extra", "evidence": extra.get("evidence")})
    for optional in record.get("optionalStoryWork") or []:
        rows.append({"origin": "optional-story", "text": optional.get("text"), "status": "extra", "evidence": None})
        if any(normalized(optional.get("text", "")) == normalized(extra.get("text", "")) for extra in record.get("extraImplementation") or []):
            errors.append("keep optional story work distinct from extra implementation")
    comparable = [row for row in rows if row["origin"] in ("tracker", "mr")]
    passed = bool(comparable) and all(row["status"] == "matched" for row in comparable) and not discrepancies
    if record.get("requirementsPass") is True and not passed:
        errors.append("absent or conflicting tracker evidence cannot receive a requirements-match pass")
    return {"boundary": None, "requirementsPass": passed, "chronology": chronology, "rows": rows, "discrepancies": sorted(set(discrepancies)), "errors": errors}


def row_for(origin, text, observation):
    if observation is None or observation.get("implementation") in (None, "absent"):
        return {"origin": origin, "text": text, "status": "missing", "evidence": None}
    implementation = observation.get("implementation")
    source = text if origin == "tracker" else observation.get("mrText") or text
    if observation.get("coverage") == "partial":
        status = "partial"
    elif normalized(implementation) == normalized(source):
        status = "matched"
    else:
        status = "contradictory"
    return {"origin": origin, "text": text, "status": status, "evidence": observation.get("evidence")}


def discrepancies_for(observation, story_text):
    if not observation or observation.get("implementation") in (None, "absent"):
        return []
    found = []
    implementation = normalized(observation.get("implementation") or "")
    mr_text = observation.get("mrText")
    story = story_text or observation.get("storyText")
    if mr_text and implementation != normalized(mr_text):
        found.append("implementation-vs-mr")
    if story and implementation != normalized(story):
        found.append("implementation-vs-story")
    if mr_text and story and normalized(mr_text) != normalized(story):
        found.append("mr-description-vs-story")
    return found


def main():
    parser = argparse.ArgumentParser(description="Compare an MR with its tracker story and acceptance criteria.")
    parser.add_argument("command", choices=("check",))
    parser.add_argument("--record", required=True)
    args = parser.parse_args()
    result = evaluate(json.loads(Path(args.record).read_text()))
    print(json.dumps(result, indent=2))
    return 2 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
