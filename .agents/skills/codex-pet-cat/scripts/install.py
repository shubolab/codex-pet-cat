"""Install one or both cats into the local Codex desktop profile."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory, mkdtemp

from verify_package import ASSETS, CATS, FILES, verify

SETTINGS = "codex://settings"


def check_directory(path: Path) -> None:
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise ValueError(f"Refusing symlink or non-directory: {path}")


def publish(pets: Path, ids: list[str], backup: bool = False) -> dict[str, Path]:
    check_directory(pets)
    pending = []
    conflicts = []
    for pet_id in ids:
        target = pets / pet_id
        check_directory(target)
        if target.exists():
            try:
                verify(target)
            except ValueError:
                conflicts.append(pet_id)
            else:
                # Preserve local data and directory identity on repeat installs.
                continue
        pending.append(pet_id)

    if conflicts and not backup:
        raise ValueError(
            f"Different files in {', '.join(conflicts)}. "
            "No changes made. To back up and update, use --backup."
        )
    if not pending:
        return {}

    backups = {}
    pets.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".codex-cat-", dir=pets) as tmp:
        for pet_id in pending:
            stage = Path(tmp) / pet_id
            stage.mkdir()
            for name in FILES:
                shutil.copyfile(ASSETS / pet_id / name, stage / name)
            verify(stage)

        # Commit only after all selected packages are ready. Undo renames in
        # reverse order if either the replacement or final verification fails.
        with ExitStack() as undo:
            for pet_id in pending:
                stage = Path(tmp) / pet_id
                target = pets / pet_id
                check_directory(target)
                if target.exists() != (pet_id in conflicts):
                    raise ValueError(f"Target changed during installation: {target}")
                if pet_id in conflicts:
                    root = pets / ".backups"
                    check_directory(root)
                    root.mkdir(exist_ok=True)
                    folder = Path(mkdtemp(prefix=f"{pet_id}-", dir=root))
                    backups[pet_id] = target.rename(folder / pet_id)
                    undo.callback(backups[pet_id].rename, target)
                stage.rename(target)
                undo.callback(target.rename, stage)
            for pet_id in ids:
                verify(pets / pet_id)
            undo.pop_all()
    return backups


def open_settings() -> None:
    try:
        if sys.platform == "win32":
            os.startfile(SETTINGS)
        else:
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.run([opener, SETTINGS], timeout=10, check=True)
    except (OSError, subprocess.SubprocessError):
        print("Could not open Settings automatically. Open Settings > Pets.", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("selection", choices=[*CATS, "all"])
    parser.add_argument(
        "--backup", action="store_true", help="Back up conflicting folders and update"
    )
    parser.add_argument(
        "--open-settings", action="store_true", help="Request Codex Settings on success"
    )
    args = parser.parse_args()
    ids = list(CATS.values()) if args.selection == "all" else [CATS[args.selection]]
    profile = Path(os.environ.get("CODEX_HOME") or "~/.codex").expanduser().absolute()
    pets = profile / "pets"
    try:
        for pet_id in ids:
            verify(ASSETS / pet_id)
        with TemporaryDirectory(prefix="codex-cat-preflight-") as tmp:
            publish(Path(tmp) / "pets", ids)
        print("preflight=ok")
        backups = publish(pets, ids, args.backup)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1

    for pet_id in ids:
        print(f"installed_pet={pets / pet_id}")
        if pet_id in backups:
            print(f"backup_pet={backups[pet_id]}")
    print(f"settings_url={SETTINGS}")
    print("next_step=Settings > Pets > Refresh. Choose a cat, then type /pet in chat.")
    if args.open_settings:
        open_settings()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
