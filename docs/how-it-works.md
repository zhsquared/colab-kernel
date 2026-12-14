# How it works

JupyterLab starts `colab-kernel` the way it starts any kernel: with a connection file holding five ports and a key. Then:

1. `colab-kernel` checks that the session exists, with `colab status -s colab`, since `colab ssh` starts a new, billed VM for a name it doesn't know.
2. It runs one `ssh` to the VM, through `colab ssh --proxy-mode` and with `~/.ssh/colab_ed25519`. Each of the five ports on your computer forwards to a Unix socket in a private folder on the VM, `/tmp/colab-kernel/<random>/`, so nothing on the VM can be holding the same ports.
3. The remote command is [`remote.py`](../remote.py), and the connection goes on its input: the same ports and key, as Unix sockets.
4. `remote.py` starts `python3 -m ipykernel_launcher` in `/content`, in the environment of Colab's own Jupyter server, so the kernel gets what Colab's kernels get (`PYTHONPATH`, `MPLBACKEND`, the `UV_*` package pins, the `COLAB_*` settings). The VM's IPython configuration (`/etc/ipython`) then makes it Colab's own kernel and shell classes, with Colab's extensions; only the launcher and the frontend differ from Colab's own kernel. `remote.py` also loads a small IPython extension that reports when each execution starts and ends.

**Lifetime.** `colab-kernel` writes a newline to SSH every 30 seconds. On the VM, `remote.py` ends the kernel and every process it started when SSH's input closes or stays quiet for three minutes. `colab-kernel` closes that input when JupyterLab stops it or goes away, and it ends when SSH does. So the kernel never outlives your side by more than three minutes.

**Interrupts** go as messages (`interrupt_mode: message` in the kernelspec), since a signal would stop at your computer. ipykernel on the VM turns the message into a SIGINT.

**Keeping the session alive.** Colab keeps a session alive while the kernel its Jupyter server runs is working, and this kernel runs beside that one. So after every five minutes in which this kernel ran code, `colab-kernel` runs `pass` in Colab's own kernel, with `colab exec`.

**Retries.** A restarted kernel can reach the VM while the old kernel's SSH connection is still closing, and Colab then answers HTTP 429. `colab-kernel` tries SSH three times, five seconds apart.
