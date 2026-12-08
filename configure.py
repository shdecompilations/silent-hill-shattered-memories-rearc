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

# For multi-version support
CONFIG = {
    "WU" : { # WII_USA
        "VER"                 : "WII - USA",
        "EXE"                 : "R5WEA4/sys/main.dol",
        "CONFIG_PATH"         : "config/wii_usa",
        "CONFIG_YAML"         : "shsm_wii_usa.yml",
        "CONFIG_SPLITS_STATE" : "shsm_wii_usa_splits_state.json"
    },
    "WE"  : { # WII_EUR
        "VER"                 : "WII - EUR",
    },
    "WJ" : { # WII_JAP
        "VER"                 : "WII - JAP",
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

ROOT = Path(__file__).parent.resolve()
TOOLS_DIR = ROOT / "tools"
OUTDIR = "build"
MIPS_CROSS = TOOLS_DIR / "binutils" / "mips" / "mips-linux-gnu-"
PPC_CROSS = TOOLS_DIR / "binutils" / "ppc" / "powerpc-eabi-"
TARGET_PATH = "target"
ASSEMBLY_PATH = "asm"
SRC_PATH = "SH1R"

if sys.platform in ["linux", 'linux2']:
    PYTHON = "python3"
    DTK = TOOLS_DIR / "dtk"
elif sys.platform == "win32":
    PYTHON = "python"
    DTK = TOOLS_DIR / "dtk.exe"

NINJA_RULES        = "rules.ninja"
NINJA_BUILD        = "build.ninja"
NINJA_MATCH_BUILD  = "matching.ninja"
NINJA_TARGET_BUILD = "objdiff.ninja"

COMMON_INCLUDES = f"-Iinclude -ISH1R/code/game -ISH1R/game/libs/rwsdk/misc/inc -ISH1R/game/libs/rwsdk/src/plcore -ISH1R/game/libs/rwsdk/src"

CC = f"{TOOLS_DIR}/ee-gcc2.95.3-136/bin/ee-gcc2953.exe"
SNAS = f"{TOOLS_DIR}/ee-gcc2.95.2-273a/ee/bin/ps2eeas.exe"

COMPILER_OPT = "-O2"
COMPILER_FLAGS_CPP = "-x c++ -fno-exceptions -G0"

if sys.platform == "linux" or sys.platform == "linux2":
    CC = f"tools/wibo {CC}"
    SNAS = f"tools/wibo {SNAS}"

LD_ARGS = f"-EL -T linkers/undefined_syms_auto.txt -T linkers/undefined_funcs_auto.txt -Map $mapfile -T $in -o $out"
LD_PATH = "linkers"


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

    shutil.rmtree(ASSEMBLY_PATH, ignore_errors=True)
    shutil.rmtree(OUTDIR, ignore_errors=True)
    shutil.rmtree(LD_PATH, ignore_errors=True)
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
                command=f"{MIPS_CROSS}as -no-pad-sections -EL -march=5900 -mabi=eabi -Iinclude -o $out $in",
            )

            ninja_rules_file.rule(
                "cpp",
                description="cpp $in",
                command=f"{CC} {COMPILER_FLAGS_CPP} -c {COMMON_INCLUDES} $cflags $in -o $out && {MIPS_CROSS}strip $out -N dummy-symbol-name",
            )
            
            ninja_rules_file.rule(
                "cpp_sn",
                description="cpp $in",
                command=f"{CC} {COMPILER_FLAGS_CPP} -S {COMMON_INCLUDES} $cflags $in -o $out",
            )
            
            ninja_rules_file.rule(
                "snas",
                description="ps2eeas $in",
                command=f"{SNAS} $cflags $in -o $out && {MIPS_CROSS}strip $out -N dummy-symbol-name",
            )

            ninja_rules_file.rule(
                "ld",
                description="link $out",
                command=f"{MIPS_CROSS}ld {LD_ARGS}",
            )

            ninja_rules_file.rule(
                "sha1sum",
                description="sha1sum $in",
                command="sha1sum -c $in && touch $out",
            )

            ninja_rules_file.rule(
                "elf",
                description="elf $out",
                command=f"{MIPS_CROSS}objcopy $in $out -O binary",
            )
            
        case "WU" | "WE" | "WJ":
                
                
            ninja_rules_file.rule(
                "sha1sum",
                description="sha1sum $in",
                command="sha1sum -c $in && touch $out",
            )
                
        case _:
            print("Version not supported!")
    
    ninja_rules_file.close()

def ps2_build_ninja_entry_add(ninja_file, comp_flags, as_flags, src_path, targ_path, seg_type):
    
    
    match seg_type:
        case "asm" | "asmtu" | "data" | "sdata" | "bss" | "sbss" | "rodata" | "databin" | "gcc_except_table" | "textbin" | "lit4":
            ninja_file.build(
                outputs=targ_path,
                rule="as",
                inputs=src_path,
                variables={
                    "cflags": f"{as_flags}"
                    }
                )
        case "c" | "cpp":
            as_path = f"{os.path.splitext(targ_path)[0]}.s"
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
    
    build_objects = []
    build_objdiff_objects = []
    
    for entry in linker_entries:
        seg = entry.segment

        if seg.type[0] == "." or entry.object_path is None:
            continue
        
        src_path = str(entry.src_paths[0])
        obj_path = str(entry.object_path)
        
        # Matching file
        ps2_build_ninja_entry_add(ninja_file, COMPILER_OPT, COMPILER_OPT, src_path, obj_path, seg.type)
        
        build_objects.append(obj_path)
        
        if objdiff_mode and not obj_path in ["vutext", "vudata"] and not seg.type == "bin":
            
            name = entry.src_paths[0]
            
            if name.is_relative_to(Path(ASSEMBLY_PATH, "data", "Sony")) or name.is_relative_to(Path(ASSEMBLY_PATH, "Sony")):
                continue
            
            working_path = name
            
            if name.is_relative_to(SRC_PATH):
                working_path = Path(ASSEMBLY_PATH) / name.with_suffix(".s").relative_to(SRC_PATH)
            
            working_path = str(working_path)
            
            name = name.with_suffix("")
            target_path = str(Path(TARGET_PATH) / entry.object_path.relative_to("build", walk_up=True))
            categories = []
            
            
            if name.is_relative_to(ASSEMBLY_PATH):
                name = Path(SRC_PATH) / name.relative_to(ASSEMBLY_PATH)
                if name.is_relative_to(Path(ASSEMBLY_PATH, "data")):
                    categories.append("data")
                else:
                    categories.append("game")
                
            else:
                categories.append("game")
            
            
            unit = {
                "name": str(name),
                "base_path": obj_path,
                "target_path": target_path,
                "metadata": {
                    "progress_categories": categories,
                    "source_path": src_path if seg.type == "c" or seg.type == "cpp" else None
                }
            }
            
            build_objdiff_objects.append(unit)
            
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
            "units": build_objdiff_objects,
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
            obj for obj in build_objects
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

def wii_build(config_json_path: str, splits_state_path: str, objdiff_mode: bool, skip_checksum: bool, release: str):
    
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
    
    build_objects = []
    build_objdiff_objects = []
    appended = False
    
    
    dtk_data = json.load(open(config_json_path, "r", encoding="utf-8"))
    splits_data = json.load(open(splits_state_path, "r", encoding="utf-8"))
    
    # Adds autogenerated objects
    for unit in dtk_data["units"]:
        
        if unit["autogenerated"]:
            
            build_objects.append(unit["object"])
    
    
    
    #for section in splits_data:
    #    
    #    for objects in section["objects"]:
    #        
    #        appended = False
    #        
    #        for unit in dtk_data["units"]:
    #            
    #            if not unit["autogenerated"]:
    #                
    #                match objects["state"]:
    #                    
    #                    case 0: # No work has been done.
    #                        build_objects.append(unit["object"])
    #                        
    #                    case 1: # Work has been done and implemented, but the file is not completed/ready to link.
    #                        build_objects.append(unit["object"])
    #                        
    #                    case 2: # The split is completed and matching.
    #                        build_objects.append(unit["object"]) # temp
    #                
    #                appended = True
    #                break
    #            else:
    #                build_objects.append(unit["object"])
    #                appended = True
    #                break
    #        
    #        if appended:
    #            continue
    
    print(build_objects)

def download_call(path: str, cmd: str, tag: str):
    subprocess.call([PYTHON, "tools/download_tool.py", cmd, path, "--tag", tag])
    
def download_required_tools(version: str):
    
    if sys.platform in ["linux", 'linux2']:
        if Path(f"{TOOLS_DIR}/wibo").exists() == False:
            subprocess.call([PYTHON, "tools/download_tool.py", "wibo", f"{TOOLS_DIR}/wibo", "--tag", "1.2.0"])
        else:
            print("Wibo is already downloaded!")
    
    match version:
        case "2U" | "2E" | "2J":
            if not Path("tools/ee-gcc2.95.3-136").exists():
                download_call("compilers", "tools/ee-gcc2.95.3-136", "3.01")
            else:
                print("EE-GCC 2.95.3 (SN BUILD v1.36) (Game compiler) is already downloaded!")
            
            if not Path("tools/ee-gcc2.95.2-273a").exists():
                download_call("compilers", "tools/ee-gcc2.95.3-136", "2.0")
            else:
                print("EE-GCC 2.95.2 (SN BUILD v2.73a) (Game assembler) is already downloaded!")
            
            if not Path("tools/binutils/mips").exists():
                download_call("mips_binutils", "tools/binutils/mips", "2.45")
            else:
                print("Binutils (MIPS) is already downloaded!")
            
        case "PU" | "PE" | "PJ":
            if not Path("tools/binutils/mips").exists():
                download_call("mips_binutils", "tools/binutils/mips", "2.45")
            else:
                print("Binutils (MIPS) is already downloaded!")
                
            print("PSP is not supported at the moment!")
            return
        case "WU" | "WE" | "WJ":
            if not Path(DTK).exists():
                download_call("dtk", DTK, "v1.9.1")
            else:
                print("DTK is already downloaded!")
            
            if not Path("tools/wii_compiler").exists():
                download_call("compilers", "tools/wii_compiler", "wii")
            else:
                print("Wii compiler is already downloaded!")
            
            if not Path("tools/binutils/ppc").exists():
                download_call("ppc_binutils", "tools/binutils/ppc", "2.42-2")
            else:
                print("Binutils (PPC) is already downloaded!")
            print("Wii is not supported at the moment!")
            return

def main():
    parser = argparse.ArgumentParser(description="Configure the project")
    parser.add_argument(
        "-C",
        "--clean-only",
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
        "-d",
        "--download",
        help="bottom text",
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
        nargs="?",
        help="Specify game version to decompile | W = Wii, 2 = PS2, P = PSP | U = USA, E = EUR, J = JAP",
        choices=["WU", "WE", "WJ", "2U", "2E", "2J", "PU", "PE", "PJ"],
        default=None
    )
    args = parser.parse_args()
    
    do_skip_checksum = args.skip_checksum or False
    do_objects       = args.objdiff or False
    version          = args.version.upper() if args.version != None else None
    
    
    if args.download:
        download_required_tools(version)
        return
    
    clean(do_objects)
    if args.clean_only:
        return
    
    match version:
        
        case "WU":
            print(f"{CONFIG[version]["VER"]} | Selected")
            subprocess.call([DTK, "dol", "split", f"{CONFIG[version]["CONFIG_PATH"]}/{CONFIG[version]["CONFIG_YAML"]}", OUTDIR])
            wii_build(f"{OUTDIR}/config.json",  f"{CONFIG[version]["CONFIG_PATH"]}/{CONFIG[version]["CONFIG_SPLITS_STATE"]}", do_objects, do_skip_checksum, version)
            print("NOT WORKING (WIP)!")
            
        case "2U" | "2E" | "2J":
            
            print(f"{CONFIG[version]["VER"]} | Selected")
            split.main([Path(f"{CONFIG[version]["CONFIG_PATH"]}/{CONFIG[version]["CONFIG_YAML"]}")],
            modes="all", verbose=False, make_full_disasm_for_code=do_objects)
            
            ps2_build(split.linker_writer.entries, do_objects, do_skip_checksum, version)
            
        case "PU" | "PE" | "PJ" | "WE" | "WJ":
            print(f"{CONFIG[version]["VER"]} | Selected")
            print("Unsupported!")
            
        case _:
            print("No version selected!")
    
    if do_objects:
        subprocess.call(["ninja", "-f", NINJA_TARGET_BUILD])
        

if __name__ == "__main__":
    main()
