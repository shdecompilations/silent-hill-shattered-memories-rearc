# Silent Hill: Shattered Memories RE-ARC

Code reconstruction of the 2009 remagination from the 1999 classic horror video game.

> [!IMPORTANT]
> **AI CONCERN** — As well as the [Silent Hill 1 project](https://github.com/shdecompilations/silent-hill-decomp), this project is meant to be human-driven. AI-generated code for the main process is forbidden. AI can be allowed for helping with the setup and recognizing symbols, always requiring to have gone through some human supervision or be disclosed. While forks may use AI for ports/fixes/adding features, **they are NOT endorsed whatsoever.**

## Manual Setup

The project can be built on Linux, and Windows (using WSL) following the instructions below.

1) Install dependencies


```bash
sudo apt update && \
sudo apt install git ninja-build python3 python3-venv python3-pip && \
sudo dpkg --add-architecture i386
```

2) Clone the repo

Clone the repository to your local machine:

```bash
git clone https://github.com/shdecompilations/shsm-rearc && \
cd shsm-rearc
```

3) Setup Python and packages

```bash
python3 -m venv .venv && \
source .venv/bin/activate && \
python3 -m pip install -U -r requirements.txt
```

4) Setup tooling:
```bash
python3 configure.py -d 2U
```

### Setup binary splitting

To build the project you will need to extract the original executable file from your own legally obtained copy of the game. Copy the file from your game disc to the `disc` directory of this project.


### Build the project

The project builds the executable `SLUS_218.99`.

```bash
python3 configure.py && \
ninja
```

To only clean without regenerate the project use:

```bash
python3 configure.py --clean-only # Short: -C
```

If you want to ignore checksum use:

```bash
python3 configure.py --skip-checksum # Short: -s
```

## Project Structure

The project is divided among the following directories:

* `include` - Header files for external code.
* `SH1R` - The decompiled source code.
* `config` - Config files for Splat (binary splitting tool).
* `docs` - Documentation and instructions for contributing.
* `tools` - Utility scripts and tool for working.

When you build the executable, the following directories will be created:

* `asm` - Disassembled assembly code and binary data extracted from the elf.
* `build` - Compiled object files and executables.
* `target` - Compiled objects files used to track progress.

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