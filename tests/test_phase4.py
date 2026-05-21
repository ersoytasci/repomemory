from pathlib import Path

from repomemory.core.scan_pipeline import run_scan
from repomemory.integrations.git_hook import hook_script, install_post_commit_hook
from repomemory.integrations.git_policy import apply_gitignore_memory, check_git_policy


def test_git_policy_messages(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
    result = check_git_policy(tmp_path)
    assert not result.memory_ignored
    assert any(".memory" in m for m in result.messages)


def test_apply_gitignore(tmp_path: Path) -> None:
    apply_gitignore_memory(tmp_path)
    text = (tmp_path / ".gitignore").read_text(encoding="utf-8")
    assert ".memory/" in text


def test_hook_script_contains_marker() -> None:
    script = hook_script(repomemory_home=Path("/tmp/repomemory"))
    assert "repomemory-auto-scan" in script
    assert "docker compose" in script


def test_install_hook_on_self_repo(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    fake_git = tmp_path / ".git" / "hooks"
    fake_git.mkdir(parents=True)
    # install_post_commit_hook needs .git/hooks - use real repo
    hook = install_post_commit_hook(root, repomemory_home=root, force=True)
    assert hook.exists()
    assert "repomemory-auto-scan" in hook.read_text(encoding="utf-8")
    hook.unlink()


def test_laravel_md_on_yediemin(tmp_path: Path) -> None:
    laravel_root = Path(__file__).resolve().parents[2] / "yediemin_otopark_test"
    if not laravel_root.exists():
        return

    analysis, project_md, _ = run_scan(laravel_root, cursor=False)
    assert (project_md.parent / "laravel.md").exists()
    assert analysis.laravel and analysis.laravel.available
    assert any("VehicleController" in r for r in analysis.laravel.refactor_priority)
