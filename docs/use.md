# Use

## Start a session

The kernel runs on a Colab session named `colab`. You start and stop it yourself, since a session bills from start to stop:

```
colab new -s colab --gpu T4
```

`--gpu` also takes L4, G4, H100 and A100; leave it out for a CPU VM. `colab usage` shows your compute units and the rate you're using them at.

## Pick the kernel

In JupyterLab, pick **Colab** in the Launcher for a new notebook, or in **Kernel > Change Kernel…** for an open one. From a terminal, this sets a notebook's kernel before you open it:

```
python3 -c 'import json, sys; nb = json.load(open(sys.argv[1])); nb["metadata"]["kernelspec"] = {"name": "colab", "display_name": "Colab", "language": "python"}; json.dump(nb, open(sys.argv[1], "w"), indent=1)' notebook.ipynb
```

The kernel takes about six seconds to connect. Cells run in `/content` on the VM, in the environment Colab gives its own kernels (its `PYTHONPATH`, `MPLBACKEND` and package pins), and the VM's IPython configuration makes the kernel Colab's own kernel class, with Colab's extensions. Only the launcher differs: to tell the two apart in a notebook, Colab's own kernel has `sys.argv[0]` ending in `colab_kernel_launcher.py`. Shell commands (`!pip`, `!git`) and plots work. Interrupting and restarting work as usual; a restart clears the variables and keeps the VM's files.

## Files

The notebook is on your computer, but its code runs on the VM, so the files it reads have to be there:

```
colab upload -s colab data.zip /content/data.zip
colab download -s colab /content/results.csv results.csv
colab drivemount -s colab
```

`drivemount` is interactive, and mounts Google Drive at `/content/drive`.

Calls that need Colab's web page, such as `google.colab.files.upload()`, wait for a page that isn't there: interrupt the cell, and use `colab upload` instead.

## Stop the session

```
colab stop -s colab
```

While the kernel runs code, it keeps the session from Colab's idle timeout: every five minutes, it runs `pass` in Colab's own kernel. Once the kernel sits idle, Colab's idle timeout applies again, so a forgotten session still ends.

## Limits

- Each notebook on the Colab kernel holds an SSH connection to the VM, and Colab caps those per VM, by plan. `colab ssh` shells count too.
- A dropped connection, such as your computer sleeping, ends the kernel. JupyterLab restarts it: the variables are gone, the VM's files stay.
- For a session with another name, copy the kernelspec's folder under a new name and change its `--session` and `display_name`.

## When the kernel doesn't start

JupyterLab restarts the kernel five times, about three seconds apart, then gives up, without showing why. The reason is in JupyterLab's log, on lines starting `colab-kernel:` (for a systemd service named jupyter-lab: `journalctl --user -u jupyter-lab -n 50`).

- `Session 'colab' not found`: start the session (above).
- `WebSocket connection failed`, every time: the VM is unhealthy. Stop it and start another.
