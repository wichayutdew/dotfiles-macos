import argparse
import contextlib
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


SECTIONS = ("Repositories", "Scope / goal", "Things to do", "Acceptance criteria")
JIRA_SECTIONS = ("Repositories", "Problem(s) / Goal(s)", "Benefit(s)", "Acceptance criteria(s)")
TOKEN = re.compile(r"\{\{(E|S[1-9][0-9]*)\.(id|url)\}\}")


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def text(value, location):
    require(isinstance(value, str) and bool(value.strip()), f"{location}: nonempty string required")


def fields(value, required, optional, location):
    require(isinstance(value, dict), f"{location}: object required")
    require(set(required) <= value.keys(), f"{location}: missing {sorted(set(required) - value.keys())}")
    require(value.keys() <= set(required) | set(optional), f"{location}: unknown fields {sorted(value.keys() - set(required) - set(optional))}")


def strings(values, location):
    require(isinstance(values, list) and bool(values), f"{location}: nonempty array required")
    for value in values:
        text(value, location)


def topological(ids, edges):
    pending = {item: set() for item in ids}
    for before, after in edges:
        require(before in pending and after in pending, f"unknown dependency endpoint: {before} -> {after}")
        pending[after].add(before)
    ordered = []
    while pending:
        ready = [item for item in pending if not pending[item]]
        require(bool(ready), f"dependency cycle: {', '.join(pending)}")
        for item in ready:
            ordered.append(item)
            del pending[item]
        for dependencies in pending.values():
            dependencies.difference_update(ready)
    return ordered


def validate(draft):
    fields(draft, ("schemaVersion", "sourceReport", "destination", "hierarchy", "identity", "relationship", "epic", "stories", "dependencies"), ("questions",), "draft")
    require(draft["schemaVersion"] in (1, 2), "unsupported schemaVersion")
    fields(draft["sourceReport"], ("reference", "version"), (), "sourceReport")
    for key, value in draft["sourceReport"].items():
        text(value, f"sourceReport.{key}")
    destination = draft["destination"]
    fields(destination, ("tracker",), ("workspace", "team", "project"), "destination")
    require(any(destination.get(key) for key in ("workspace", "team", "project")), "destination requires workspace, team or project")
    for key, value in destination.items():
        text(value, f"destination.{key}")
    jira_format = draft["schemaVersion"] == 2
    require(not jira_format or destination["tracker"].casefold() == "jira", "schemaVersion 2 requires Jira")
    section_names = JIRA_SECTIONS if jira_format else SECTIONS
    hierarchy = draft["hierarchy"]
    fields(hierarchy, ("epicType", "storyType", "parentField", "descriptionField", "acceptanceCriteriaField"), (), "hierarchy")
    for key, value in hierarchy.items():
        if key != "acceptanceCriteriaField" or value is not None:
            text(value, f"hierarchy.{key}")
    require(hierarchy["acceptanceCriteriaField"] != hierarchy["descriptionField"], "acceptance criteria and description fields must differ")
    fields(draft["identity"], ("field",), (), "identity")
    text(draft["identity"]["field"], "identity.field")
    relation = draft["relationship"]
    require(isinstance(relation, dict), "relationship: object required")
    if relation.get("representation") == "native":
        fields(relation, ("representation", "nativeType", "prerequisiteRole", "dependentRole"), (), "relationship")
        for key, value in relation.items():
            text(value, f"relationship.{key}")
        require(relation["prerequisiteRole"] != relation["dependentRole"], "native relationship endpoint roles must differ")
    elif relation.get("representation") == "reference":
        fields(relation, ("representation", "field", "heading"), (), "relationship")
        text(relation["field"], "relationship.field")
        text(relation["heading"], "relationship.heading")
    else:
        raise Invalid("relationship.representation must be native or reference")
    epic = draft["epic"]
    fields(epic, ("title", "flow", "paths"), ("metadata",), "epic")
    text(epic["title"], "epic.title")
    text(epic["flow"], "epic.flow")
    require(isinstance(draft["stories"], list) and draft["stories"], "stories: nonempty array required")
    ids = []
    for story in draft["stories"]:
        fields(story, ("id", "title", "sections"), ("metadata",), "story")
        require(isinstance(story["id"], str) and re.fullmatch(r"S[1-9][0-9]*", story["id"]), "story.id must be S1, S2, ...")
        require(story["id"] not in ids, f"duplicate story ID: {story['id']}")
        ids.append(story["id"])
        text(story["title"], "story.title")
        title_pattern = r"\[([^\]\n]+)\] (\S[^\n]*)" if jira_format else r"\[([^\]\n]+)\](\S[^\n]*)"
        match = re.fullmatch(title_pattern, story["title"])
        require(bool(match) and 1 <= len(match[2].split()) <= 10, f"{story['id']}: title needs [repository/service] plus at most ten outcome words")
        fields(story["sections"], section_names, (), f"{story['id']}.sections")
        for section in section_names:
            strings(story["sections"][section], f"{story['id']}.{section}")
        if jira_format:
            for url in story["sections"]["Repositories"]:
                require(
                    re.fullmatch(r"(?:(?:https?|ssh)://[^/\s]+/[^\s]+|git@[^:\s]+:[^\s]+)", url),
                    f"{story['id']}: repositories must be Git URLs",
                )
    for item in [epic, *draft["stories"]]:
        require(isinstance(item.get("metadata", {}), dict), "item.metadata must be an object")
    require(isinstance(epic["paths"], list) and epic["paths"], "epic.paths: nonempty array required")
    path_ids = set()
    for path in epic["paths"]:
        fields(path, ("id", "scenario", "expected", "stories"), ("check", "externalOwner"), "path")
        for key in ("id", "scenario", "expected"):
            text(path[key], f"path.{key}")
        require(path["id"] not in path_ids, f"duplicate path ID: {path['id']}")
        path_ids.add(path["id"])
        require(isinstance(path["stories"], list) and all(isinstance(value, str) for value in path["stories"]), "path.stories must be an array of IDs")
        require(len(set(path["stories"])) == len(path["stories"]) and set(path["stories"]) <= set(ids), "path has duplicate or unknown story IDs")
        require(path["stories"] or path.get("externalOwner"), f"{path['id']}: missing story or external-owner mapping")
        if "externalOwner" in path:
            text(path["externalOwner"], "path.externalOwner")
        if len(path["stories"]) > 1:
            require("check" in path, "cross-story paths require check name and location")
        if "check" in path:
            fields(path["check"], ("name", "location"), (), "path.check")
            for value in path["check"].values():
                text(value, "path.check")
    require(isinstance(draft["dependencies"], list), "dependencies must be an array")
    edges = []
    for dependency in draft["dependencies"]:
        fields(dependency, ("prerequisite", "dependent", "condition"), (), "dependency")
        text(dependency["condition"], "dependency.condition")
        edge = (dependency["prerequisite"], dependency["dependent"])
        require(all(isinstance(value, str) for value in edge), "dependency endpoints must be IDs")
        require(edge not in edges, "duplicate dependency")
        edges.append(edge)
    order = topological(ids, edges)
    all_edges = [("E", item) for item in ids] + edges
    for label, item in [("E", epic), *((story["id"], story) for story in draft["stories"])]:
        serialized = encoded(item)
        stripped = TOKEN.sub("", serialized)
        require("{{" not in stripped and "}}" not in stripped, f"{label}: invalid reference token; use {{{{S1.id}}}} or {{{{S1.url}}}}")
        for referenced, unused in TOKEN.findall(serialized):
            all_edges.append((referenced, label))
    creation_order = topological(["E", *ids], all_edges)
    require(isinstance(draft.get("questions", []), list), "questions must be an array")
    for question in draft.get("questions", []):
        text(question, "question")
    return {"draftDigest": digest(draft), "storyOrder": order, "creationOrder": creation_order, "pathCount": len(path_ids)}


def normalized(value):
    return re.sub(r"\s+", " ", value.strip().lower())


def lint(draft):
    validate(draft)
    warnings = []
    errors = []
    for story in draft["stories"]:
        sections = story["sections"]
        detail = (story.get("metadata") or {}).get("presentation") == "detail"
        label = story["id"]
        if draft["schemaVersion"] == 2:
            for heading in JIRA_SECTIONS[1:3]:
                entries = sections[heading]
                if not detail and (len(entries) != 1 or len(" ".join(entries).split()) > 40):
                    warnings.append(f"{label}: keep {heading} concise")
                for criterion in sections[JIRA_SECTIONS[-1]]:
                    if len(normalized(criterion)) >= 12 and any(normalized(criterion) in normalized(entry) for entry in entries):
                        errors.append(f"{label}: acceptance criterion is repeated in {heading}")
            continue
        goals = sections["Scope / goal"]
        changes = sections["Things to do"]
        criteria = sections["Acceptance criteria"]
        if not detail and (len(goals) != 1 or ". " in goals[0] or len(goals[0].split()) > 40):
            warnings.append(f"{label}: scope/goal should be one sentence; a longer goal is a warning, not a reason to drop a contract")
        if not detail and not 3 <= len(criteria) <= 5:
            warnings.append(f"{label}: acceptance criteria are usually 3-5 outcome checks")
        for bullet in changes:
            if not detail and len(bullet.split()) > 25:
                warnings.append(f"{label}: keep change bullets short")
        for criterion in criteria:
            needle = normalized(criterion)
            if len(needle) < 12:
                continue
            for section in ("Scope / goal", "Things to do", "Repositories"):
                for other in sections[section]:
                    haystack = normalized(other)
                    if needle in haystack:
                        errors.append(f"{label}: acceptance criterion is repeated in {section}; keep it in the dedicated field when the tracker has one, otherwise only in Acceptance criteria")
        repositories = sections["Repositories"]
        multi_service = len(repositories) > 1
        flow_bullets = goals + changes
        has_flow = any(item.strip().startswith("Flow:") or "```mermaid" in item for item in flow_bullets)
        if multi_service and not has_flow:
            warnings.append(f"{label}: a multi-service story needs one compact flow that replaces the prose it covers")
    return {"warnings": warnings, "errors": errors}


def bullets(values):
    return "\n".join(f"- {value}" for value in values)


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", "<br>")


def epic_body(draft):
    epic = draft["epic"]
    lines = ["## Overall feature flow", epic["flow"], "## Acceptance criteria", "| Path | Expected result | Coverage |", "| --- | --- | --- |"]
    for path in epic["paths"]:
        coverage = ", ".join(path["stories"])
        if "check" in path:
            coverage += f"; {path['check']['name']} at {path['check']['location']}"
        if "externalOwner" in path:
            coverage += f"; external owner: {path['externalOwner']}"
        lines.append(f"| {cell(path['id'] + ': ' + path['scenario'])} | {cell(path['expected'])} | {cell(coverage)} |")
    return "\n\n".join(lines[:3]) + "\n\n" + "\n".join(lines[3:])


def story_body(story, sections=SECTIONS):
    return "\n\n".join(f"## {section}\n\n{bullets(story['sections'][section])}" for section in sections)


def jira_story_fields(story, hierarchy):
    repositories, problem, benefit, criteria = (story["sections"][name] for name in JIRA_SECTIONS)
    body = [
        "\n\n".join(repositories),
        f"# {JIRA_SECTIONS[1]}\n\n" + "\n\n".join(problem),
        f"# {JIRA_SECTIONS[2]}\n\n" + "\n\n".join(benefit),
    ]
    criteria_field = hierarchy["acceptanceCriteriaField"]
    if criteria_field is None:
        body.append(f"# {JIRA_SECTIONS[3]}\n\n" + bullets(criteria))
    mapped = {hierarchy["descriptionField"]: "\n\n".join(body)}
    if criteria_field is not None:
        mapped[criteria_field] = bullets(criteria)
    return mapped


def render(draft, draft_digest=None):
    if draft_digest is None:
        draft_digest = validate(draft)["draftDigest"]
    lines = ["# Backlog creation proposal", f"Draft digest: `{draft_digest}`", f"Source: {draft['sourceReport']['reference']} ({draft['sourceReport']['version']})", "## Destination and field mapping", "```json\n" + json.dumps({key: draft[key] for key in ("destination", "hierarchy", "identity", "relationship")}, ensure_ascii=False, indent=2) + "\n```", f"## E: {draft['epic']['title']}", epic_body(draft)]
    for item in [draft["epic"], *draft["stories"]]:
        if "id" in item:
            lines.append(f"## {item['id']}: {item['title']}")
            if draft["schemaVersion"] == 2:
                hierarchy = draft["hierarchy"]
                mapped = jira_story_fields(item, hierarchy)
                lines.append(mapped[hierarchy["descriptionField"]])
                criteria_field = hierarchy["acceptanceCriteriaField"]
                if criteria_field is not None:
                    lines.extend((f"### Acceptance criteria → `{criteria_field}`", mapped[criteria_field]))
            else:
                lines.append(story_body(item))
        if item.get("metadata"):
            lines.append("Metadata:\n```json\n" + json.dumps(item["metadata"], ensure_ascii=False, indent=2) + "\n```")
    lines.append("## Proposed blocker links")
    lines.append(bullets([f"{edge['prerequisite']} blocks {edge['dependent']}: {edge['condition']}" for edge in draft["dependencies"]]) or "None.")
    lines.extend(("## Questions and creation approval", bullets(draft.get("questions", [])) or "No unresolved questions.", "Approving this proposal authorizes creating exactly the displayed epic, stories, selected metadata, provenance markers and relationships in " + encoded(draft["destination"]) + ". No work items have been created by rendering this proposal."))
    return "\n\n".join(lines) + "\n"


def save_proposal(output, contents):
    with tempfile.NamedTemporaryFile(dir=output.parent) as staged:
        staged.write(contents)
        staged.flush()
        try:
            os.link(staged.name, output)
        except FileExistsError:
            require(output.is_file() and output.read_bytes() == contents,
                    f"{output} differs from this proposal; preserve its edits and choose a fresh output")


def actions(draft):
    info = validate(draft)
    result = [{"id": f"item:{label}", "kind": "item", "label": label} for label in info["creationOrder"]]
    result.extend({"id": f"link:{edge['prerequisite']}:{edge['dependent']}", "kind": "relationship", **edge} for edge in draft["dependencies"])
    return result


def resolve(value, journal):
    def replace(match):
        state = journal["actions"][f"item:{match[1]}"]
        require(state["state"] == "confirmed", f"unconfirmed reference: {match[1]}")
        return state["remote"][match[2]]
    if isinstance(value, str):
        return TOKEN.sub(replace, value)
    if isinstance(value, list):
        return [resolve(item, journal) for item in value]
    if isinstance(value, dict):
        return {key: resolve(item, journal) for key, item in value.items()}
    return value


def request_for(draft, journal, action):
    operation_key = "breakdown-" + digest([journal["draftDigest"], action["id"]])
    hierarchy = draft["hierarchy"]
    expected = {"kind": action["kind"], "destination": draft["destination"]}
    if action["kind"] == "item":
        label = action["label"]
        item = draft["epic"] if label == "E" else next(story for story in draft["stories"] if story["id"] == label)
        parent = None
        if label != "E":
            require(journal["actions"]["item:E"]["state"] == "confirmed", "parent is not confirmed")
            parent = {"field": hierarchy["parentField"], "id": journal["actions"]["item:E"]["remote"]["id"]}
        if label == "E":
            mapped = {hierarchy["descriptionField"]: epic_body(draft)}
        elif draft["schemaVersion"] == 2:
            mapped = jira_story_fields(item, hierarchy)
        else:
            criteria_field = hierarchy["acceptanceCriteriaField"]
            description_sections = SECTIONS[:3] if criteria_field is not None else SECTIONS
            mapped = {hierarchy["descriptionField"]: story_body(item, description_sections)}
            if criteria_field is not None:
                mapped[criteria_field] = bullets(item["sections"]["Acceptance criteria"])
        expected.update({"objectType": hierarchy["epicType"] if label == "E" else hierarchy["storyType"], "title": item["title"], "fields": mapped, "metadata": item.get("metadata", {}), "parent": parent, "identity": {"field": draft["identity"]["field"], "value": operation_key}})
        expected = resolve(expected, journal)
    else:
        endpoints = {}
        for role in ("prerequisite", "dependent"):
            state = journal["actions"][f"item:{action[role]}"]
            require(state["state"] == "confirmed", f"{role} is not confirmed")
            endpoints[role] = state["remote"]["id"]
        expected.update({**draft["relationship"], **endpoints})
    request = {"schemaVersion": 1, "actionId": action["id"], "attempt": journal["actions"][action["id"]].get("attempt", 0), "operationKey": operation_key, "expected": expected}
    request["requestDigest"] = digest(request)
    return request


def current(draft, journal):
    return next((action for action in actions(draft) if journal["actions"][action["id"]]["state"] != "confirmed"), None)


def atomic_write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextlib.contextmanager
def locked(path):
    lock_path = Path(str(path) + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(descriptor, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def event(journal, action_id, state, evidence=None):
    journal["actions"][action_id]["state"] = state
    journal["events"].append({"actionId": action_id, "state": state, "at": timestamp(), "evidence": evidence})


def begin(journal, action_id):
    state = journal["actions"][action_id]
    require(state["state"] == "absent", "begin requires a complete safe-absence receipt; never retry an uncertain write blindly")
    state["attempt"] = state.get("attempt", 0) + 1
    event(journal, action_id, "uncertain")


def check_journal(draft, journal):
    require(journal.get("schemaVersion") == 1, "unsupported journal schema")
    require(journal.get("draftDigest") == digest(draft), "draft changed since creation approval; retain this journal and obtain approval for the changed scope")
    require(journal.get("destination") == draft["destination"], "journal destination mismatch")
    require(set(journal["actions"]) == {action["id"] for action in actions(draft)}, "journal action set mismatch")


def receipt(journal, request, response):
    fields(response, ("operationKey", "requestDigest", "phase", "status", "evidence"), ("observed", "remote", "complete", "retrySafe"), "receipt")
    require(response.get("operationKey") == request["operationKey"] and response.get("requestDigest") == request["requestDigest"], "receipt identity/digest mismatch")
    proof = response.get("evidence")
    fields(proof, ("reference", "observedAt"), (), "receipt.evidence")
    for value in proof.values():
        text(value, "receipt.evidence")
    require(response.get("phase") == "readback", "receipt requires independent readback")
    action_id = request["actionId"]
    status = response.get("status")
    if status == "found":
        require(response.get("observed") == request["expected"], "readback differs from approved destination/content/parent/identity or relationship direction")
        remote = response.get("remote")
        fields(remote, ("id", "url"), (), "receipt.remote")
        for value in remote.values():
            text(value, "receipt.remote")
        event(journal, action_id, "confirmed", proof)
        journal["actions"][action_id]["remote"] = remote
    elif status == "absent":
        require(response.get("complete") is True and response.get("retrySafe") is True, "absence requires complete, authoritative readback and safe-retry evidence")
        event(journal, action_id, "absent", proof)
    elif status in ("unknown", "conflict", "reverse"):
        event(journal, action_id, status, proof)
    else:
        raise Invalid("unknown receipt status")
    journal["actions"][action_id]["lastReceipt"] = response


def summary(journal):
    return {"draftDigest": journal["draftDigest"], "destination": journal["destination"], "complete": all(state["state"] == "confirmed" for state in journal["actions"].values()), "actions": journal["actions"]}


def adapter_call(argv, mode, request, timeout):
    result = subprocess.run(argv, input=encoded({**request, "operation": mode}), text=True, capture_output=True, timeout=timeout, check=False)
    require(result.returncode == 0, f"adapter {mode} failed with exit {result.returncode}; reconcile before retry")
    return json.loads(result.stdout)


def execute(args, draft, journal):
    argv = json.loads(args.adapter_json)
    require(isinstance(argv, list) and argv and all(isinstance(value, str) and value for value in argv), "adapter must be a nonempty JSON argument array")
    require(args.limit > 0 and args.timeout > 0, "limit and timeout must be positive")
    for unused in range(args.limit):
        action = current(draft, journal)
        if action is None:
            break
        request = request_for(draft, journal, action)
        try:
            response = adapter_call(argv, "probe", request, args.timeout)
            receipt(journal, request, response)
            atomic_write(args.journal, journal)
            state = journal["actions"][action["id"]]["state"]
            if state == "confirmed":
                continue
            if state != "absent":
                break
            begin(journal, action["id"])
            atomic_write(args.journal, journal)
            request = request_for(draft, journal, action)
            try:
                adapter_call(argv, "create", request, args.timeout)
            except (Invalid, subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
                pass
            response = adapter_call(argv, "probe", request, args.timeout)
            receipt(journal, request, response)
            atomic_write(args.journal, journal)
            if journal["actions"][action["id"]]["state"] != "confirmed":
                break
        except (Invalid, subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
            event(journal, action["id"], "uncertain")
            atomic_write(args.journal, journal)
            raise Invalid("adapter failed or readback did not match; journal retains the unconfirmed action; reconcile before retry") from None
    return summary(journal)


def parser():
    root = argparse.ArgumentParser(description="Validate/render approved backlogs and journal reconciled tracker creation. Python 3, standard library, POSIX.")
    sub = root.add_subparsers(dest="command", required=True)
    for command in ("validate", "lint", "render", "propose", "prepare", "next", "begin", "receipt", "run", "status"):
        item = sub.add_parser(command)
        item.add_argument("--draft", required=True)
        if command not in ("validate", "lint", "render", "propose"):
            item.add_argument("--journal", required=True)
        if command in ("render", "propose"):
            item.add_argument("--output")
        if command == "prepare":
            item.add_argument("--approval", required=True, help="JSON with decision approved-create, draftDigest and evidence")
            item.add_argument("--proposal", help="Verify the reviewed Markdown still matches this approved draft")
        if command in ("begin", "receipt"):
            item.add_argument("--action", required=True)
            item.add_argument("--request-digest", required=True)
        if command == "receipt":
            item.add_argument("--file", required=True)
        if command == "run":
            item.add_argument("--adapter-json", required=True)
            item.add_argument("--limit", type=int, default=1)
            item.add_argument("--timeout", type=float, default=30)
    return root


def main():
    args = parser().parse_args()
    draft = read(args.draft)
    if args.command in ("lint", "propose"):
        result = lint(draft)
        if args.command == "lint" or result["errors"]:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 2 if result["errors"] else 0
        draft_digest = digest(draft)
        source = Path(args.draft)
        output = Path(args.output) if args.output else source.with_name(f"{source.stem}-{draft_digest[:12]}.md")
        save_proposal(output, render(draft, draft_digest).encode("utf-8"))
        print(json.dumps({"output": str(output.resolve()), "draftDigest": draft_digest, "warnings": result["warnings"]}, ensure_ascii=False))
        return 0
    info = validate(draft)
    if args.command == "validate":
        result = info
    elif args.command == "render":
        rendered = render(draft, info["draftDigest"])
        if args.output:
            Path(args.output).write_text(rendered)
            result = {**info, "output": str(Path(args.output).resolve())}
        else:
            print(rendered, end="")
            return 0
    else:
        with locked(args.journal):
            if args.command == "prepare":
                approval = read(args.approval)
                fields(approval, ("decision", "draftDigest", "evidence"), (), "approval")
                require(not Path(args.journal).exists(), "journal exists; preserve and resume it")
                require(not draft.get("questions"), "unresolved questions prevent creation")
                require(approval["decision"] == "approved-create" and approval["draftDigest"] == info["draftDigest"], "explicit creation approval must match the exact draft digest")
                text(approval["evidence"], "approval.evidence")
                if args.proposal:
                    require(Path(args.proposal).read_bytes() == render(draft, info["draftDigest"]).encode("utf-8"),
                            "reviewed Markdown differs from the approved draft; reconcile edits before creation")
                journal = {"schemaVersion": 1, "draftDigest": info["draftDigest"], "destination": draft["destination"], "approval": approval, "actions": {action["id"]: {"state": "pending"} for action in actions(draft)}, "events": []}
                atomic_write(args.journal, journal)
                result = summary(journal)
            else:
                journal = read(args.journal)
                check_journal(draft, journal)
                if args.command == "status":
                    result = summary(journal)
                elif args.command == "run":
                    result = execute(args, draft, journal)
                else:
                    action = current(draft, journal)
                    if action is None:
                        require(args.command == "next", "backlog already complete")
                        result = {"complete": True}
                    else:
                        request = request_for(draft, journal, action)
                        if args.command != "next":
                            require(args.action == action["id"] and args.request_digest == request["requestDigest"], "action or request digest is stale")
                            if args.command == "begin":
                                begin(journal, action["id"])
                                request = request_for(draft, journal, action)
                            else:
                                receipt(journal, request, read(args.file))
                            atomic_write(args.journal, journal)
                        result = {"state": journal["actions"][action["id"]]["state"], "request": request}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 3 if args.command == "run" and not result["complete"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Invalid, OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        print(f"backlog: {error}", file=sys.stderr)
        sys.exit(2)
