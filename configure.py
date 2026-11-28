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
import subprocess
import json

import ninja_syntax
import splat
import splat.scripts.split as split
from splat.segtypes.linker_entry import LinkerEntry

ROOT = Path(__file__).parent.resolve()
TOOLS_DIR = ROOT / "tools"
OUTDIR = "build"
CROSS = "mips-linux-gnu-"
LD_ARGS = f"-EL -T linkers/undefined_syms_auto.txt -T linkers/undefined_funcs_auto.txt -Map $mapfile -T $in -o $out"
LD_PATH = "linkers"

NINJA_RULES        = "rules.ninja"
NINJA_BUILD        = "build.ninja"
NINJA_MATCH_BUILD  = "matching.ninja"
NINJA_TARGET_BUILD = "objdiff.ninja"

# For multi-version support
CONFIG = {
    "WU" : { # WII_USA
        "VER"         : "WII - USA",
    },
    "WE"  : { # WII_EUR
        "VER"         : "WII - EUR",
    },
    "WJ" : { # WII_JAP
        "VER"         : "WII - JAP",
    },
    "2U" : { # PS2_USA
        "VER"         : "PS2 - USA",
        "EXE"         : "SLUS_218.99",
        "CONFIG_PATH" : "config/ps2_usa",
        "CONFIG_YAML" : "shsm_ps2_usa.yaml"
    },
    "2E" : { # PS2_EUR
        "VER"         : "PS2 - EUR",
        "EXE"         : "SLES_555.69",
        "CONFIG_PATH" : "config/ps2_eur",
        "CONFIG_YAML" : "shsm_ps2_eur.yaml"
    },
    "2J" : { # PS2_JAP
        "VER"         : "PS2 - JAP",
        "EXE"         : "SLPM_552.31",
        "CONFIG_PATH" : "config/ps2_jap",
        "CONFIG_YAML" : "shsm_ps2_jap.yaml"
    },
    "PU" : { # PSP_USA
        "VER"         : "PSP - USA",
    },
    "PE" : { # PSP_EUR
        "VER"         : "PSP - JAP",
    },
    "PJ" : { # PSP_JAP
        "VER"         : "PSP - JAP",
    }
}

CATEGORY_MAP = {
    "game": "Game",
    "data": "Data"
}

# ----------------------------------------
# TOOLS FLAGS
# ----------------------------------------

COMMON_INCLUDES = f"-Iinclude -Isrc/RenderWare/rwsdk/misc/inc -Isrc/RenderWare/rwsdk/src/plcore -Isrc/RenderWare/rwsdk/src -isystem include/sdk/ee -isystem include/sdk -isystem include/gcc -isystem include/gcc/gcc-lib"

CC_DIR = f"{TOOLS_DIR}/ee-gcc2.95.3-136/bin"
AS_DIR = f"{TOOLS_DIR}/ee-gcc2.95.2-273a/ee/bin"

COMPILER_OPT = "-O2"
COMPILER_FLAGS_CPP = "-fno-exceptions -G0"

COMPILE_CMD = f"{CC_DIR}/ee-gcc2953.exe -x c++ {COMPILER_FLAGS_CPP}"
COMPILE_CMD_SNAS = f"{AS_DIR}/ps2eeas.exe"

if sys.platform == "linux" or sys.platform == "linux2":
    COMPILE_CMD = f"tools/wibo {COMPILE_CMD}"
    COMPILE_CMD_SNAS = f"tools/wibo {COMPILE_CMD_SNAS}"

def clean(objdiff: bool = False):
    """
    Clean all products of the build process.
    """
    files_to_clean = [
        ".splache",
        ".ninja_log",
        NINJA_BUILD,
        NINJA_MATCH_BUILD,
        NINJA_RULES,
        NINJA_TARGET_BUILD
    ]
    for filename in files_to_clean:
        if os.path.exists(filename):
            os.remove(filename)

    shutil.rmtree("asm", ignore_errors=True)
    shutil.rmtree("build", ignore_errors=True)
    shutil.rmtree("linkers", ignore_errors=True)
    if objdiff:
        shutil.rmtree("target", ignore_errors=True)
        if os.path.exists("objdiff.json"):
            os.remove("objdiff.json")

def ninja_set_rules(platform: str):

    ninja_rules_file = ninja_syntax.Writer(open(NINJA_RULES, "w", encoding="utf-8"), width=9999)
    
    match platform:
        case "2U" | "2E" | "2J":
            ninja_rules_file.rule(
                "as",
                description="as $in",
                command=f"{CROSS}cpp $in -o  - | {CROSS}as -no-pad-sections -EL -march=5900 -mabi=eabi -Iinclude -o $out",
            )

            ninja_rules_file.rule(
                "cpp",
                description="cpp $in",
                command=f"{COMPILE_CMD} -c {COMMON_INCLUDES} $cflags $in -o $out && {CROSS}strip $out -N dummy-symbol-name",
            )
            
            ninja_rules_file.rule(
                "cpp_sn",
                description="cpp $in",
                command=f"{COMPILE_CMD} -S {COMMON_INCLUDES} $cflags $in -o $out",
            )
            
            ninja_rules_file.rule(
                "snas",
                description="ps2eeas $in",
                command=f"{COMPILE_CMD_SNAS} $cflags $in -o $out && {CROSS}strip $out -N dummy-symbol-name",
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
            
        case _:
            print("Version not supported!")
    
    ninja_rules_file.close()

def ps2_build_ninja_entry_add(ninja_file, comp_flags, as_flags, src_path, targ_path, seg_type):
    
    as_path = f"{os.path.splitext(targ_path)[0]}.s"
    
    match seg_type:
        case "asm" | "data" | "sdata" | "bss" | "sbss" | "rodata" | "databin" | "gcc_except_table" | "textbin" | "lit4":
            ninja_file.build(
                outputs=targ_path,
                rule="as",
                inputs=src_path,
                variables={
                    "cflags": f"{as_flags}"
                    }
                )
        case "c" | "cpp":
            ninja_file.build(
                outputs=as_path,
                rule="cpp_sn",
                inputs=src_path,
                variables={
                    "cflags": f"{comp_flags}"
                    }
                )
            ninja_file.build(
                outputs=targ_path,
                rule="snas",
                inputs=as_path,
                variables={
                    "cflags": f"{as_flags}"
                    }
                )
        case "bin":
            ninja_file.build(outputs=targ_path, rule="ld", inputs=src_path)
        case _:
            print(f"ERROR: Unsupported build segment type {seg.type}")
            sys.exit(1)

def ps2_build(linker_entries: List[LinkerEntry], objdiff_mode: bool, skip_checksum: bool, release: str):

    if objdiff_mode:
        
        ninja_file             = ninja_syntax.Writer(open(NINJA_MATCH_BUILD, "w", encoding="utf-8"), width=9999)
        ninja_diff_file        = ninja_syntax.Writer(open(NINJA_TARGET_BUILD, "w", encoding="utf-8"), width=9999)
        ninja_diff_file.include(NINJA_RULES)
        
        ninja_nonmatching_file = ninja_syntax.Writer(open(NINJA_BUILD, "w", encoding="utf-8"), width=9999)
        ninja_nonmatching_file.include(NINJA_RULES)
        
    else:
        ninja_file = ninja_syntax.Writer(open(NINJA_BUILD, "w", encoding="utf-8"), width=9999)
    
    ninja_file.include(NINJA_RULES)
    
    ninja_set_rules(release)
    
    built_match_objects = []
    built_objdiff_objects = []
    
    for entry in linker_entries:
        seg = entry.segment

        if seg.type[0] == "." or entry.object_path is None:
            continue
        
        src_path = str(entry.src_paths[0])
        obj_path = str(entry.object_path)
        
        # Matching file
        ps2_build_ninja_entry_add(ninja_file, COMPILER_OPT, COMPILER_OPT, src_path, obj_path, seg.type)
        
        built_match_objects.add(obj_path)
        
        if objdiff_mode and not "vutext" in obj_path and not "vudata" in obj_path and not seg.type == "bin":
            target_path = re.sub(r"^build", r"target", obj_path)
            working_path = re.sub(r"^src", r"asm", src_path)
            working_path = re.sub(r"\.cpp", r".s", working_path)
            working_path = re.sub(r"\.c", r".s", working_path)
            
            p = entry.src_paths[0]
            ps = str(p)
            
            if re.search(r"^asm.(data.)?sce", src_path):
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
                "base_path": obj_path,
                "target_path": target_path,
                "metadata": {
                    "progress_categories": categories,
                    "source_path": str(p) if seg.type == "c" or seg.type == "cpp" else None
                }
            }
            
            built_objdiff_objects.append(unit)
            
            # Objdiff working file
            ps2_build_ninja_entry_add(ninja_nonmatching_file, f"{COMPILER_OPT} -DSKIP_ASM -DNON_MATCHING", COMPILER_OPT, src_path, obj_path, seg.type)
            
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
    
    target_build = CONFIG[release]["EXE"]
    
    ninja_file.build(
        f"{OUTDIR}/{target_build}.elf",
        "ld",
        f"{LD_PATH}/{target_build}.ld",
        implicit=[
            str(obj) for obj in built_match_objects
            ],
        variables={
            "mapfile": f"{OUTDIR}/{target_build}.map"
            },
    )

    ninja_file.build(
        f"{OUTDIR}/{target_build}",
        "elf",
        f"{OUTDIR}/{target_build}.elf",
    )
    
    if not skip_checksum:
        ninja_file.build(
            f"{OUTDIR}/{target_build}.ok",
            "sha1sum",
            f"{CONFIG[release]["CONFIG_PATH"]}/checksum.sha1",
            implicit=[
                f"{OUTDIR}/{target_build}"
            ],
        )
    else:
        print("Skipping checksum.")

def main():
    parser = argparse.ArgumentParser(description="Configure the project")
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
        "version",
        help="Specify game version to decompile | W = Wii, 2 = PS2, P = PSP | U = USA, E = EUR, J = JAP",
        choices=["WU", "WE", "WJ", "2U", "2E", "2J", "PU", "PE", "PJ"]
    )
    args = parser.parse_args()
    
    do_skip_checksum = args.skip_checksum or False
    do_objects       = args.objdiff or False
    version          = args.version.upper()
    
    clean(do_objects)
    if args.only_clean:
        return
    
    match version:
            
        case "2U" | "2E" | "2J":
            
            print(f"{CONFIG[version]["VER"]} | Selected")
            split.main([Path(f"{CONFIG[version]["CONFIG_PATH"]}/{CONFIG[version]["CONFIG_YAML"]}")],
            modes="all", verbose=False, make_full_disasm_for_code=do_objects)
            
            ps2_build(split.linker_writer.entries, do_objects, do_skip_checksum, version)
            
        case "PU" | "PE" | "PJ" | "WU" | "WE" | "WJ":
            print(f"{CONFIG[version]["VER"]} | Selected")
            print("Unsupported!")
            
        case _:
            print("No version selected!")
    
    if do_objects:
        subprocess.call(["ninja", "-f", NINJA_TARGET_BUILD])

if __name__ == "__main__":
    main()
