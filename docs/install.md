# Install

You need:

- Google's [colab CLI](https://github.com/googlecolab/google-colab-cli), signed in: `colab sessions` runs without asking you to sign in.
- OpenSSH: `ssh` and `ssh-keygen`.
- JupyterLab, or another Jupyter frontend that starts kernels from kernelspecs.

Then, in this repo's folder:

```
python3 install.py
```

It does three things, and running it again is harmless:

1. Links `~/.local/bin/colab-kernel` to this repo's `colab-kernel`, so a `git pull` updates the kernel.
2. Makes `~/.ssh/colab_ed25519`, an SSH key just for Colab, unless it exists. It has no passphrase, since JupyterLab starts kernels with no terminal to ask in. The colab CLI hands its public key to each VM it connects to.
3. Writes the **Colab** kernelspec to `~/.local/share/jupyter/kernels/colab/kernel.json` (under `$JUPYTER_DATA_DIR` if that's set).

JupyterLab lists the kernel from its next page load, with no restart. From a terminal, `jupyter kernelspec list` shows it.

## Remove

```
rm ~/.local/bin/colab-kernel ~/.ssh/colab_ed25519 ~/.ssh/colab_ed25519.pub
rm -r ~/.local/share/jupyter/kernels/colab
```
