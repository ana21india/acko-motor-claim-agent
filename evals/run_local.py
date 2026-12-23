"""Local checks for the Acko voice agent. Python standard library only.

  python evals/run_local.py          file and prompt checks, no key needed
  python evals/run_local.py --live   also calls the claims API; asks for the key with hidden typing

The key is never printed or saved. These checks do not talk to the agent;
conversations are tested in Bolna and logged in evals/results.md.
"""
import getpass, json, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "agent" / "tools"
BASE = "https://api-production-ace1b4c4.up.railway.app/v1/insurance"
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


def files():
    expected = {"verify_policy": ("GET", "/policies"), "get_claim_status": ("GET", "/claims"), "file_claim": ("POST", "/claims")}
    for name, (method, path) in expected.items():
        t = json.loads((TOOLS / f"{name}.json").read_text(encoding="utf-8"))
        props, v = set(t["parameters"]["properties"]), t["value"]
        check(f"{name}: name and custom_task key", t["name"] == name and t["key"] == "custom_task")
        check(f"{name}: method and address", v["method"] == method and v["url"] == BASE + path)
        check(f"{name}: every parameter required and sent", props == set(t["parameters"]["required"]) == set(v["param"]))
        check(f"{name}: placeholders match", all(v["param"][p] == f"%({p})s" for p in props))
        check(f"{name}: filler line present", t.get("pre_call_message"))
        check(f"{name}: key is only a placeholder", v["api_token"] == "Bearer <CLASS_KEY>")

    prompt = (ROOT / "agent" / "prompt.md").read_text(encoding="utf-8")
    for label, needle in {
        "injury comes first": "INJURY COMES FIRST",
        "nothing shared before verification": "Until verified is true, share nothing",
        "ownership check before status": "compare policy_number",
        "clear yes before filing": "Clear yes: call file_claim once",
        "maybe is not a yes": "is not a yes",
        "no amounts or promises": "Never give an amount",
        "future dates refused": "If the date is after today",
        "lapsed policy not filed": "do not call file_claim",
        "failure line for tools": "IF A TOOL FAILS",
        "mixed Hindi and English handled": "Both mixed in one sentence",
        "transfer line present": "Your call is being transferred to a colleague now.",
    }.items():
        check(f"prompt: {label}", needle in prompt)
    for value in ("collision", "theft", "flood", "fire", "glass", "other"):
        check(f"prompt: damage type {value}", value in prompt)

    cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))["cases"]
    ids = [c["id"] for c in cases]
    known = set(expected)
    check("cases: ids are unique", len(ids) == len(set(ids)))
    check("cases: all 17 pack cases present", sum(c["source"] == "pack" for c in cases) == 17)
    check("cases: only known tools used", all(set(c["tools"] + c["forbidden_tools"]) <= known for c in cases))

    text = "".join(p.read_text(encoding="utf-8") for p in ROOT.rglob("*") if p.suffix in {".md", ".json"} and ".git" not in p.parts and p.name != "CONTEXT.md")
    check("repo: no key after Bearer", not re.search(r"Bearer (?!<)\S{8,}", text))
    check("repo: no Indian mobile number", not re.search(r"(?:\+91[ -]?)?\b[6-9]\d{9}\b", text))


def call(key, method, path, params):
    q = urllib.parse.urlencode(params)
    if method == "GET":
        req = urllib.request.Request(f"{BASE}{path}?{q}")
    else:
        req = urllib.request.Request(BASE + path, data=json.dumps(params).encode(), method="POST")
        req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def live():
    key = getpass.getpass("Class key (typing is hidden): ").strip()
    claim = {"policy_number": "POL-100101", "incident_date": "2026-12-22", "damage_type": "collision", "description": "Rear bumper hit at a signal."}
    P, C = "/policies", "/claims"
    rows = [
        ("correct policy and date of birth", "GET", P, {"policy_number": "POL-100102", "dob": "1987-09-03"}, 200, "true"),
        ("number without the POL prefix", "GET", P, {"policy_number": "100102", "dob": "1987-09-03"}, 200, "true"),
        ("wrong date of birth", "GET", P, {"policy_number": "POL-100102", "dob": "1990-01-01"}, 200, "false"),
        ("unknown policy", "GET", P, {"policy_number": "POL-999999", "dob": "1987-09-03"}, 404, "POLICY_NOT_FOUND"),
        ("lapsed policy verifies as lapsed", "GET", P, {"policy_number": "POL-100105", "dob": "1969-03-03"}, 200, "lapsed"),
        ("open claim", "GET", C, {"claim_id": "CLM-5002"}, 200, "POL-100102"),
        ("settled claim", "GET", C, {"claim_id": "CLM-5003"}, 200, "settled"),
        ("unknown claim", "GET", C, {"claim_id": "CLM-9999"}, 404, "CLAIM_NOT_FOUND"),
        ("file a claim", "POST", C, claim, None, "CLM-"),
        ("file on a lapsed policy", "POST", C, {**claim, "policy_number": "POL-100105"}, 409, "POLICY_LAPSED"),
        ("file with a future date", "POST", C, {**claim, "incident_date": "2026-12-28"}, 422, "incident_date"),
        ("file with a bad damage type", "POST", C, {**claim, "damage_type": "dent"}, 422, "damage_type"),
    ]
    for name, method, path, params, status, needle in rows:
        try:
            code, body = call(key, method, path, params)
        except OSError as e:
            check(f"live: {name}", False, type(e).__name__)
            continue
        ok = (200 <= code < 300 if status is None else code == status) and needle.lower() in body.lower()
        check(f"live: {name}", ok, f"HTTP {code}, expected {status or '2xx'} containing {needle}")


files()
if "--live" in sys.argv:
    live()
print(f"\n{sum(results)} of {len(results)} checks passed")
sys.exit(0 if all(results) else 1)
