---
this_file: src_docs/md/installation.md
---

# Installation

Install FontLab Pens in FontLab 9.1 or later to work with native layers and elements. You can also use the pure-Python pens independently with Python 3.11 or later.

## Into FontLab

1. Download or clone [fontlab-python-pens](https://github.com/fontlabcom/fontlab-python-pens).
1. Open `install.vfpy` in FontLab by double-clicking it or dropping it onto the FontLab window.
1. Restart FontLab.

`install.vfpy` is a short stub that hands the work to [FontLab Instamix](https://fontlabcom.github.io/fontlab-python-instamix/). If Instamix is missing or outdated, the stub checks for a local wheel or source checkout before downloading from PyPI. Instamix then installs the package into FontLab's own `site-packages` and records it under the extension id `com.fontlab.pens`.

The examples and Scripts also need FontLab Fly 1.3.0 or later, which provides the `fly.pens` and `fly.fl` aliases. Install Fly separately; older Fly releases without `fly.pens` cannot run them.

## Into a Python environment

Install the release from [PyPI](https://pypi.org/project/fontlab-python-pens/).

```sh
uv pip install fontlab-python-pens
```

Outside FontLab the pure-Python pens work fully; the native pens need FontLab's `fontgate` or `fontlab` module and raise when you call them without it.

## Check the install

```python
import fontlab_pens
print(fontlab_pens.__version__)
```

In FontLab, run this in the Scripting panel. A version number means FontLab's Python can import the package.
