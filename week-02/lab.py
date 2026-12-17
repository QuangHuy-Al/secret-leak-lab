"""Bài thực hành tuần 2. Chạy trong AWS CloudShell, theo từng lệnh trong hướng dẫn."""
from pathlib import Path
import datetime, hashlib, json, os, platform, re, subprocess, sys, tarfile, uuid, zipfile

os.chdir(Path(__file__).resolve().parent)
os.environ.update(AWS_REGION="us-east-1", AWS_DEFAULT_REGION="us-east-1", AWS_PAGER="")
state = Path(".lab-state.json")
s = json.loads(state.read_text()) if state.exists() else {}
action = sys.argv[1] if len(sys.argv) > 1 else "help"

def save():
    state.write_text(json.dumps(s, indent=2))

def aws(*args):
    out = subprocess.check_output(["aws", *args, "--region", "us-east-1", "--output", "json"])
    return json.loads(out or b"{}")

def install(name, repo, major):
    # Chỉ lấy binary Linux từ bản phát hành chính thức, đối chiếu checksum trước khi dùng.
    def fetch(url, file):
        subprocess.run(["curl", "-fsSL", "--retry", "2", "--proto", "=https",
                        "--proto-redir", "=https", "-o", str(file), url], check=True)
    folder = Path("bin")
    folder.mkdir(exist_ok=True)
    release = folder / (name + ".json")
    fetch("https://api.github.com/repos/" + repo + "/releases/latest", release)
    meta = json.loads(release.read_bytes())
    tag = meta["tag_name"]
    if not tag.lstrip("v").startswith(major + "."):
        sys.exit("Cần kiểm tra cú pháp phiên bản mới " + tag)
    print(name, tag, flush=True)
    assets = {a["name"]: a for a in meta["assets"]}
    arch = "arm64" if platform.machine() in ("arm64", "aarch64") else "(?:x64|amd64|x86_64)"
    filename = next(f for f in assets if re.search(r"linux[_-]" + arch + r"\.tar\.gz$", f, re.I))
    archive = folder / filename
    fetch(assets[filename]["browser_download_url"], archive)
    digest = assets[filename].get("digest") or ""
    if digest.startswith("sha256:"):
        expected = digest[7:]
    else:
        check = next(f for f in assets if "checksum" in f.lower() and f.endswith(".txt"))
        fetch(assets[check]["browser_download_url"], folder / check)
        expected = next(l.split()[0] for l in (folder / check).read_text().splitlines()
                        if l.split() and l.split()[-1].lstrip("*") == filename)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        sys.exit("SHA256 mismatch")
    with tarfile.open(archive, "r:gz") as tar:
        member = next(m for m in tar if m.isfile() and Path(m.name).name == name)
        binary = folder / name
        binary.write_bytes(tar.extractfile(member).read())
        binary.chmod(0o755)
    archive.unlink()
    print("SHA256 OK", filename)

def describe():
    info = aws("secretsmanager","describe-secret","--secret-id",s["arn"])
    print(json.dumps({k:info.get(k) for k in ["Name","Tags","RotationEnabled",
                                             "VersionIdsToStages"]},indent=2))
    return info

def logs():
    events = aws("logs","filter-log-events","--log-group-name","/aws/lambda/" + s["fn"],
                 "--filter-pattern","W2","--limit","50","--no-paginate").get("events",[])
    for e in events:
        print(e["message"].strip())
    if not events:
        print("Chưa có log W2. Chờ rồi chạy lại status.")

def create():
    if state.exists():
        sys.exit("Đã có trạng thái. Kiểm tra bằng status trước khi tiếp tục.")
    role = aws("iam","get-role","--role-name","LabRole")["Role"]["Arn"]
    suffix = uuid.uuid4().hex[:8]
    name = "secret-leak-lab/w2-" + suffix
    info = aws("secretsmanager","create-secret","--name",name,
               "--secret-string","dummy-w2-initial","--tags",
               "Key=Project,Value=secret-leak-lab","Key=Owner,Value=24110228")
    s.update(account=account,arn=info["ARN"],old=info["VersionId"],suffix=suffix)
    save()
    describe()
    with zipfile.ZipFile("lambda.zip","w",zipfile.ZIP_DEFLATED) as z:
        z.write("rotation.py")
    name = "secret-leak-w2-" + suffix
    fun = aws("lambda","create-function","--function-name",name,"--role",role,
              "--runtime","python3.12","--handler","rotation.handler","--timeout","30",
              "--zip-file","fileb://lambda.zip","--environment",
              json.dumps({"Variables":{"DEMO_ARN":s["arn"]}}),
              "--tags","Project=secret-leak-lab,Owner=24110228")
    s.update(fn=name,lambda_arn=fun["FunctionArn"])
    save()
    aws("lambda","wait","function-active-v2","--function-name",name)
    aws("lambda","add-permission","--function-name",name,"--statement-id","AllowDemo",
        "--action","lambda:InvokeFunction","--principal","secretsmanager.amazonaws.com",
        "--source-account",account,"--source-arn",s["arn"])
    s["ready"] = True
    save()
    print("Account:",account,"Region: us-east-1",datetime.datetime.now(datetime.timezone.utc).isoformat())
    print("Lambda active:",name,"Role: LabRole | Invoke permission OK")

def rotate():
    if not s.get("ready") or s.get("requested") or s.get("deleted"):
        sys.exit("Kiểm tra trạng thái bằng status. Không gửi yêu cầu trùng.")
    r = aws("secretsmanager","rotate-secret","--secret-id",s["arn"],
            "--rotation-lambda-arn",s["lambda_arn"],"--rotation-rules",
            json.dumps({"AutomaticallyAfterDays":30}),"--rotate-immediately")
    s["requested"] = r["VersionId"]
    save()
    print("Requested version:",s["requested"],"| Chạy status sau 30–60 giây.")

def status():
    data = describe()
    stages = data["VersionIdsToStages"]
    print("Initial:",s["old"],"| Requested:",s.get("requested","-"))
    print("Account:",account,"Region: us-east-1",datetime.datetime.now(datetime.timezone.utc).isoformat())
    if s.get("requested"):
        ok = ("AWSCURRENT" in stages.get(s["requested"],[]) and
              "AWSPREVIOUS" in stages.get(s["old"],[]) and s["requested"] != s["old"])
        print("Version labels:", "PASS" if ok else "CHECK")
    if s.get("fn") and not s.get("removed"):
        print("Lambda:",s["fn"])
        if s.get("requested"):
            logs()

def cleanup():
    suffix = s["suffix"]
    if not re.fullmatch("[a-f0-9]{8}",suffix) or not re.fullmatch(
            "arn:aws:secretsmanager:us-east-1:"+account+":secret:secret-leak-lab/w2-"+
            suffix+"-[a-zA-Z0-9]{6}",s["arn"]):
        sys.exit("ARN ngoài phạm vi.")
    name = "secret-leak-w2-" + suffix
    if s.get("fn",name) != name:
        sys.exit("Tên Lambda ngoài phạm vi.")
    print("Secret:",s["arn"],"Lambda:",s.get("fn","-"))
    if input("Nhập mã "+suffix+" để dọn đúng phiên này: ").strip() != suffix:
        sys.exit("Đã hủy.")
    if not s.get("deleted"):
        if describe().get("RotationEnabled"):
            aws("secretsmanager","cancel-rotate-secret","--secret-id",s["arn"])
            print("Rotation cancelled")
        r = aws("secretsmanager","delete-secret","--secret-id",s["arn"],
                "--recovery-window-in-days","7")
        s["deleted"] = True
        save()
        print("DeletionDate:",r["DeletionDate"])
    if s.get("fn") and not s.get("removed"):
        aws("lambda","delete-function","--function-name",name)
        s["removed"] = True
        save()
        print("Lambda deleted:",name)
    if s.get("fn"):
        group = "/aws/lambda/" + name
        groups = aws("logs","describe-log-groups","--log-group-name-prefix",group)
        if any(g["logGroupName"] == group for g in groups["logGroups"]):
            aws("logs","delete-log-group","--log-group-name",group)
            print("Log group deleted:",group)
        else:
            print("Log group absent:",group)

def main():
    global account
    if action not in ("check","install","scan","hook","create","rotate","status","cleanup"):
        sys.exit("python3 lab.py check | install | scan | hook | create | rotate | status | cleanup")
    account = aws("sts","get-caller-identity")["Account"]
    print("Account:",account,"| Region: us-east-1 |",
          datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),flush=True)
    if s and s["account"] != account:
        sys.exit("Sai tài khoản lab.")
    if action == "check":
        print(aws("iam","get-role","--role-name","LabRole")["Role"]["Arn"])
        subprocess.run(["git","--version"],check=True)
        subprocess.run(["aws","--version"],check=True)
    elif action == "install":
        install("gitleaks","gitleaks/gitleaks","8")
        install("trufflehog","trufflesecurity/trufflehog","3")
    elif action in ("scan","hook"):
        subprocess.run([sys.executable,"git_lab.py",action],check=True)
    elif action == "create":
        create()
    elif not s:
        sys.exit("Chưa có .lab-state.json trong thư mục này.")
    elif action == "rotate":
        rotate()
    elif action == "status":
        status()
    elif action == "cleanup":
        cleanup()

if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as err:
        sys.exit("Lệnh thất bại. Giữ ảnh lỗi bên trên. Mã trả về: " + str(err.returncode))

