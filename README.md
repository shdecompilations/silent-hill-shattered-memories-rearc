# Silent Hill: Shattered Memories RE-ARC
<div align="center">
<br/>Code reconstruction of the 2009 remagination from the 1999 classic horror video game.
</div>

> [!IMPORTANT]
> **AI CONCERN** — As well as the [Silent Hill 1 project](https://github.com/shdecompilations/silent-hill-decomp), this project is meant to be human-driven. **AI-generated contribution is forbidden.** AI could be allowed for helping with the setup and recognizing symbols, always requiring to have gone through some human supervision or be disclosed. While forks may use AI for ports/fixes/adding features, **they are NOT endorsed whatsoever.**

## Progress

### *What does the progress percentage mean?*

The percentage tracks how much of the game's compiled code has been matched, meaning the written C++ code compiles to an output identical to the original assembly code.

Reaching 100% means every function in the game is accounted for, but that's **only the end of the first phase, not the project as a whole**.

There's still a lot of work ahead:

- **Deobfuscation and naming**: many functions and variables still have generated names like `func_001B2B40` or some generic class nomenclature like `RWS::GameLoop::func_002B0406`. It is needed to figure out the actual purposes of these and name them appropriately.
- **Data migration**: raw binary data needs to be parsed into proper C structs or C++ classes so the data can be made understandable.
- **Shiftability**: making the build not rely on hardcoded memory addresses so that code and data can be modified without breaking everything.
- **Documentation**: understanding and documenting how the game's systems work together to aid in mods and future projects.

### *How or where are you tracking the progress?*

The current state is extremely early, barely any work has been done. While repository is prepared to handle tracking of the PS2 NTSC (`SLUS_218.99`) release, currently there is no website hosting progress.

## Project Structure

The project is divided among the following directories:

* `include` - Header files for external code.
* `SH1R` - The reconstructed source code.
* `config` - Configuration files for binary splitting tools.
* `docs` - Documentation and instructions for contributing.
* `tools` - Utility scripts and tool for working.

When you build the executable, the following directories will be created:

* `asm` - Disassembled assembly code and binary data extracted from the executable.
* `build` - Compiled object files and executables.
* `target` - Compiled objects files used to track progress.
* `linkers` - Linker script to build the executable.

## Notes
### Purpose of this project
This project was made in mind to comprehend gameplay features like the psychological profile, the code behind game puzzles and decompile the libraries used by the game.

### Debug symbols
Sadly symbols are limited to mostly engine related elements as fortunately thanks to the [Ghost Rider (November 17, 2006)](https://hiddenpalace.org/Ghost_Rider_(Nov_17,_2006_prototype)) and the retail release of *Gormiti: The Lords Of Nature!* tie-in game (which contain three executables including a debug one which will further help with reconstruction as it was compiled to keep inline as functions apart unlike the GR prototype) we are able to recognize most of the game engine as still some parts like the dynamic lighting system or the \*.ARC code manager is missing or different.

### Build guide
See our [build guide to setup and build the repository.](docs/build.md)
