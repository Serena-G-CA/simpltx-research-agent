"""Record an explicitly authorized local command; not a sandbox or scientific validator."""
import argparse
import json
import platform
import subprocess
import sys
from pathlib import Path
try:
    from .audit import sha256
    from .project import now
except ImportError:
    from audit import sha256
    from project import now

def record(root, run_id, command, timeout, seeds=()):
    if not run_id or run_id in {".", "..", "replace-me"} or not all(c.isascii() and (c.isalnum() or c in "_-") for c in run_id):
        raise ValueError("invalid run ID")
    if not command or not all(isinstance(x, str) and x for x in command):
        raise ValueError("explicit command required")
    if type(timeout) is not int or timeout <= 0:
        raise ValueError("positive integer timeout required")
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("project must be a directory")
    # A unique run directory prevents accidentally reusing stale logs.
    run = root / run_id
    run.mkdir(exist_ok=False)
    start = now()
    data = dict(run_id=run_id, status="NOT_RUN", command=list(command), exit_code=None,
                environment={"python": sys.version.split()[0], "platform": platform.platform()},
                seeds=list(seeds), inputs=[], outputs=[], start=start, end=None,
                notes="Captured process logs only; record dataset/code hashes and scientific outputs separately.")
    manifest = run / "manifest.json"
    def save():
        manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    save()
    stdout, stderr = run / "stdout.log", run / "stderr.log"
    try:
        with stdout.open("wb") as out, stderr.open("wb") as err:
            try:
                result = subprocess.run(command, cwd=root, stdout=out, stderr=err,
                                        timeout=timeout, shell=False, check=False)
                data["exit_code"] = result.returncode
                data["status"] = "PASS" if result.returncode == 0 else "FAIL"
            except subprocess.TimeoutExpired:
                data.update(status="FAIL", exit_code=124)
                data["notes"] += " Command timed out (recorder code 124). Child processes may require separate cleanup."
            except OSError as exc:
                data["notes"] += " Could not launch: " + str(exc)
    finally:
        data["end"] = now()
        data["outputs"] = [{"path": p.name, "sha256": sha256(p)}
                           for p in (stdout, stderr) if p.is_file()]
        save()
    return manifest, data

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("run_id")
    p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--seed", type=int, action="append", default=[])
    # Require -- to clearly separate recorder options from executable arguments.
    argv = sys.argv[1:]
    if "--" not in argv:
        p.error("provide explicit authorized command after --")
    cut = argv.index("--")
    a = p.parse_args(argv[:cut])
    try:
        path, data = record(a.project, a.run_id, argv[cut+1:], a.timeout, a.seed)
        print(data["status"], path)
        return 0 if data["status"] == "PASS" else 1
    except (OSError, ValueError) as exc:
        print("FAIL:", exc)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
