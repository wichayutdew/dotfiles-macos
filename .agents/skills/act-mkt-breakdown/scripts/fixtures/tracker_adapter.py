import datetime
import json
from pathlib import Path
import sys


path = Path(sys.argv[1])
state = json.loads(path.read_text()) if path.exists() else {"objects": {}, "calls": []}
request = json.load(sys.stdin)
state["calls"].append({"operation": request["operation"], "actionId": request["actionId"]})
key = request["operationKey"]
mode = state.get("mode") if state.get("modeAction", request["actionId"]) == request["actionId"] else None
response = {
    "operationKey": key,
    "requestDigest": request["requestDigest"],
    "phase": "readback",
    "evidence": {"reference": str(path.resolve()), "observedAt": datetime.datetime.now(datetime.timezone.utc).isoformat()}
}
if request["operation"] == "create":
    if key in state["objects"]:
        raise SystemExit("fixture rejected duplicate create")
    native_id = "FIXTURE-" + str(len(state["objects"]) + 1)
    state["objects"][key] = {"observed": request["expected"], "remote": {"id": native_id, "url": "https://fixture.invalid/" + native_id}}
    path.write_text(json.dumps(state))
    if mode == "fail-after-create":
        raise SystemExit(7)
    print(json.dumps({"accepted": True}))
else:
    if mode == "unknown":
        response["status"] = "unknown"
    elif mode == "reverse" and request["expected"]["kind"] == "relationship":
        response["status"] = "reverse"
        response["observed"] = {**request["expected"], "prerequisite": request["expected"]["dependent"], "dependent": request["expected"]["prerequisite"]}
    elif key in state["objects"]:
        response.update({"status": "found", **state["objects"][key]})
        if mode == "wrong-content":
            response["observed"] = {**response["observed"], "title": "A different saved title"}
    else:
        response.update({"status": "absent", "complete": True, "retrySafe": True})
    path.write_text(json.dumps(state))
    print(json.dumps(response))
