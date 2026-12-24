"""Seal the private trading records of the day without revealing them. Python 3.8, standard library only.

    python seal.py seal   PRIVATE_DIR SEALS_DIR     PRIVATE_DIR/sources.txt lists the files to seal, one glob per line
    python seal.py check  SEALS_DIR                 checks that the public chain of seals is unbroken
    python seal.py reveal PRIVATE_DIR SEALS_DIR DAY rebuilds the records of DAY and checks them against the public seal

PRIVATE_DIR keeps a daily manifest (path, size and SHA-256 of every record), a random salt and the new bytes.
SEALS_DIR gets one public line per day: the day, SHA-256(salt + manifest) and the previous seal.
Each public file is timestamped on Bitcoin through OpenTimestamps, so its date does not depend on us.
"""
import glob
import gzip
import hashlib
import json
import os
import secrets
import shutil
import sys
import time
import urllib.request
from pathlib import Path

CALENDARS = ("https://a.pool.opentimestamps.org", "https://b.pool.opentimestamps.org", "https://a.pool.eternitywall.com")
OTS_HEADER = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94\x01\x08"  # magic, version 1, SHA-256
FIRST = "0" * 64


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest_path(private, day):
    return Path(private) / day / "manifest.json"


def days(private):
    return sorted(p.parent.name for p in Path(private).glob("20??-??-??/manifest.json"))


def collect(private, folder, day):
    """Store in folder what changed since the last seal and return the manifest."""
    private, last = Path(private), days(private)
    before = {f["path"]: f for f in json.loads(manifest_path(private, last[-1]).read_text())["files"]} if last else {}
    patterns = [x.strip() for x in (private / "sources.txt").read_text().splitlines() if x.strip() and not x.startswith("#")]
    paths = sorted({p for g in patterns for p in glob.glob(os.path.expanduser(g), recursive=True) if os.path.isfile(p)})
    if not paths:
        raise ValueError("no records found: check sources.txt")
    files = []
    for n, path in enumerate(paths):
        with open(path, "rb") as f:
            data = f.read()
        row, old = dict(path=path, size=len(data), sha256=sha(data)), before.get(path)
        if old and old["sha256"] == row["sha256"]:
            row["stored"] = "same"
        else:
            appended = old is not None and len(data) > old["size"] and sha(data[:old["size"]]) == old["sha256"]
            row["stored"], row["blob"] = "appended" if appended else "full", "%d.gz" % n
            (folder / row["blob"]).write_bytes(gzip.compress(data[old["size"]:] if appended else data))
        files.append(row)
    return dict(day=day, files=files)


def rebuild(private, day, path):
    """The exact bytes of a record as they were on that day."""
    parts = []
    for d in reversed([d for d in days(private) if d <= day]):
        row = next(f for f in json.loads(manifest_path(private, d).read_text())["files"] if f["path"] == path)
        if row["stored"] != "same":
            parts.append(gzip.decompress((Path(private) / d / row["blob"]).read_bytes()))
        if row["stored"] == "full":
            break
    return b"".join(reversed(parts))


def chain(seals):
    """[(day, seal, previous)] from the public files; raises if the chain is broken."""
    rows, previous = [], FIRST
    for f in sorted(Path(seals).glob("*.txt")):
        day, value, before = f.read_text().split()
        if day != f.stem or before != previous:
            raise ValueError("the chain is broken at " + f.stem)
        rows.append((day, value, before))
        previous = value
    return rows


def timestamp(path):
    """Write path.ots, readable by the standard OpenTimestamps client. Only the hash of the file leaves the machine."""
    digest, proofs = hashlib.sha256(Path(path).read_bytes()).digest(), []
    for url in CALENDARS:
        try:
            headers = {"Accept": "application/vnd.opentimestamps.v1", "User-Agent": "sealed-ledger"}
            proofs.append(urllib.request.urlopen(urllib.request.Request(url + "/digest", data=digest, headers=headers), timeout=20).read(10000))
        except OSError as e:
            print("calendar not available:", url, e)
    if proofs:
        Path(str(path) + ".ots").write_bytes(OTS_HEADER + digest + b"".join(b"\xff" + p for p in proofs[:-1]) + proofs[-1])
    return len(proofs)


def seal(private, seals, day=None):
    private, seals, day = Path(private), Path(seals), day or time.strftime("%Y-%m-%d", time.gmtime())
    seals.mkdir(exist_ok=True)
    rows, out = chain(seals), seals / (day + ".txt")
    if not out.exists():
        if rows and day < rows[-1][0]:
            raise ValueError("a past day cannot be sealed")
        work = private / (day + ".partial")  # becomes the real folder only when complete
        if work.exists():
            shutil.rmtree(str(work))
        work.mkdir()
        manifest, salt = json.dumps(collect(private, work, day), sort_keys=True).encode(), secrets.token_bytes(32)
        (work / "salt").write_bytes(salt)
        (work / "manifest.json").write_bytes(manifest)
        work.rename(private / day)
        out.write_bytes(("%s %s %s\n" % (day, sha(salt + manifest), rows[-1][1] if rows else FIRST)).encode())
    for f in sorted(seals.glob("*.txt")):  # also retries the days whose calendars were down
        if not Path(str(f) + ".ots").exists():
            print(f.stem, "timestamped by", timestamp(f), "calendars")


def reveal(private, seals, day):
    public = {d: s for d, s, _ in chain(seals)}[day]
    manifest = manifest_path(private, day).read_bytes()
    if sha((Path(private) / day / "salt").read_bytes() + manifest) != public:
        raise ValueError("the manifest does not match the public seal")
    files = json.loads(manifest)["files"]
    for f in files:
        if sha(rebuild(private, day, f["path"])) != f["sha256"]:
            raise ValueError("a record does not match: " + f["path"])
    return len(files)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["seal"] and len(a) == 3:
        seal(a[1], a[2])
    elif a[:1] == ["check"] and len(a) == 2:
        print(len(chain(a[1])), "seals, chain unbroken")
    elif a[:1] == ["reveal"] and len(a) == 4:
        print(reveal(a[1], a[2], a[3]), "records match the public seal of", a[3])
    else:
        sys.exit(__doc__)
