import os, sys, time, json
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from huggingface_hub import HfApi

BASE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(BASE, "downloads")
api = HfApi()
session = requests.Session()
session.headers.update({"User-Agent": "boar-census/1.0"})

def fetch_one(repo, path, size, dest_root):
    dest = os.path.join(dest_root, path)
    if size is not None and os.path.exists(dest) and os.path.getsize(dest) == size:
        return (path, "cached", size)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    url = f"https://huggingface.co/datasets/{repo}/resolve/main/{path}"
    r = session.get(url, stream=True, timeout=120)
    if r.status_code == 429:
        return (path, "HTTP429", 0)
    r.raise_for_status()
    tmp = dest + ".part"
    n = 0
    with open(tmp, "wb") as f:
        for chunk in r.iter_content(chunk_size=1 << 20):
            f.write(chunk); n += len(chunk)
    os.replace(tmp, dest)
    if size is not None and n != size:
        return (path, f"SIZE_MISMATCH got={n} want={size}", n)
    return (path, "ok", n)

report = {}
for repo in ["im-wali/korean_wild_dataset_test", "milorenus/mesdwaeji-1"]:
    info = api.dataset_info(repo, files_metadata=True)
    files = [(s.rfilename, s.size) for s in (info.siblings or []) if not s.rfilename.startswith(".git")]
    dest_root = os.path.join(DL, repo.replace("/", "__"))
    os.makedirs(dest_root, exist_ok=True)
    expected = sum(s for _, s in files if s)
    print(f"{repo}: {len(files)} files, expected bytes {expected}", flush=True)
    results = []
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_one, repo, p, s, dest_root): p for p, s in files}
        for i, fut in enumerate(as_completed(futs)):
            results.append(fut.result())
            if (i + 1) % 500 == 0:
                print(f"  {i+1}/{len(files)} done, {time.time()-t0:.0f}s", flush=True)
    bad = [r for r in results if r[1] not in ("ok", "cached")]
    got = sum(r[2] for r in results)
    report[repo] = {"files": len(files), "expected_bytes": expected, "downloaded_bytes": got,
                    "bad": bad[:20], "seconds": round(time.time() - t0, 1)}
    print(f"{repo}: downloaded {got} bytes, bad={len(bad)}", flush=True)
    if any(r[1] == "HTTP429" for r in results):
        print("HTTP 429 ENCOUNTERED — stopping per instructions", flush=True)
        json.dump(report, open(os.path.join(BASE, "download_report.json"), "w"), indent=1)
        sys.exit(3)
json.dump(report, open(os.path.join(BASE, "download_report.json"), "w"), indent=1)
print("DOWNLOAD REPORT:", json.dumps(report, indent=1))
