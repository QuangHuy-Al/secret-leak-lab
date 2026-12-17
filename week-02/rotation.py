"""Mô phỏng rotation cho đúng một secret giả. Không có hệ thống đích thật."""
import os
import uuid
import boto3

sm = boto3.client("secretsmanager")

def handler(event, context):
    arn = event["SecretId"]
    token = event["ClientRequestToken"]
    step = {"create_secret":"createSecret", "set_secret":"setSecret",
            "test_secret":"testSecret", "finish_secret":"finishSecret"}.get(
                event["Step"], event["Step"])
    if arn != os.environ["DEMO_ARN"] or step not in (
        "createSecret", "setSecret", "testSecret", "finishSecret"):
        raise ValueError("Unexpected secret or step")
    meta = sm.describe_secret(SecretId=arn)
    stages = meta["VersionIdsToStages"]
    if not meta.get("RotationEnabled") or token not in stages:
        raise ValueError("Rotation disabled or unknown version")
    if "AWSCURRENT" in stages[token]:
        print("W2", step, "already current", token)
        return
    if "AWSPENDING" not in stages[token]:
        raise ValueError("Missing pending label")
    current = next(v for v, labels in stages.items() if "AWSCURRENT" in labels)

    def read(ver, label):
        return sm.get_secret_value(SecretId=arn, VersionId=ver,
                                   VersionStage=label)["SecretString"]

    old = read(current, "AWSCURRENT")
    if not old.startswith("dummy-w2-"):
        raise ValueError("Not a lab value")
    try:
        new = read(token, "AWSPENDING")
    except sm.exceptions.ResourceNotFoundException:
        if step != "createSecret":
            raise
        new = "dummy-w2-" + uuid.uuid4().hex
        sm.put_secret_value(SecretId=arn, ClientRequestToken=token,
                            SecretString=new, VersionStages=["AWSPENDING"])
    if not new.startswith("dummy-w2-") or new == old:
        raise ValueError("Invalid lab version")
    if step == "setSecret":
        # Không có CSDL hoặc tài khoản đích để thay mật khẩu trong bài mô phỏng.
        print("W2 simulated target only")
    elif step == "finishSecret":
        sm.update_secret_version_stage(SecretId=arn, VersionStage="AWSCURRENT",
            MoveToVersionId=token, RemoveFromVersionId=current)
    print("W2", step, "OK", token)
