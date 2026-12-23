"""Export a clean HF Space. Never connects to GitHub or the Hub."""
import argparse
from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parents[1]
runtime = ["app.py", "src/recursive_ai/__init__.py", "src/recursive_ai/model.py",
           "src/recursive_ai/calendar.py", "src/recursive_ai/solver.py",
           "web/index.html", "web/app.js", "web/style.css", "web/icon.svg", "web/model.md"]
extra = ["package.json", "package-lock.json", "build.mjs", "worker.mjs", "engine.mjs",
         "transport.js", "verify.mjs", "README.md", "PROJECT.md", "THIRD_PARTY.md",
         "notices/pyodide.txt", "notices/python.txt", "notices/emscripten.txt"]


def inventory():
    files = {name: (root / name).read_bytes() for name in runtime}
    files.update({name: (root / "space" / name).read_bytes() for name in extra})
    files["README.md"] = files["README.md"].replace(b"../web/model.md", b"web/model.md")
    files[".gitignore"] = b"dist/\nnode_modules/\n__pycache__/\n*.pyc\n.env\n"
    # The Hub stores these two static runtime binaries in Git LFS.
    files[".gitattributes"] = (
        b"* text=auto eol=lf\n"
        b"runtime/pyodide.asm.wasm filter=lfs diff=lfs merge=lfs -text\n"
        b"runtime/python_stdlib.zip filter=lfs diff=lfs merge=lfs -text\n"
    )
    if (root / "LICENSE").exists():
        files["LICENSE"] = (root / "LICENSE").read_bytes()
    files["SOURCE.sha256"] = "".join(
        f"{sha256(raw).hexdigest()}  {name}\n" for name, raw in sorted(files.items())
    ).encode()
    return files


def export(path):
    path.mkdir(parents=True, exist_ok=False)
    for name, raw in inventory().items():
        target = path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--compare", type=Path)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    files = inventory()
    if args.out:
        export(args.out)
    if args.compare:
        for name, raw in files.items():
            if (args.compare / name).read_bytes() != raw:
                raise SystemExit("Space drift: " + name)
    if args.check:
        card = files["README.md"].decode()
        if "app_build_command:" in card:
            raise SystemExit("Build locally before uploading the Space")
        for required in ("sdk: static", "app_file: index.html"):
            if required not in card:
                raise SystemExit("Space metadata missing " + required)
    print("Space inventory OK", len(files), "files")
