"""Keep standalone test skills portable. Edit shared files in test-case-executor."""

import argparse
import shutil
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "plugins/testing/skills"
SHARED = (
    "references/execution-basics.md",
    "references/data-and-time.md",
    "references/evidence-capture.md",
    "scripts/ego-page-recording.mjs",
    "scripts/ego-gif-export.mjs",
    "scripts/vendor/gifenc.esm.js",
    "scripts/vendor/gifenc-LICENSE.md",
    "evals/order-filter.html",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report differences without writing")
    args = parser.parse_args()
    stale = []
    for relative in SHARED:
        source = SKILLS / "test-case-executor" / relative
        target = SKILLS / "exploratory-testing" / relative
        content = source.read_bytes()
        if target.is_file() and target.read_bytes() == content:
            continue
        if args.check:
            stale.append(relative)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            print("Updated", relative)
    if stale:
        raise SystemExit("Run scripts/sync-execution-resources.py to update: " + ", ".join(stale))


if __name__ == "__main__":
    main()
