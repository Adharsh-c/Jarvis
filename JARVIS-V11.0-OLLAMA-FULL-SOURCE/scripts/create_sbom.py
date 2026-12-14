"""Create a minimal local Python dependency inventory (SBOM-style JSON)."""
import importlib.metadata as md
import json
from pathlib import Path

packages = []
for dist in sorted(md.distributions(), key=lambda d: (d.metadata.get("Name") or "").lower()):
    name = dist.metadata.get("Name")
    version = dist.version
    if name:
        packages.append({"name": name, "version": version, "source": "installed-python-environment"})
out = Path("JARVIS_PYTHON_SBOM.json")
out.write_text(json.dumps({"format": "jarvis-python-sbom-v1", "package_count": len(packages), "packages": packages}, indent=2), encoding="utf-8")
print(f"Wrote {out.resolve()} with {len(packages)} installed distributions.")
