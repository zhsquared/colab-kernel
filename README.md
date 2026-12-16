# colab-kernel

A Jupyter kernel whose code runs on a [Google Colab](https://colab.research.google.com) session. The notebook stays a file on your computer; in JupyterLab, picking the **Colab** kernel runs its cells on the session's VM, GPU included.

It's a small launcher over Google's [colab CLI](https://github.com/googlecolab/google-colab-cli): ipykernel runs on the VM, reached over `colab ssh`, and while it runs code, the launcher keeps the session from timing out. Tested on Linux.

- [Install](docs/install.md)
- [Use](docs/use.md): start a session, pick the kernel, move files, stop the session, limits
- [How it works](docs/how-it-works.md)

## License

MIT
