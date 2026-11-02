"""Stage 7: run all 5 conditions on the frozen golden evaluation set.

  python scripts/06_run_experiment.py                  # new run (needs GROQ_API_KEY, frozen config)
  python scripts/06_run_experiment.py --resume RUN_ID  # continue an interrupted run
  python scripts/06_run_experiment.py --mock --limit 5 # offline dry run, no API calls

Output: results/runs/<run_id>/responses.jsonl + run_meta.json (config snapshot, hashes).
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ragrisk.config import config_hash, load_config  # noqa: E402
from ragrisk.eval.run_pipelines import MockGenerator, run  # noqa: E402
from ragrisk.io_utils import read_json, sha256, write_json  # noqa: E402


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", help="run_id to resume")
    ap.add_argument("--mock", action="store_true", help="offline mock generator (dry run)")
    ap.add_argument("--limit", type=int, help="only the first N questions (smoke test)")
    ap.add_argument("--split", default="eval", choices=["eval", "dev"])
    args = ap.parse_args()

    cfg = load_config()
    if not cfg["frozen"] and not args.mock:
        raise SystemExit("configs/frozen.yaml missing: run scripts/05_pilot.py before the main experiment")

    golden_dir = cfg["paths"]["golden_dir"]
    golden_path = golden_dir / f"golden_{args.split}.jsonl"
    manifest = read_json(golden_dir / "MANIFEST.json")
    if sha256(golden_path) != manifest[golden_path.name]["sha256"]:
        raise SystemExit(f"{golden_path.name} hash mismatch with MANIFEST.json")

    chash = config_hash(cfg)
    run_id = args.resume or (datetime.now().strftime("%Y%m%d-%H%M%S") + ("-mock" if args.mock else "")
                             + f"-{args.split}-{chash}")
    out_dir = cfg["paths"]["results_dir"] / "runs" / run_id
    meta_path = out_dir / "run_meta.json"
    if args.resume:
        meta = read_json(meta_path)
        if meta["config_hash"] != chash:
            raise SystemExit(f"config changed since run {run_id} started ({meta['config_hash']} -> {chash})")
    else:
        meta = {
            "run_id": run_id, "config_hash": chash, "split": args.split, "mock": args.mock,
            "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "golden_sha256": sha256(golden_path), "kb_sha256": manifest["kb_sha256"],
            "git_commit": git_commit(), "config": cfg,
        }
        write_json(meta, meta_path)

    if args.mock:
        generator = MockGenerator()
    else:
        from ragrisk.llm.groq_client import GroqClient
        generator = GroqClient(cfg["generator"])
    path = run(cfg, golden_path, out_dir, generator, meta, limit=args.limit)
    meta["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write_json(meta, meta_path)
    print(json.dumps({"run_id": run_id, "responses": str(path)}))


if __name__ == "__main__":
    main()
