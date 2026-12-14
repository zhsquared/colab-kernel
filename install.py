#!/usr/bin/env python3
"""Installs colab-kernel: the command, the "Colab" kernel for Jupyter, and an SSH key for Colab."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
COMMAND = HOME / ".local/bin/colab-kernel"
KEY = HOME / ".ssh/colab_ed25519"
KERNELS = Path(os.environ.get("JUPYTER_DATA_DIR", HOME / ".local/share/jupyter")) / "kernels"


def link():
    target = HERE / "colab-kernel"
    if COMMAND.is_symlink() and COMMAND.resolve() == target:
        return
    if COMMAND.exists() or COMMAND.is_symlink():
        sys.exit(f"{COMMAND} exists and isn't this repo's; move it first")
    COMMAND.parent.mkdir(parents=True, exist_ok=True)
    COMMAND.symlink_to(target)
    print(f"linked {COMMAND}")


def key():
    if KEY.exists():
        return
    KEY.parent.mkdir(mode=0o700, exist_ok=True)
    # No passphrase: JupyterLab starts the kernel with no terminal to ask in. The comment goes to
    # Colab with the public key, so it names the tool, not this machine.
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "colab-kernel", "-f", str(KEY)],
                   check=True)
    print(f"made {KEY}")


def kernelspec():
    folder = KERNELS / "colab"
    folder.mkdir(parents=True, exist_ok=True)
    spec = {
        "argv": [str(COMMAND), "--session", "colab", "{connection_file}"],
        "display_name": "Colab",
        "language": "python",
        # A signal would stop at this laptop; a message reaches the kernel on the VM.
        "interrupt_mode": "message",
    }
    (folder / "kernel.json").write_text(json.dumps(spec, indent=1) + "\n")
    print(f"wrote {folder / 'kernel.json'}")


def main():
    for name in ("colab", "ssh", "ssh-keygen"):
        if not shutil.which(name) and not (HOME / ".local/bin" / name).exists():
            sys.exit(f"colab-kernel needs {name}")
    link()
    key()
    kernelspec()


if __name__ == "__main__":
    main()
