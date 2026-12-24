import subprocess
from pathlib import Path

from qs_v2.ops import confirm_deploy_targets, inventory_workspace, restore_copy


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def test_inventory_detects_dirty_submodule_untracked_and_clean_scaffold(tmp_path: Path):
    root = tmp_path / "checkout"
    root.mkdir()
    _git(root, "init")
    _git(root, "config", "user.email", "ops@example.test")
    _git(root, "config", "user.name", "Ops")
    (root / "tracked.txt").write_text("original\n", encoding="utf-8")
    nested = root / "nested"
    nested.mkdir()
    _git(nested, "init")
    _git(nested, "config", "user.email", "ops@example.test")
    _git(nested, "config", "user.name", "Ops")
    (nested / "mod.txt").write_text("clean\n", encoding="utf-8")
    _git(nested, "add", "mod.txt")
    _git(nested, "commit", "-m", "nested")
    _git(root, "add", "tracked.txt", "nested")
    _git(root, "commit", "-m", "baseline")

    (root / "tracked.txt").write_text("dirty\n", encoding="utf-8")
    (nested / "mod.txt").write_text("submodule dirty\n", encoding="utf-8")
    (root / "scratch.txt").write_text("untracked\n", encoding="utf-8")
    scaffold = tmp_path / "scaffold"
    scaffold.mkdir()
    (scaffold / "README.md").write_text("clean scaffold\n", encoding="utf-8")

    report = inventory_workspace(root, scaffold=scaffold)
    assert "tracked.txt" in report["dirty"]
    assert report["submodule_dirty"] is True
    assert "scratch.txt" in report["untracked"]
    assert report["scaffold_clean"] is True
    assert (root / "tracked.txt").read_text(encoding="utf-8") == "dirty\n"
    assert (root / "scratch.txt").read_text(encoding="utf-8") == "untracked\n"


def test_restore_copy_matches_and_v1_hosts_are_not_v2_targets(tmp_path: Path):
    source = tmp_path / "source.txt"
    source.write_text("recover me\n", encoding="utf-8")
    restored = tmp_path / "restored.txt"
    result = restore_copy(source, restored)
    assert result["matched"] is True
    assert restored.read_text(encoding="utf-8") == "recover me\n"

    targets = confirm_deploy_targets()
    assert targets["v2_hosts"] == ["CT209", "CT210"]
    assert targets["stale_v1_target"] is False
    assert "CT137" not in targets["v2_hosts"]
    assert "CT100" not in targets["v2_hosts"]
