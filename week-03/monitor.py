"""Week 3. Run beside fresh copies of week-02/lab.py and rotation.py in CloudShell."""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import lab

aws, s = lab.aws, lab.s
STEPS = ("createSecret", "setSecret", "testSecret", "finishSecret")
REGION = "us-east-1"


def now():
    return datetime.now(timezone.utc)


def session():
    account = aws("sts", "get-caller-identity")["Account"]
    print("Account:", account, "| Region:", REGION, "|", now().isoformat(), flush=True)
    suffix = s.get("suffix", "")
    if not re.fullmatch("[a-f0-9]{8}", suffix) or s.get("account") != account:
        sys.exit("Missing or mismatched lab session.")
    fn = "secret-leak-w2-" + suffix
    prefix = f"arn:aws:secretsmanager:{REGION}:{account}:secret:secret-leak-lab/w2-{suffix}-"
    if s.get("fn") != fn or not re.fullmatch(re.escape(prefix) + "[a-zA-Z0-9]{6}", s["arn"]):
        sys.exit("Wrong lab resources.")
    if s.get("deleted") or s.get("removed"):
        sys.exit("Session already closed.")
    print("Lambda:", fn)
    return "w3-errors-" + fn


def versions():
    meta = aws("secretsmanager", "describe-secret", "--secret-id", s["arn"])
    labels = meta["VersionIdsToStages"]
    old, new = s["old"], s.get("requested")
    print("E3", meta["Name"], {t["Key"]: t["Value"] for t in meta.get("Tags", [])})
    print("Initial  ", old, labels.get(old))
    print("Requested", new, labels.get(new))
    if not (new and old != new and meta.get("RotationEnabled")
            and "AWSPREVIOUS" in labels.get(old, [])
            and "AWSCURRENT" in labels.get(new, [])):
        sys.exit("Rotation not confirmed. Check status before continuing.")
    print("Version labels: PASS")


def evidence():
    versions()
    events = aws("logs", "filter-log-events", "--log-group-name", "/aws/lambda/" + s["fn"])
    found = set()
    for event in events["events"]:
        line = event["message"].strip()
        if "W2 simulated target only" in line:
            print("W2 simulated target only")
        for step in STEPS:
            expected = f"W2 {step} OK {s['requested']}"
            if line.endswith(expected) and step not in found:
                stamp = datetime.fromtimestamp(event["timestamp"] / 1000, timezone.utc)
                print(stamp.isoformat(), expected)
                found.add(step)
    if found != set(STEPS):
        sys.exit("E4 waiting for logs: " + ", ".join(sorted(set(STEPS) - found)))
    print("E4 PASS: 4 steps, same requested version")


def alarm_info(name):
    alarms = aws("cloudwatch", "describe-alarms", "--alarm-names", name)
    return alarms["MetricAlarms"][0] if alarms["MetricAlarms"] else None


def dimension():
    return [{"Name": "FunctionName", "Value": s["fn"]}]


def check_alarm(name):
    info = alarm_info(name)
    if info and (info["Dimensions"] != dimension() or info["Namespace"] != "AWS/Lambda"
                 or info["MetricName"] != "Errors" or info.get("AlarmDescription") != s["arn"]):
        sys.exit("Alarm does not belong to this session.")
    return info


def alarm(name):
    evidence()
    if alarm_info(name):
        sys.exit("Alarm already exists. Use report.")
    aws("cloudwatch", "put-metric-alarm", "--alarm-name", name,
        "--alarm-description", s["arn"], "--namespace", "AWS/Lambda",
        "--metric-name", "Errors", "--dimensions", json.dumps(dimension()),
        "--statistic", "Sum", "--period", "60", "--evaluation-periods", "1",
        "--threshold", "1", "--comparison-operator", "GreaterThanOrEqualToThreshold",
        "--treat-missing-data", "notBreaching", "--no-actions-enabled")
    print("E5", name, "Errors Sum >= 1 / 60 s, 1 period, no actions")


def probe(name):
    if s.get("probe_time"):
        sys.exit("Probe already attempted. Use report.")
    info = check_alarm(name)
    if not info or info["StateValue"] != "OK":
        sys.exit("Wait for alarm OK. Use report.")
    evidence()
    payload = {"SecretId": s["arn"], "ClientRequestToken": s["requested"], "Step": "invalidLabStep"}
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder) / "response.json"
        os.environ["AWS_MAX_ATTEMPTS"] = "1"
        s["probe_time"] = now().isoformat()
        lab.save()
        response = aws("lambda", "invoke", "--function-name", s["fn"],
                       "--invocation-type", "RequestResponse", "--cli-binary-format", "raw-in-base64-out",
                       "--payload", json.dumps(payload), str(output))
        body = json.loads(output.read_text())
    if not (response.get("FunctionError") and isinstance(body, dict)
            and body.get("errorType") == "ValueError"
            and body.get("errorMessage") == "Unexpected secret or step"):
        sys.exit("Unexpected response. Inspect CloudWatch Logs.")
    print("E5 Expected FunctionError:", response["FunctionError"], body["errorMessage"])
    versions()


def report(name):
    versions()
    end = now()
    start = datetime.fromisoformat(s["probe_time"]) if s.get("probe_time") else end
    rows = {}
    for metric, stat in [("Invocations", "Sum"), ("Errors", "Sum"), ("Duration", "Average")]:
        data = aws("cloudwatch", "get-metric-statistics", "--namespace", "AWS/Lambda",
                   "--metric-name", metric, "--dimensions", json.dumps(dimension()),
                   "--start-time", (start - timedelta(minutes=30)).isoformat(),
                   "--end-time", end.isoformat(), "--period", "60", "--statistics", stat)
        for point in data["Datapoints"]:
            rows.setdefault(point["Timestamp"], {})[metric] = round(point[stat], 2)
    print("E5 UTC per minute | Invocations Sum | Errors Sum | Duration Avg (ms)")
    for stamp, values in sorted(rows.items()):
        print(stamp, *(values.get(m, "-") for m in ("Invocations", "Errors", "Duration")), sep=" | ")
    if not rows:
        print("No metrics yet. Retry report later.")
    info = check_alarm(name)
    if info:
        print(name, info["StateValue"], "| Probe UTC:", s.get("probe_time", "-"))
        history = aws("cloudwatch", "describe-alarm-history", "--alarm-name", name,
                      "--history-item-type", "StateUpdate")
        for event in history["AlarmHistoryItems"][:6]:
            print(event["Timestamp"], event["HistorySummary"])


def disarm(name):
    if not check_alarm(name):
        print("E6 Alarm absent:", name)
        return
    if input(f"Delete {name}? Type {s['suffix']}: ").strip() != s["suffix"]:
        sys.exit("Cancelled.")
    aws("cloudwatch", "delete-alarms", "--alarm-names", name)
    if alarm_info(name):
        sys.exit("Check alarm deletion again before cleanup.")
    print("E6 Alarm deleted:", name)


if __name__ == "__main__":
    actions = {"evidence": lambda name: evidence(), "alarm": alarm,
               "probe": probe, "report": report, "disarm": disarm}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit("python3 monitor.py evidence | alarm | report | probe | disarm")
    try:
        actions[sys.argv[1]](session())
    except subprocess.CalledProcessError:
        sys.exit("AWS CLI failed. Save the error above. Do not repeat rotate or probe.")
