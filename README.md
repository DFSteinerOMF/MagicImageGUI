# Magick Simple GUI

Textual GUI for resizing images with ImageMagick through Wand.

## Requirements

- Python 3.10 or newer
- ImageMagick 7
- ImageMagick's native libraries available to Wand
- A terminal that supports Textual

Supported input extensions:

```text
.png .jpg .jpeg .bmp
```

Supported output formats:

```text
JPG PNG WEBP
```

The application scans files directly inside the selected input folder. It does not scan subfolders.

## Linux

### Debian or Ubuntu

```bash
sudo apt update
sudo apt install python3 python3-venv imagemagick libmagickwand-dev
```

### Fedora

```bash
sudo dnf install python3 ImageMagick ImageMagick-devel
```

### Arch Linux

```bash
sudo pacman -S --needed python imagemagick
```

The `python` package includes the `venv` module. Use `python -m venv .venv` when creating the virtual environment (see [Run](#run) section)

Verify ImageMagick:

```bash
magick -version
```

If `Wand` cannot load ImageMagick, make sure the ImageMagick shared libraries are in the system library path. Do not copy DLLs manually on Linux.

## Windows

1. Install Python 3.9 or newer.
2. Install the 64-bit ImageMagick 7 installer.
3. During installation, enable **Add application directory to your system PATH**.
4. Restart the terminal.
5. Create the virtual environment and install the project dependencies.

Verify both installations:

```powershell
python --version
magick -version
```

ImageMagick installs the required DLLs, including MagickWand and MagickCore. They must remain in the ImageMagick installation directory or another directory listed in `PATH`. Do not copy DLLs into the project directory.

## Dependencies

This project uses `pyproject.toml` and `uv.lock`. [Install uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```powershell
uv sync
```

Then follow the [Run](#run) instructions.

Without `uv`, install the runtime packages manually:

```powershell
pip install textual Wand textual-fspicker
```

## Run

### Linux or macOS

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python main.py
```

### Windows

From the project directory:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -e .
python main.py
```

Alternatively, with `uv`:

```powershell
uv sync
uv run python main.py
```

If `magick` works but Wand reports a missing DLL or shared library, restart the terminal after changing `PATH`, then verify `magick -version` again.
