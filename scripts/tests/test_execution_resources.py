import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from test_installation import assert_portable_links


ROOT = Path(__file__).resolve().parents[2]
SKILLS = Path("plugins/testing/skills")
SYNC = Path("scripts/sync-execution-resources.py")


@pytest.mark.parametrize("name", ["test-case-executor", "exploratory-testing"])
def test_standalone_execution_skill(tmp_path, name):
    package = tmp_path / "isolated skills" / name
    shutil.copytree(ROOT / SKILLS / name, package)
    assert_portable_links(package)
    assert (package / "references/execution-basics.md").is_file()
    for resource in ("scripts/ego-page-recording.mjs", "scripts/ego-gif-export.mjs",
                     "scripts/vendor/gifenc.esm.js", "scripts/vendor/gifenc-LICENSE.md",
                     "evals/order-filter.html"):
        assert (package / resource).is_file()


def test_execution_resources_in_sync(tmp_path):
    subprocess.run([sys.executable, str(ROOT / SYNC), "--check"], check=True)
    for name in ("test-case-executor", "exploratory-testing"):
        shutil.copytree(ROOT / SKILLS / name, tmp_path / SKILLS / name)
    (tmp_path / SYNC).parent.mkdir()
    tool = shutil.copyfile(ROOT / SYNC, tmp_path / SYNC)
    target = tmp_path / SKILLS / "exploratory-testing/references/execution-basics.md"
    target.write_bytes(b"outdated")
    result = subprocess.run([sys.executable, str(tool), "--check"], capture_output=True)
    assert result.returncode and target.name.encode() in result.stderr
    assert target.read_bytes() == b"outdated"
    subprocess.run([sys.executable, str(tool)], check=True)
    subprocess.run([sys.executable, str(tool), "--check"], check=True)
