# Silent Hill: Shattered Memories

[Splat](https://github.com/ethteck/splat/) setup for the PlayStation 2 NTSC-U version of [Silent Hill: Shattered Memories.](https://en.wikipedia.org/wiki/Silent_Hill:_Shattered_Memories)

## Quickstart

```bash
git clone https://github.com/IWILLCRAFT-M0d/SHSM-Decomp && \
cd SHSM-Decomp && \
pip install -U -r requirements.txt && \
sudo ./tools/setup_build_environment.sh
```

Copy `SLUS_218.99` from your game disc files to the `disc` directory of the project. Then build with:

```
./tools/build.sh
```

If it works, you will see this:
```
[XXX/XXX] sha1sum checksum.sha1
out/SLUS_218.99: OK
```

If you have any issues, or you prefer to set up the project manually, follow the instructions below. Instructions to run the game are also provided below.

## Manual Setup

The project can be built on Linux, or Windows using WSL following the instructions below.

### Clone the repo

Clone the repository to your local machine:

```bash
git clone https://github.com/IWILLCRAFT-M0d/SHSM-Decomp
cd SHSM-Splat
```

### Install python packages

You will need Python 3.8 or higher.

```bash
pip install -U -r requirements.txt
```

### Setup build environment

1. Setup wine:
```bash
sudo dpkg --add-architecture i386
sudo apt-get update
sudo apt-get install wine32
```

2. Install MIPS assembler:
```bash
sudo apt-get install binutils-mips-linux-gnu
```

3. Setup compiler:
```bash
cd tools
./setup-progd-linux.sh
```

### Setup binary splitting

To build the project you will need to extract the original ELF file from your own legally obtained copy of the game. Mount the disc on your PC and copy the file `SLUS_218.99` from your disc to the `disc` directory of this project.


### Build the project

The project builds the executable `SLUS_218.99`.

```bash
python configure.py
ninja
```

If you update the config files, you will need run a clean reconfigure:

```bash
python configure.py --clean
```

To only clean without reconfiguring (i.e. delete build files) use:

```bash
python configure.py --only-clean
```

## Project Structure

The project is divided among the following directories:

* `include` - Header files for the game engine.
* `src` - The decompiled source code.
  * All of the code made by Climax and some libraries are in `src/SH1R`.
  * Code for Sony's libraries is in `src/Sony`.
  * Code for RenderWare Engine is in `src/RenderWare`.
* `config` - Config files for Splat (binary splitting tool).
* `scripts` - Utility scripts for setting up the build environment.
* `docs` - Documentation and instructions for contributing.
* `tools` - Utilities for function matching.
* `reference` - Reference files for functions and data structures.

When you build the executable, the following directories will be created:

* `asm` - Disassembled assembly code from the elf.
* `assets`- Binary data extracted from the elf.
* `obj` - Compiled object files.
* `out` - Compiled executables.
