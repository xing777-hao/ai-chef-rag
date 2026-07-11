from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
EXPORT_DIR = FRONTEND_DIR / "out"
STATIC_DIR = PROJECT_ROOT / "app" / "static"


def main() -> None:
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    subprocess.run([npm, "run", "build"], cwd=FRONTEND_DIR, check=True)

    if not EXPORT_DIR.exists():
        raise RuntimeError(f"Next.js export directory not found: {EXPORT_DIR}")

    static_dir = STATIC_DIR.resolve()
    expected_parent = (PROJECT_ROOT / "app").resolve()
    if static_dir.parent != expected_parent or static_dir.name != "static":
        raise RuntimeError(f"Refusing to replace unexpected static directory: {static_dir}")

    # Static exports use content-hashed filenames, so stale chunks must not survive.
    if static_dir.exists():
        shutil.rmtree(static_dir)
    shutil.copytree(EXPORT_DIR, static_dir)
    print(f"Frontend exported and synced to: {STATIC_DIR}")


if __name__ == "__main__":
    main()
