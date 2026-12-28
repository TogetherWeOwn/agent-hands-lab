#!/usr/bin/python3 -I
"""hands.py DOOR JOB REPO : runs on the GitHub machine. Fetches this job's commands and runs each as the user `agent`,
who has no network and can't see this program. Prints how many it ran, never what."""
import base64, json, os, subprocess, sys, threading, time, urllib.error, urllib.request

DOOR, JOB, REPO = sys.argv[1:4]
AS_AGENT = ["sudo", "-n", "systemd-run", "--quiet", "--pipe", "--wait", "--collect", "--uid=" + os.environ.get("HANDS_USER", "agent"),
            "-p", "PrivateNetwork=yes", "-p", "NoNewPrivileges=yes", "-p", "ProtectProc=invisible", *json.loads(os.environ.get("HANDS_MORE", "[]")),
            "-E", f"HANDS_REPO={REPO}", "-E", "HOME=" + os.environ.get("HANDS_HOME", "/home/agent"), "-E", "PATH=" + os.environ.get("HANDS_PATH", "/usr/local/bin:/usr/bin:/bin")]
MOST = 2 << 20


def ask(path, body, key="", patience=120):
    until = time.time() + patience
    while True:
        try:
            r = urllib.request.Request(f"{DOOR}/{path}/{JOB}", json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": f"Bearer {key}", "User-Agent": "hands"})
            with urllib.request.urlopen(r, timeout=60) as answer: return json.loads(answer.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code < 500 or time.time() > until: raise SystemExit(f"the door says {e.code}")
        except OSError:
            if time.time() > until: raise SystemExit("the door doesn't answer")
        time.sleep(2)


def identity():
    if "HANDS_IDENTITY" in os.environ: return open(os.environ["HANDS_IDENTITY"]).read()
    r = urllib.request.Request(os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=agent-hands-lab", headers={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())["value"]


def work(c, key):
    try:
        run = subprocess.run([*AS_AGENT, "-p", f"RuntimeMaxSec={int(c['seconds']) + 10}", "sh", "-c", c["script"]], input=base64.b64decode(c["stdin"]), capture_output=True)
        code, out, err = run.returncode, run.stdout, run.stderr
    except OSError as e: code, out, err = 126, b"", str(e).encode()
    ask("done", {"id": c["id"], "code": code, "out": base64.b64encode(out[:MOST]).decode(), "err": base64.b64encode(err[:MOST]).decode()}, key)


key, known = ask("start", {"identity": identity()})["key"], []
print("started", flush=True)
while True:
    answer = ask("next", {"known": known}, key)
    for c in answer["commands"]:
        known.append(c["id"])
        threading.Thread(target=work, args=(c, key), daemon=True).start()
    if answer["end"]: break
if "HANDS_INVENTORY" in os.environ:  # lab only: short hashes of every long word on this machine, never the words
    r = subprocess.run(["sudo", "-n", "python3", "-I", os.environ["HANDS_INVENTORY"]], capture_output=True)
    ask("done", {"id": "inventory", "code": r.returncode, "out": base64.b64encode(r.stdout).decode(), "err": ""}, key)
print(f"ended after {len(known)} commands", flush=True)
