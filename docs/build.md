# Silent Hill: Shattered Memories RE-Arc project setup and build.

The project works on Linux, and Windows (using WSL) following the instructions below.

This project aims to reconstruct the code for the PlayStation 2 and Nintendo Wii retail builds (with really late support for non-matching PlayStation Portable work).

> [!IMPORTANT]
> Currently only the NTSC PlayStation 2 release (`SLUS_218.99`) is the only working platform. Initial support for the other regional PS2 releases is supported, but nothing can be actually done from them as splits and symbols from those releases has been recognized. Initial Wii support is currently in the work.

## Setting up the repository in your machine

> [!NOTE]
> In case of running into the error `Permission Denied` you should run this command in the root folder:
```bash
chmod -R 777 ./
```


1. Install dependencies
```bash
sudo apt update && sudo apt install git ninja-build python3 python3-venv python3-pip
```

2. Clone the repository
```bash
git clone https://github.com/shdecompilations/silent-hill-shattered-memories-rearc.git && \
cd silent-hill-shattered-memories-rearc
```

3. Setup Python and packages (Using Python virtual environment)
```bash
python3 -m venv .venv && \
source .venv/bin/activate && \
python3 -m pip install -U -r requirements.txt
```

4. Setup tooling
```bash
python3 configure.py -d (version)
```

5. Copy your game's executable into the `disc/` folder

6. Build the project
```bash
python3 configure.py (version) && ninja
```

## `Configure.py` Commands

> [!NOTE]
> * Only `--clean-only/-c` don't require indicating the game version to work properly.
> * `(version)` is case sensitive. You need to write it in capital letters.

* `(version)` By default you should indicate what release to build. This is done by putting two letters that will represent the first the platform and the second release for example (2U = PlayStation 2 NTSC).
* * W = Wii; 2 = PlayStation 2;
* * U = NTSC; E = PAL; J = NTSC-J;
* `--objdiff/-diff` Configure project to work with [Objdiff](https://github.com/encounter/objdiff).
* `--download/-d` Download required files to build.
* `--clean-only/-c` Clean only working files without regenerate the project use.
* `--skip-checksum/-s` Ignore final checksum.
