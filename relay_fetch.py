import hashlib
import json
import os
import urllib.request

UA = {"User-Agent": "curl/8.5.0"}


def fetch(url, timeout):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)


def main():
    base = os.environ["BASE"].rstrip("/")
    with fetch(base + "/manifest.json", 60) as r:
        manifest = json.load(r)
    for entry in manifest["files"]:
        digest = hashlib.sha256()
        with open(entry["name"], "wb") as out:
            for chunk in entry["chunks"]:
                with fetch(base + "/" + chunk["name"], 180) as r:
                    data = r.read()
                if len(data) != chunk["size"]:
                    raise SystemExit("size mismatch: " + chunk["name"])
                if hashlib.sha256(data).hexdigest() != chunk["sha256"]:
                    raise SystemExit("hash mismatch: " + chunk["name"])
                out.write(data)
                digest.update(data)
        if digest.hexdigest() != entry["sha256"]:
            raise SystemExit("file hash mismatch: " + entry["name"])
        print(entry["name"], os.path.getsize(entry["name"]))


if __name__ == "__main__":
    main()
