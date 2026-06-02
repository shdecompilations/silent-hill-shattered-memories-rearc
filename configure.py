"""
Configure the project for building.
"""
#! /usr/bin/env python3
import argparse
import os
import shutil
import sys
import re
from pathlib import Path
from typing import Dict, List, Set, Union
from enum import IntFlag

import ninja_syntax
import splat
import splat.scripts.split as split
from splat.segtypes.linker_entry import LinkerEntry

ROOT = Path(__file__).parent.resolve()
TOOLS_DIR = ROOT / "tools"
OUTDIR = "build"
CROSS = "mips-linux-gnu-"
LD_ARGS = f"-EL -T linkers/undefined_syms_auto.txt -T linkers/undefined_funcs_auto.txt -Map $mapfile -T $in -o $out"

class platform():
    Wii = 0
    PS2 = 1
    PSP = 2

class region():
    USA = 0
    EUR = 1
    JAP = 2

class config_option():
    PATH = 0
    EXE = 1
    CONFIG = 2

CONFIGS = [
    [ #WII_USA
    ],
    [ #WII_EUR
    ],
    [ #WII_JAP
    ],
], [
    [ #PS2_USA
    Path("config/ps2_usa/shsm_ps2_usa.yaml"),
    "SLUS_218.99",
    "config/ps2_usa"
    ],
    [ #PS2_EUR
    Path("config/ps2_eur/shsm_ps2_eur.yaml"),
    "SLES_555.69",
    "config/ps2_eur"
    ],
    [ #PS2_JAP
    Path("config/ps2_jap/shsm_ps2_jap.yaml"),
    "SLPM_552.31",
    "config/ps2_jap"
    ]
], [
    [ #PSP_USA
    ],
    [ #PSP_EUR
    ],
    [ #PSP_JAP
    ]
]

CATEGORY_MAP = {
    "game": "Game",
    "data": "Data",
    "FGDK3": "Engine"
}

RW_INCLUDES = "-Isrc/RenderWare/rwsdk/misc/inc -Isrc/RenderWare/rwsdk/src/plcore -Isrc/RenderWare/rwsdk/src"

COMMON_INCLUDES = f"-Iinclude {RW_INCLUDES} -isystem include/sdk/ee -isystem include/sdk -isystem include/gcc -isystem include/gcc/gcc-lib"

CC_DIR = f"{TOOLS_DIR}/ee-gcc2.95.3-136/bin"

#The game likely just uses C++ for both C and C++ files, but for the moment I will keep this
COMPILER_FLAGS_C   = "-g0"
COMPILER_FLAGS_CPP = "-g0 -fno-exceptions -G0"

COMPILE_CMD_C = (
    f"{CC_DIR}/ee-gcc.exe -c -x c {COMPILER_FLAGS_C}"
)
COMPILE_CMD_CPP = (
    f"{CC_DIR}/ee-gcc.exe -c -x c++ {COMPILER_FLAGS_CPP}"
)

if sys.platform == "linux" or sys.platform == "linux2":
    COMPILE_CMD_C = f"tools/wibo {COMPILE_CMD_C}"
    COMPILE_CMD_CPP = f"tools/wibo {COMPILE_CMD_CPP}"

def clean():
    """
    Clean all products of the build process.
    """
    files_to_clean = [
        ".splache",
        ".ninja_log",
        "build.ninja"
    ]
    for filename in files_to_clean:
        if os.path.exists(filename):
            os.remove(filename)

    shutil.rmtree("asm", ignore_errors=True)
    shutil.rmtree("build", ignore_errors=True)
    shutil.rmtree("linkers", ignore_errors=True)

UNCOMPATIBLE_SN_AS_SPLITS = [
]

COMPLETED_SPLITS = [
]

def ninja_build(linker_entries: List[LinkerEntry], objdiff_mode: bool, skip_checksum: bool, use_sn_as: bool = False):

    if objdiff_mode:
        ninja_file             = ninja_syntax.Writer(open("matching.ninja", "w", encoding="utf-8"), width=9999)
        ninja_diff_file        = ninja_syntax.Writer(open("objdiff.ninja", "w", encoding="utf-8"), width=9999)
        ninja_diff_file.include("rules.ninja")
        ninja_nonmatching_file = ninja_syntax.Writer(open("build.ninja", "w", encoding="utf-8"), width=9999)
        ninja_nonmatching_file.include("rules.ninja")
    else:
        ninja_file = ninja_syntax.Writer(open("build.ninja", "w", encoding="utf-8"), width=9999)
    
    ninja_file.include("rules.ninja")
    
    ninja_rules_file = ninja_syntax.Writer(open("rules.ninja", "w", encoding="utf-8"), width=9999)
    
    ninja_rules_file.rule(
        "as",
        description="as $in",
        command=f"cpp $in -o  - | {CROSS}as -no-pad-sections -EL -march=5900 -mabi=eabi -Iinclude -o $out",
    )

    ninja_rules_file.rule(
        "cc",
        description="cc $in",
        command=f"{COMPILE_CMD_C} {COMMON_INCLUDES} $cflags $in -o $out && {CROSS}strip $out -N dummy-symbol-name",
    )

    ninja_rules_file.rule(
        "cpp",
        description="cpp $in",
        command=f"{COMPILE_CMD_CPP} {COMMON_INCLUDES} $cflags $in -o $out && {CROSS}strip $out -N dummy-symbol-name",
    )

    ninja_rules_file.rule(
        "ld",
        description="link $out",
        command=f"{CROSS}ld {LD_ARGS}",
    )

    ninja_rules_file.rule(
        "sha1sum",
        description="sha1sum $in",
        command="sha1sum -c $in && touch $out",
    )

    ninja_rules_file.rule(
        "elf",
        description="elf $out",
        command=f"{CROSS}objcopy $in $out -O binary",
    )
    
    built_match_objects: Set[Path] = set()
    built_objdiff_objects = []
    
    for entry in linker_entries:
        seg = entry.segment

        if seg.type[0] == ".":
            continue

        if entry.object_path is None:
            continue
        
        split_optimization = "-O2"
        
        split_state = ""
        
        if use_sn_as:
            split_state = "-snas"
            for split in UNCOMPATIBLE_SN_AS_SPLITS:
                if split == str(entry.src_paths[0]):
                    split_state = ""
                    break
        else:
            for split in COMPLETED_SPLITS:
                if split == str(entry.src_paths[0]):
                    split_state = "-snas"
                    break
        
        # Matching file
        match seg.type:
            case "asm" | "data" | "sdata" | "bss" | "sbss" | "rodata" | "databin" | "gcc_except_table" | "textbin" | "lit4":
                ninja_file.build(outputs=str(entry.object_path), rule="as", inputs=str(entry.src_paths[0]), variables={ "cflags": f"{split_optimization}"} )
            case "c":
                ninja_file.build(outputs=str(entry.object_path), rule="cc", inputs=str(entry.src_paths[0]), variables={ "cflags": f"{split_optimization} {split_state}" } )
            case "cpp":
                ninja_file.build(outputs=str(entry.object_path), rule="cpp", inputs=str(entry.src_paths[0]), variables={ "cflags": f"{split_optimization} {split_state}" } )
            case "bin":
                ninja_file.build(outputs=str(entry.object_path), rule="ld", inputs=str(entry.src_paths[0]))
            case _:
                print(f"ERROR: Unsupported build segment type {seg.type}")
                sys.exit(1)
        
        built_match_objects.add(entry.object_path)
        
        if objdiff_mode and not "vutext" in str(entry.object_path) and not "vudata" in str(entry.object_path):
            target_path = re.sub(r"^build", r"target", str(entry.object_path))
            working_path = re.sub(r"^src", r"asm", str(entry.src_paths[0]))
            working_path = re.sub(r"\.cpp", r".s", working_path)
            working_path = re.sub(r"\.c", r".s", working_path)
            
            p = entry.src_paths[0]
            ps = str(p)
            
            if re.search(r"^asm.(data.)?sce", str(entry.src_paths[0])):
                continue

            if re.search(r"^asm", str(p)):
                name = re.sub(r"\.s$", "", str(entry.src_paths[0].relative_to(f"{p.root}asm")))
            else:
                # Raw string required to avoid bad escape sequence warning in Python 3.12
                name = re.sub(r"\.cpp$", "", str(entry.src_paths[0].relative_to(f"{p.root}src")))
                name = re.sub(r"\.c$", "", name)
            
            categories = []
            
            if "src/" in ps:
                if "SH1R" in ps:
                    categories = ["game"]
            elif "asm/data" in ps:
                categories = ["data"]
            
            unit = {
                "name": name,
                "base_path": str(entry.object_path),
                "target_path": target_path,
                "metadata": {
                    "progress_categories": categories,
                    "source_path": str(p) if seg.type == "c" or seg.type == "cpp" else None
                }
            }
            
            built_objdiff_objects.append(unit)
            
            # Objdiff working file
            match seg.type:
                case "asm" | "data" | "sdata" | "bss" | "sbss" | "rodata" | "databin" | "gcc_except_table" | "textbin" | "lit4":
                    ninja_nonmatching_file.build(outputs=str(entry.object_path), rule="as", inputs=str(entry.src_paths[0]), variables={ "cflags": split_optimization } )
                case "c":
                    ninja_nonmatching_file.build(outputs=str(entry.object_path), rule="cc", inputs=str(entry.src_paths[0]), variables={ "cflags": f"{split_optimization} -DSKIP_ASM -DNON_MATCHING" } )
                case "cpp":
                    ninja_nonmatching_file.build(outputs=str(entry.object_path), rule="cpp", inputs=str(entry.src_paths[0]), variables={ "cflags": f"{split_optimization} -snas -DSKIP_ASM -DNON_MATCHING" } )
            
            # Objdiff target file
            ninja_diff_file.build(outputs=target_path, rule="as", inputs=working_path)
            
    
    if objdiff_mode:
        objdiff = {
            "custom_make": "ninja",
            "custom_args": [],
            "build_target": False,
            "build_base": False,
            "units": built_objdiff_objects,
            "progress_categories": [ {"id": id, "name": name} for id, name in CATEGORY_MAP.items() ]
        }
        with open("objdiff.json", "w", encoding="utf-8") as f:
            json.dump(objdiff, f, indent=2)
    
    ninja_file.build(
        PRE_ELF_PATH,
        "ld",
        LD_PATH,
        implicit=[str(obj) for obj in built_match_objects],
        variables={"mapfile": MAP_PATH},
    )

    ninja_file.build(
        ELF_PATH,
        "elf",
        PRE_ELF_PATH,
    )
    
    if not skip_checksum:
        ninja_file.build(
            ELF_PATH + ".ok",
            "sha1sum",
            f"{CONFIG_PATH}/checksum.sha1",
            implicit=[ELF_PATH],
        )
    else:
        print("Skipping checksum step")

COMMENT_PART = r"\/\* (.+) ([0-9A-Z]{2})([0-9A-Z]{2})([0-9A-Z]{2})([0-9A-Z]{2}) \*\/"
INSTRUCTION_PART = r"(\b(vadda\.xyz)\b.*)"
OPCODE_PATTERN = re.compile(f"{COMMENT_PART}  {INSTRUCTION_PART}")

PROBLEMATIC_FUNCS = {
}

def replace_instructions_with_opcodes(asm_folder: Path) -> None:
    nm_folder = ROOT / asm_folder / "nonmatchings"
    for p in nm_folder.rglob("*.s"):
        
        if p.stem not in PROBLEMATIC_FUNCS:
            continue
        
        with p.open("r") as file:
            content = file.read()

        if re.search(OPCODE_PATTERN, content):
            # Reference found
            # Embed the opcode, we have to swap byte order for correct endianness
            content = re.sub(
                OPCODE_PATTERN,
                r"/* \1 \2\3\4\5 */  .word      0x\5\4\3\2 /* \6 */",
                content,
            )

            # Write the updated content back to the file
            with p.open("w") as file:
                file.write(content)

def main():
    parser = argparse.ArgumentParser(description="Configure the project")
    parser.add_argument(
        "-c",
        "--clean",
        help="Clean artifacts and build",
        action="store_true",
    )
    parser.add_argument(
        "-C",
        "--only-clean",
        help="Only clean artifacts",
        action="store_true",
    )
    parser.add_argument(
        "-s",
        "--skip-checksum",
        help="Skip the checksum step",
        action="store_true",
    )
    parser.add_argument(
        "-diff",
        "--objdiff",
        help="Create Objdiff's configuration and compiles target object files. Note: the game can still be fully compilable as matching file by using \'ninja -f matching.ninja\'",
        action="store_true",
    )
    parser.add_argument(
        "-sn_as",
        "--sn_assembler",
        help="Build the entire game and engine using the alternative SN Assembler",
        action="store_true",
    )
    parser.add_argument(
        "version",
        help="Specify game version to decompile | W = Wii, 2 = PS2, P = PSP | U = USA, E = EUR, J = JAP",
        choices=["W-U", "W-E", "W-J", "2-U", "2-E", "2-J", "P-U", "P-E", "P-J"]
    )
    args = parser.parse_args()
    
    do_clean = (args.clean or args.only_clean) or False
    do_skip_checksum = args.skip_checksum or False
    use_sn_as        = args.sn_assembler or False
    do_objects       = args.objdiff or False
    
    if do_clean:
        clean()
        if args.only_clean:
            return

    global BASENAME
    global CONFIG_PATH
    global LD_PATH
    global ELF_PATH
    global MAP_PATH
    global PRE_ELF_PATH
    
    match args.version:
        case "W-U":
            print("Wii - USA | Selected")
            print("Unsupported!")
        case "W-E":
            print("Wii - EUR | Selected")
            print("Unsupported!")
        case "W-J":
            print("Wii - JAP | Selected")
            print("Unsupported!")
        case "2-U":
            print("PS2 - USA | Selected")
            BASENAME = CONFIGS[platform.PS2][region.USA][config_option.EXE]
            CONFIG_PATH = CONFIGS[platform.PS2][region.USA][config_option.CONFIG]
            split.main([CONFIGS[platform.PS2][region.USA][config_option.PATH]], modes="all", verbose=False, make_full_disasm_for_code=do_objects)
        case "2-E":
            print("PS2 - EUR | Selected")
            BASENAME = CONFIGS[platform.PS2][region.EUR][config_option.EXE]
            CONFIG_PATH = CONFIGS[platform.PS2][region.EUR][config_option.CONFIG]
            split.main([CONFIGS[platform.PS2][region.EUR][config_option.PATH]], modes="all", verbose=False, make_full_disasm_for_code=do_objects)
        case "2-J":
            print("PS2 - JAP | Selected")
            BASENAME = CONFIGS[platform.PS2][region.JAP][config_option.EXE]
            CONFIG_PATH = CONFIGS[platform.PS2][region.JAP][config_option.CONFIG]
            split.main([CONFIGS[platform.PS2][region.JAP][config_option.PATH]], modes="all", verbose=False, make_full_disasm_for_code=do_objects)
        case "P-U":
            print("PSP - USA | Selected")
            print("Unsupported!")
        case "P-E":
            print("PSP - EUR | Selected")
            print("Unsupported!")
        case "P-J":
            print("PSP - JAP | Selected")
            print("Unsupported!")
        case _:
            print("No version selected!")
    
    LD_PATH = f"linkers/{BASENAME}.ld"
    ELF_PATH = f"{OUTDIR}/{BASENAME}"
    MAP_PATH = f"{OUTDIR}/{BASENAME}.map"
    PRE_ELF_PATH = f"{OUTDIR}/{BASENAME}.elf"
    
    if do_objects:
        subprocess.call(["ninja", "-f", "objdiff.ninja"])
    
    if "2" in args.version:
        linker_entries = split.linker_writer.entries
        ninja_build(linker_entries, do_objects, do_skip_checksum, use_sn_as)
    
    #if use_sn_as:
    #    replace_instructions_with_opcodes(split.config["options"]["asm_path"])

if __name__ == "__main__":
    main()
