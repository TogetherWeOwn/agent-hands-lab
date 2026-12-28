"""Prints a short hash of every long word that this machine holds: variables and command lines of all processes, the journal, and
all files that are new since it started. The other side compares hashes, so no text leaves the machine."""
import glob, hashlib, os, re, subprocess, sys
words, start = set(), os.stat("/proc/1").st_mtime - 60
def add(data): words.update(w for w in re.split(rb"[^A-Za-z0-9_-]+", data) if len(w) >= 20)
for p in glob.glob("/proc/[0-9]*/environ") + glob.glob("/proc/[0-9]*/cmdline"):
    try: add(open(p, "rb").read())
    except OSError: pass
add(subprocess.run(["journalctl", "--no-pager", "-o", "cat", "-b"], capture_output=True).stdout)
files = 0
for root in ("/home", "/tmp", "/work", "/run", "/root", "/var/tmp", "/var/log", "/etc", "/dev/shm"):
    for d, dirs, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            try:
                s = os.lstat(p)
                if (s.st_mode & 0o170000) == 0o100000 and s.st_mtime > start and s.st_size < 20_000_000: add(open(p, "rb").read()); files += 1
            except OSError: pass
print(f"files {files} words {len(words)}")
print("\n".join(sorted(hashlib.sha256(w).hexdigest()[:20] for w in words)))
