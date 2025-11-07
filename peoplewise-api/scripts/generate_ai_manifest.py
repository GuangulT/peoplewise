# -*- coding: utf-8 -*-
"""
Generates a manifest.json summarizing AI configuration files.
Scans data/ai/performance/ and data/ai/resume/ for .json files,
records SHA256 checksum, last modified time, and version if defined.
"""

import json, hashlib, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
AI_ROOT = ROOT / "data" / "ai"
OUT = AI_ROOT / "manifest.json"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest():
    items = []
    for subdir in ["performance", "resume"]:
        for p in sorted((AI_ROOT / subdir).glob("*.json")):
            try:
                data = json.load(open(p, encoding="utf-8"))
            except Exception:
                data = {}
            items.append({
                "path": str(p.relative_to(ROOT)),
                "category": subdir,
                "file": p.name,
                "checksum": sha256_file(p),
                "version": data.get("version"),
                "rows": len(data) if isinstance(data, list) else len(data.keys()),
                "modified": datetime.datetime.fromtimestamp(
                    p.stat().st_mtime, datetime.timezone.utc
                ).isoformat()
            })
    manifest = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_files": len(items),
        "items": items
    }
    return manifest


def main():
    manifest = build_manifest()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(manifest['items'])} items to {OUT}")


if __name__ == "__main__":
    main()
