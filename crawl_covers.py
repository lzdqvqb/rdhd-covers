# -*- coding: utf-8 -*-
"""在 GitHub Actions 里抓封面：从主站 index.html 取书号 → 下载 → 压成 236x340 WebP。
本地已有文件一律跳过，可反复运行（增量）。"""
import io
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SITE = os.environ.get("SITE_HTML", "https://lzdqvqb.github.io/rdhd/index.html")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "c")
W, H, Q = 236, 340, 72
THREADS = 24
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) covers-sync/1.0"


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://ridibooks.com/"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ids_from_site():
    html = get(SITE, timeout=90).decode("utf-8", "ignore")
    i = html.find("SECTIONS = [")
    if i < 0:
        raise SystemExit("SECTIONS not found")
    j = html.find("];", i)
    arr = json.loads(html[i + len("SECTIONS = "):j + 1])
    out = set()
    for s in arr:
        for it in (s.get("items") or []):
            b = it.get("b")
            if b and str(b).isdigit():
                out.add(str(b))
    return sorted(out)


def one(bid):
    dst = os.path.join(OUT, bid + ".webp")
    if os.path.exists(dst) and os.path.getsize(dst) > 600:
        return "skip"
    url = "https://img.ridicdn.net/cover/%s/xxlarge" % bid
    for _ in range(3):
        try:
            data = get(url)
            if len(data) < 500:
                return "small"
            from PIL import Image
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im.thumbnail((W, H))
            im.save(dst, "WEBP", quality=Q, method=4)
            return "ok"
        except urllib.error.HTTPError as ex:
            if ex.code == 404:
                return "404"
            time.sleep(3)
        except Exception:
            time.sleep(2)
    return "fail"


def main():
    os.makedirs(OUT, exist_ok=True)
    ids = ids_from_site()
    print("ids", len(ids), flush=True)
    stat = {}
    done = 0
    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        for res in ex.map(one, ids):
            stat[res] = stat.get(res, 0) + 1
            done += 1
            if done % 2000 == 0:
                print(done, "/", len(ids), stat, flush=True)
    print("done", stat, flush=True)


if __name__ == "__main__":
    main()
