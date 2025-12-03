# BurnedOnIce

W.I.P setup for a decompilation of the 2009 remagination of a clasic 1999 horror video game.

For the moment only full support for the NTSC-U release of the Playstation 2 version has been implemented, support for other Playstation 2 releases is partial, also targeting full support for the Wii releases and support for dissasembly of the Playstation portable version.

## Quickstart

```bash
git clone https://github.com/IWILLCRAFT-M0d/BurnedOnIce && \
cd BurnedOnIce && \
./tools/setup_build_environment.sh
```

Copy `SLUS_218.99` from your game disc files to the `disc` directory of the project. Then build with:

```
./tools/build.sh
```

If it works, you will see this:
```
[XXX/XXX] sha1sum checksum.sha1
build/SLUS_218.99: OK
```

If you have any issues, or you prefer to set up the project manually, follow the instructions below. Instructions to fix some issue that could occurr during the setup are also provided below.

## Manual Setup

The project can be built on Linux, and Windows using WSL following the instructions below.

### Clone the repo

Clone the repository to your local machine:

```bash
git clone https://github.com/IWILLCRAFT-M0d/BurnedOnIce
cd BurnedOnIce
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
or
python configure.py -c
```

To only clean without reconfiguring (i.e. delete build files) use:

```bash
python configure.py --only-clean
or
python configure.py -C
```

If you want to ignore checksum use:

```bash
python configure.py --skip-checksum
or
python configure.py -s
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

* `asm` - Disassembled assembly code and binary data extracted from the elf.
* `build` - Compiled object files and executables.

## Notes
### Purpose of the setup
This setup was made in mind to comprehend gameplay features like the psycological profile, the function of many of the game puzzles and decompile the libraries used by the game. Sadly symbols are limited to mostly engine related elements.

### Issues setting up the setup
You are required to have Python installed however you could run into an issue related to the Python packages required to compile the game, in order to fix it use a Python's virtual environments. After using the command below execute the Quickstart.sh script again or manually install Python packages as previously indicated above.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

In case of running into the error `Permission Denied` you should run this command in the root folder:

```bash
chmod -R 777 ./
```