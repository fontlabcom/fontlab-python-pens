---
this_file: src_docs/md/installation.md
---

# Installation

Install FontLab Pens in FontLab 9.1 or later to work with native layers and elements. You can also use the pure-Python pens independently with Python 3.11 or later.

## Into FontLab

1. Download or clone [fontlab-python-pens](https://github.com/fontlabcom/fontlab-python-pens).
1. Open `install.vfpy` in FontLab by double-clicking it or dropping it onto the FontLab window.
1. Restart FontLab.

`install.vfpy` reuses a compatible FontLab Instamix installation. When it needs to install Instamix, it checks for a local wheel before downloading from PyPI. Instamix installs Pens into FontLab's `site-packages` and records it under the extension ID `com.fontlab.pens`. [FontLab Instamix](https://fontlabcom.github.io/fontlab-python-instamix/)

The examples and Scripts also need FontLab Fly 1.3.0 or later, which provides the `fly.pens` and `fly.fl` aliases. Install Fly separately; older Fly releases without `fly.pens` cannot run them.

## Into a Python environment

Install the release into an activated Python 3.11 or later virtual environment. [PyPI](https://pypi.org/project/fontlab-python-pens/)

```sh
uv pip install fontlab-python-pens
```

Outside FontLab you can import and use the pure-Python pens. Native operations need FontLab's `fontgate`, `fontlab` or `PythonQt` module.

## Check the install

```python
import fontlab_pens
print(fontlab_pens.__version__)
```

In FontLab, run this in the Scripting panel. A version number means FontLab's Python can import the package.
