"""The VM's half of colab-kernel: starts ipykernel and ends it when the laptop's connection ends.

The laptop sends one JSON line on stdin, {"folder", "connection"}, then a newline every 30 s.
This prints "started" once the kernel is launched.
"""
import json
import os
import select
import shutil
import signal
import subprocess
import sys
import time

# Six missed beats: a connection this quiet is dead even if SSH hasn't noticed.
SILENCE = 180


def read_request():
    data = b""
    while b"\n" not in data:
        chunk = os.read(0, 65536)
        if not chunk:
            sys.exit("colab-kernel: no request from the laptop")
        data += chunk
    return json.loads(data.split(b"\n", 1)[0])


def colab_environment():
    """The environment Colab starts its own kernels in: its Jupyter server's."""
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                argv = f.read().split(b"\0")
            if not any(arg.endswith(b"/jupyter-server") for arg in argv[:2]):
                continue
            with open(f"/proc/{pid}/environ", "rb") as f:
                pairs = [item.split(b"=", 1) for item in f.read().split(b"\0") if b"=" in item]
            return {os.fsdecode(key): os.fsdecode(value) for key, value in pairs}
        except OSError:
            continue
    print("colab-kernel: no Colab Jupyter server found; using the SSH environment", file=sys.stderr)
    return dict(os.environ)


def stop(kernel):
    """Ends the kernel's whole process group, its ! commands and data loaders included."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(kernel.pid, sig)
        except ProcessLookupError:
            return
        try:
            kernel.wait(5)
        except subprocess.TimeoutExpired:
            pass


def watch(kernel):
    """Stops the kernel once the laptop's side closes or goes quiet."""
    heard = time.monotonic()
    while kernel.poll() is None:
        if select.select([0], [], [], 1)[0]:
            if not os.read(0, 4096):
                break
            heard = time.monotonic()
        elif time.monotonic() - heard > SILENCE:
            break
    else:
        return
    stop(kernel)


def main():
    request = read_request()
    folder = request["folder"]
    os.makedirs(folder, mode=0o700)
    connection = os.path.join(folder, "kernel.json")
    with open(os.open(connection, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        json.dump(request["connection"], f)
    home = "/content" if os.path.isdir("/content") else os.path.expanduser("~")
    env = colab_environment()
    env.pop("OLDPWD", None)
    # ipykernel exits if this process dies, and leaves out its notes for a terminal user.
    env.update(PWD=home, JPY_PARENT_PID=str(os.getpid()))
    kernel = subprocess.Popen([sys.executable, "-m", "ipykernel_launcher", "-f", connection],
                              cwd=home, env=env, start_new_session=True,
                              stdin=subprocess.DEVNULL, stdout=sys.stderr)
    print("started", flush=True)
    try:
        watch(kernel)
        code = kernel.wait()
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    sys.exit(code if code >= 0 else 128 - code)


main()
