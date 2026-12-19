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

# ----------------------------------------
# TOOLS FLAGS
# ----------------------------------------

USE_WIBO = False
if sys.platform in ["linux", "linux2", "darwin"]:
    PYTHON = "python3"
    EXE = ""
    USE_WIBO = True
elif sys.platform == "win32":
    PYTHON = "python"
    EXE = ".exe"

ROOT          = Path(__file__).parent.resolve()
TOOLS_DIR     = ROOT / "tools"
CONFIG_DIR    = Path("config")
OUTDIR        = Path("build")
SRC_PATH      = Path("SH1R")


MIPS_CROSS    = TOOLS_DIR / "binutils" / "mips" / "mips-linux-gnu-"
PPC_CROSS     = TOOLS_DIR / "binutils" / "ppc" / "powerpc-eabi-"
WIBO          = TOOLS_DIR / "wibo"
DTK           = TOOLS_DIR / f"dtk{EXE}"
OBJDIFF       = TOOLS_DIR / f"objdiff-cli{EXE}"


NINJA_RULES        = "rules.ninja"
NINJA_BUILD        = "build.ninja"
NINJA_MATCH_BUILD  = "matching.ninja"
NINJA_TARGET_BUILD = "objdiff.ninja"

COMMON_INCLUDES = f"-Iinclude -ISH1R/code/game -ISH1R/code/game/libs/rwsdk/plugins -ISH1R/code/game/libs/rwsdk/misc/inc -ISH1R/code/game/libs/rwsdk/src/plcore -ISH1R/code/game/libs/rwsdk/src"

MW_WII_PATH = TOOLS_DIR / "wii_compiler" / "Wii" / "1.0"
MW_WII_LD   = str(MW_WII_PATH / "mwldeppc.exe")
MW_WII      = str(MW_WII_PATH / "mwcceppc.exe")

WII_COMPILER_OPT = "-O4"
WII_COMPILER_FLAGS_CPP = "-nodefaults -proc gekko -align powerpc -lang=c++ -RTTI off -fp hardware -func_align 4"

PS2_CC = str(TOOLS_DIR / "ee-gcc2.95.3-136" / "bin" / "ee-gcc2953.exe")
SNAS   = str(TOOLS_DIR / "ee-gcc2.95.2-273a" / "ee" / "bin" / "ps2eeas.exe")

PS2_COMPILER_OPT = "-O2"
PS2_COMPILER_FLAGS_CPP = "-x c++ -fno-exceptions -G0 -DPLAT_PS2 -DPLAT_BUGS"

if USE_WIBO == True:
    PS2_CC    = f"{WIBO} {PS2_CC}"
    SNAS      = f"{WIBO} {SNAS}"
    MW_WII    = f"{WIBO} {MW_WII}"
    MW_WII_LD = f"{WIBO} {MW_WII_LD}"

LD_ARGS = f"-EL -T $linkerpath/undefined_syms_auto.txt -T $linkerpath/undefined_funcs_auto.txt -Map $mapfile -T $in -o $out"

# ----------------------------------------
# RELEASE INFORMATION
# ----------------------------------------

# For multi-version support
CONFIG = {
    "WU" : { # WII_USA
        "VER"                 : "WII - USA",
        "EXE"                 : "R5WEA4",
        "LABEL"               : "wii_usa",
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
        "LABEL"       : "ps2_usa",
        "CONFIG_YAML" : "shsm_ps2_usa.yaml"
    },
    "2E" : { # PS2_EUR
        "VER"         : "PS2 - EUR",
        "EXE"         : "SLES_555.69",
        "LABEL"       : "ps2_eur",
        "CONFIG_YAML" : "shsm_ps2_eur.yaml"
    },
    "2J" : { # PS2_JAP
        "VER"         : "PS2 - JAP",
        "EXE"         : "SLPM_552.31",
        "LABEL"       : "ps2_jap",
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
    "game": "Game"
}


ROOT = Path(__file__).parent.resolve()
TOOLS_DIR = ROOT / "tools"
OUTDIR = "build"
MIPS_CROSS = TOOLS_DIR / "binutils" / "mips" / "mips-linux-gnu-"
PPC_CROSS = TOOLS_DIR / "binutils" / "ppc" / "powerpc-eabi-"
TARGET_PATH = "target"
ASSEMBLY_PATH = "asm"
SRC_PATH = "SH1R"

if sys.platform in ["linux", "linux2", "darwin"]:
    PYTHON = "python3"
    DTK = TOOLS_DIR / "dtk"
    OBJDIFF = TOOLS_DIR / "objdiff-cli"
elif sys.platform == "win32":
    PYTHON = "python"
    DTK = TOOLS_DIR / "dtk.exe"
    OBJDIFF = TOOLS_DIR / "objdiff-cli.exe"

NINJA_RULES        = "rules.ninja"
NINJA_BUILD        = "build.ninja"
NINJA_MATCH_BUILD  = "matching.ninja"
NINJA_TARGET_BUILD = "objdiff.ninja"

COMMON_INCLUDES = f"-Iinclude -ISH1R/code/game -ISH1R/code/game/libs/rwsdk/plugins -ISH1R/code/game/libs/rwsdk/misc/inc -ISH1R/code/game/libs/rwsdk/src/plcore -ISH1R/code/game/libs/rwsdk/src"

MW_WII_PATH = f"{TOOLS_DIR}/wii_compiler/Wii/1.0"
MW_WII_LD = f"{MW_WII_PATH}/mwldeppc.exe"
MW_WII = f"{MW_WII_PATH}/mwcceppc.exe"

WII_COMPILER_OPT = "-O4"
WII_COMPILER_FLAGS_CPP = "-nodefaults -proc gekko -align powerpc -lang=c++ -RTTI off -fp hardware -func_align 4"

PS2_CC = f"{TOOLS_DIR}/ee-gcc2.95.3-136/bin/ee-gcc2953.exe"
SNAS = f"{TOOLS_DIR}/ee-gcc2.95.2-273a/ee/bin/ps2eeas.exe"

PS2_COMPILER_OPT = "-O2"
PS2_COMPILER_FLAGS_CPP = "-x c++ -fno-exceptions -G0 -DPLAT_PS2 -DPLAT_BUGS"

if sys.platform in ["linux", "linux2", "darwin"]:
    PS2_CC = f"tools/wibo {PS2_CC}"
    SNAS = f"tools/wibo {SNAS}"
    MW_WII = f"tools/wibo {MW_WII}"
    MW_WII_LD = f"tools/wibo {MW_WII_LD}"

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
    
    REGION = None
    
    match platform[1:2]:
        case "U":
            REGION = "-DVER_USA"
        case "E":
            REGION = "-DVER_EUR"
        case "J":
            REGION = "-DVER_JAP"
    
    ninja_rules_file.rule(
        "sha1sum",
        description="sha1sum $in",
        command=f"{DTK} shasum -c $in -o $out",
    )
    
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
                command=f"{PS2_CC} {PS2_COMPILER_FLAGS_CPP} {REGION} -c {COMMON_INCLUDES} $cflags $in -o $out && {MIPS_CROSS}strip $out -N dummy-symbol-name",
            )
            
            ninja_rules_file.rule(
                "cpp_sn",
                description="cpp $in",
                command=f"{PS2_CC} {PS2_COMPILER_FLAGS_CPP} {REGION} -S {COMMON_INCLUDES} $cflags $in -o $out",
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
                "elf",
                description="elf $out",
                command=f"{MIPS_CROSS}objcopy $in $out -O binary",
            )
            
        case "WU" | "WE" | "WJ":
            
            ninja_rules_file.rule(
                name="mwcc",
                command=f"{MW_WII} $cflags {COMMON_INCLUDES} {REGION} -DPLAT_WII -MMD -c $in -o $basedir",
                description="MWCC $out"
            )
            ninja_rules_file.rule(
                "link",
                command=f"{MW_WII_LD} $ldflags -o $out @$out.rsp",
                description="link $out",
                rspfile="$out.rsp",
                rspfile_content="$in_newline"
            )
            ninja_rules_file.rule(
                "elf2dol",
                command=f"{DTK} elf2dol $in $out",
                description="dol $out",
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
    
    verData     = CONFIG[release]
    label       = verData["LABEL"]
    output      = OUTDIR / label
    exe_base    = str(output / verData["EXE"])
    target_path = output / "obj"
    asm_path    = output / "asm"
    
    for entry in linker_entries:
        seg = entry.segment

        if seg.type[0] == "." or entry.object_path is None:
            continue
        
        src_path = str(entry.src_paths[0])
        
        
        obj_path = str(entry.object_path)
        
        # Matching file
        ps2_build_ninja_entry_add(ninja_file, PS2_COMPILER_OPT, PS2_COMPILER_OPT, src_path, obj_path, seg.type)
        
        build_objects.append(obj_path)
        
        if objdiff_mode and not obj_path in ["vutext", "vudata"] and not seg.type == "bin":
            
            if seg.type == "asmtu":
                src_path = str(SRC_PATH / entry.src_paths[0].relative_to(asm_path, walk_up=True).with_suffix(".cpp"))
            
            name = Path(src_path)
            
            if name.is_relative_to(Path(asm_path, "data", "Sony")) or name.is_relative_to(Path(asm_path, "Sony")):
                continue
            
            working_path = name
            
            if name.is_relative_to(SRC_PATH):
                working_path = asm_path / name.with_suffix(".s").relative_to(SRC_PATH)
            
            working_path = str(working_path)
            
            name = name.with_suffix("")
            target_obj = str(target_path / entry.object_path.relative_to(output, walk_up=True))
            categories = []
            
            #if name.is_relative_to(ASSEMBLY_PATH):
            #    name = Path(SRC_PATH) / name.relative_to(ASSEMBLY_PATH)
            #    if name.is_relative_to(Path(ASSEMBLY_PATH, "data")):
            #        categories.append("data")
            #    else:
            #        categories.append("game")
            #    
            #else:
            #    categories.append("game")
            
            categories.append("game")
            
            
            unit = {
                "name": str(name),
                "base_path": obj_path,
                "target_path": target_obj,
                "metadata": {
                    "progress_categories": categories,
                    "source_path": src_path if seg.type == "c" or seg.type == "cpp" or seg.type == "asmtu" else None
                }
            }
            
            build_objdiff_objects.append(unit)
            
            # Objdiff working file
            ps2_build_ninja_entry_add(ninja_nonmatching_file, f"{PS2_COMPILER_OPT} -DSKIP_ASM -DNON_MATCHING", PS2_COMPILER_OPT, src_path, obj_path, "cpp" if seg.type == "asmtu" else seg.type)
            
            # Objdiff target file
            ninja_diff_file.build(outputs=target_obj, rule="as", inputs=working_path)
            
    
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
    
    exe_ok        = exe_base + ".ok"
    exe_elf       = exe_base + ".elf"
    exe_map       = exe_base + ".map"
    exe_ld_path   = str(Path(output / "linkers").as_posix())
    exe_ld        = str(output / "linkers" / verData["EXE"]) + ".ld"
    checksum_path = str(CONFIG_DIR / label / "checksum.sha1")
    
    target_build = CONFIG[release]["EXE"]
    
    ninja_file.build(
        exe_elf,
        "ld",
        exe_ld,
        implicit=[
            obj for obj in build_objects
            ],
        variables={
            "linkerpath": exe_ld_path,
            "mapfile": exe_map
            },
    )

    ninja_file.build(
        exe_base,
        "elf",
        exe_elf,
    )
    
    if not skip_checksum:
        ninja_file.build(
            exe_ok,
            "sha1sum",
            checksum_path,
            implicit=[
                exe_base
            ],
        )
    else:
        print("Skipping checksum.")

def wii_fix_path(path: Path, outdir: Path, target: int = 0):
    
    # Base example path: SH1R/Code/game/Objects/Effects/DynamicTrails.cpp
    
    match target:
        
        case 0:
            # Get DTK's prebuilt object file from source path.
            # Example: build/obj/SH1R/Code/game/Objects/Effects/DynamicTrails.o
            return str(outdir / "obj" / path.with_suffix(".o"))
            
        case 1:
            # Get target build path.
            # Example: build/SH1R/Code/game/Objects/Effects/DynamicTrails.o
            return str(outdir / path.with_suffix(".o"))
            
        case 2:
            # Get folder for target build file (Required for MWCC build).
            # Example: build/SH1R/Code/game/Objects/Effects
            return str(outdir / path.parent)
            
        case 3:
            # Get dependencies path.
            # Example build/SH1R/Code/game/Objects/Effects/DynamicTrails.d
            return str(outdir / path.with_suffix(".d"))
            
        case 4:
            # Get source path without extension (For Objdiff names) from object file.
            # Base example path: SH1R/Code/game/Objects/Effects/DynamicTrails.cpp
            # Example: SH1R/Code/game/Objects/Effects/DynamicTrails
            return str(path.with_suffix(""))

def wii_build_ninja_entry_add(ninja_file, comp_flags: str, src_path: Path, out_dir: Path, seg_type: str, region: str):
    
    full_targ_path = wii_fix_path(src_path, out_dir, 1)
    targ_path = wii_fix_path(src_path, out_dir, 2)
    dependencies_path = wii_fix_path(src_path, out_dir, 3)
    
    match region[1:2]:
        case "U":
            comp_flags += " -DVER_USA"
            
        case "E":
            comp_flags += " -DVER_EUR"
            
        case "J":
            comp_flags += " -DVER_JAP"
            
    match seg_type:
        case ".c" | ".cpp":
            ninja_file.build(
                outputs=full_targ_path,
                rule="mwcc",
                inputs=str(src_path),
                variables={
                    "cflags": comp_flags,
                    "basedir": targ_path,
                    "depfile": dependencies_path
                    }
                )
        case _:
            print(f"ERROR: Unsupported build segment type {seg.type}")
            sys.exit(1)

def wii_objdiff_unit(src_path: Path = None, target_obj: str = None, out_dir: Path = None, progress_cats: List[str] = [ "game" ], hide: bool = False, linked: bool = False):
    
    if target_obj == None or out_dir == None:
        print("Code is broken somewhere where `wii_objdiff_unit` is used.")
        sys.exit(1)
    
    unit_name = None
    work_obj = None
    src_file_path = None
    
    if src_path != None:
        unit_name = wii_fix_path(src_path, out_dir, 4)
        work_obj = wii_fix_path(src_path, out_dir, 1)
        src_file_path = str(src_path)
    else:
        unit_name = str(Path(target_obj).relative_to(out_dir / "obj", walk_up=True).with_suffix(""))
    
    objdiff_unit = {
        "name": unit_name,
        "base_path": work_obj,
        "target_path": target_obj,
        "metadata": {
            "progress_categories": progress_cats,
            "source_path": src_file_path,
            "auto_generated": hide,
            "complete": linked
        }
    }
    return objdiff_unit

def wii_build(config_json_path: str, splits_state_path: str, objdiff_mode: bool, skip_checksum: bool, release: str):
    
    if objdiff_mode:
        
        ninja_file             = ninja_syntax.Writer(open(NINJA_MATCH_BUILD, "w", encoding="utf-8"), width=9999)
        
        ninja_nonmatching_file = ninja_syntax.Writer(open(NINJA_BUILD, "w", encoding="utf-8"), width=9999)
        ninja_nonmatching_file.include(NINJA_RULES)
        
    else:
        ninja_file = ninja_syntax.Writer(open(NINJA_BUILD, "w", encoding="utf-8"), width=9999)
    
    ninja_file.include(NINJA_RULES)
    
    ninja_set_rules(release)
    
    # Objects or source files to build matching build.
    build_match_objects = []
    
    # Compiled source files.
    build_work_objects = []
    
    # Units to add in Objdiff
    objdiff_units = []
    
    dtk_data = json.load(open(config_json_path, "r", encoding="utf-8"))
    splits_data = json.load(open(splits_state_path, "r", encoding="utf-8"))
    
    verData   = CONFIG[release]
    label     = verData["LABEL"]
    output    = OUTDIR / label
    main_base = output / "main"
    
    # Adds objects
    for unit in dtk_data["units"]:
        
        if unit["autogenerated"]:
            build_match_objects.append(unit["object"])
            if objdiff_mode:
                objdiff_units.append(wii_objdiff_unit(target_obj = unit["object"], out_dir = output, hide = True, linked = False))
        else:
            for section in splits_data:
            
                for object in section["objects"]:
                    
                    if wii_fix_path(Path(object["file"]), output, 0) == unit["object"]:
                    
                        match object["state"]:
                            
                            case 0: # No work has been done.
                                if objdiff_mode:
                                    build_work_objects.append(None)
                                    objdiff_units.append(wii_objdiff_unit(target_obj = unit["object"], out_dir = output, progress_cats = section["progress_category"], linked = False))
                                build_match_objects.append(unit["object"])
                                
                            case 1: # Work has been done and implemented, but the file is not completed/ready to link.
                                if objdiff_mode:
                                    build_work_objects.append(Path(object["file"]))
                                    objdiff_units.append(wii_objdiff_unit(src_path = Path(object["file"]), target_obj = unit["object"], out_dir = output, progress_cats = section["progress_category"], linked = False))
                                build_match_objects.append(unit["object"])
                                
                            case 2: # The split is completed and matching.
                                if objdiff_mode:
                                    build_work_objects.append(Path(object["file"]))
                                    objdiff_units.append(wii_objdiff_unit(src_path = Path(object["file"]), target_obj = unit["object"], out_dir = output, progress_cats = section["progress_category"], linked = True))
                                    
                                    
                                build_match_objects.append(wii_fix_path(Path(object["file"]), output, 1))
    
    
    if objdiff_mode:
        for unit in build_work_objects:
            if unit == None:
                continue
            
            wii_build_ninja_entry_add(ninja_nonmatching_file, f"{WII_COMPILER_FLAGS_CPP} {WII_COMPILER_OPT}",
                                      unit, output, unit.suffix, release)
            
        objdiff = {
            "custom_make": "ninja",
            "custom_args": [],
            "build_target": False,
            "build_base": False,
            "units": objdiff_units,
            "progress_categories": [ {"id": id, "name": name} for id, name in CATEGORY_MAP.items() ]
        }
        with open("objdiff.json", "w", encoding="utf-8") as f:
            json.dump(objdiff, f, indent=2)
    
    main_dol      = str(main_base.with_suffix(".dol"))
    main_dolok    = str(main_base.with_suffix(".dol.ok"))
    main_elf      = str(main_base.with_suffix(".elf"))
    main_map      = str(main_base.with_suffix(".map"))
    lcf_script    = str(output / "ldscript.lcf")
    checksum_path = str(CONFIG_DIR / label / "checksum.sha1")
    
    ninja_file.build(
        outputs=main_elf,
        rule="link",
        inputs=build_match_objects,
        variables={"ldflags": f"-lcf {lcf_script} -map {main_map}"}
    )
    
    ninja_file.build(
        outputs=main_dol,
        rule="elf2dol",
        inputs=main_elf
    )
    
    if not skip_checksum:
        ninja_file.build(
            main_dolok,
            "sha1sum",
            checksum_path,
            implicit=[
                main_dol
            ],
        )
    else:
        print("Skipping checksum.")


def download_call(path: str, cmd: str, tag: str):
    subprocess.call([PYTHON, "tools/download_tool.py", cmd, path, "--tag", tag])
    
def download_required_tools(version: str):
    
    if sys.platform in ["linux", "linux2", "darwin"]:
        if Path(f"{TOOLS_DIR}/wibo").exists() == False:
            subprocess.call([PYTHON, "tools/download_tool.py", "wibo", f"{TOOLS_DIR}/wibo", "--tag", "1.2.0"])
        else:
            print("Wibo is already downloaded!")
            
    if OBJDIFF.exists() == False:
        subprocess.call([PYTHON, "tools/download_tool.py", "objdiff-cli", str(OBJDIFF), "--tag", "v3.8.3"])
    else:
        print("Objdiff (CLI) is already downloaded!")
    
    if Path(DTK).exists() == False:
        download_call(DTK, "dtk", "v1.9.1")
    else:
        print("DTK is already downloaded!")
    
    match version:
        case "2U" | "2E" | "2J":
            if not Path("tools/ee-gcc2.95.3-136").exists():
                download_call("tools/ee-gcc2.95.3-136", "compilers", "3.01")
            else:
                print("EE-GCC 2.95.3 (SN BUILD v1.36) (Game compiler) is already downloaded!")
            
            if not Path("tools/ee-gcc2.95.2-273a").exists():
                download_call("tools/ee-gcc2.95.2-273a", "compilers", "2.0")
            else:
                print("EE-GCC 2.95.2 (SN BUILD v2.73a) (Game assembler) is already downloaded!")
            
            if not Path("tools/binutils/mips").exists():
                download_call("tools/binutils/mips", "mips_binutils", "2.45")
            else:
                print("Binutils (MIPS) is already downloaded!")
            
        case "PU" | "PE" | "PJ":
            if not Path("tools/binutils/mips").exists():
                download_call("tools/binutils/mips", "mips_binutils", "2.45")
            else:
                print("Binutils (MIPS) is already downloaded!")
                
            print("PSP is not supported at the moment!")
            return
        case "WU" | "WE" | "WJ":
            
            if not Path("tools/wii_compiler").exists():
                download_call("tools/wii_compiler", "compilers", "wii")
            else:
                print("Wii compiler is already downloaded!")
            
            if not Path("tools/binutils/ppc").exists():
                download_call("tools/binutils/ppc", "ppc_binutils", "2.42-2")
            else:
                print("Binutils (PPC) is already downloaded!")
            return

def clean(build_path: str, objdiff: bool = False):
    """
    Clean all products of the build process.
    """
    files_to_clean = [
        ".ninja_log",
        NINJA_BUILD,
        NINJA_MATCH_BUILD,
        NINJA_RULES,
        NINJA_TARGET_BUILD
    ]
    for filename in files_to_clean:
        if os.path.exists(filename):
            os.remove(filename)
    
    shutil.rmtree(build_path, ignore_errors=True)

    if objdiff:
        if os.path.exists("objdiff.json"):
            os.remove("objdiff.json")

def main():
    parser = argparse.ArgumentParser(description="Configure the project")
    parser.add_argument(
        "-C",
        "--clean-only",
        help="Only clean working artifacts (This include all files inside /build/ folder)",
        action="store_true",
    )
    parser.add_argument(
        "-c",
        "--clean",
        help="Clean working artifacts",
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
        help="Download required tools",
        action="store_true",
    )
    parser.add_argument(
        "-r",
        "--report",
        help="Progress report for the determined version selected",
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
        choices=["WU", "WE", "WJ", "2U", "2E", "2J", "PU", "PE", "PJ"],
        default=None
    )
    args = parser.parse_args()
    
    do_skip_checksum = args.skip_checksum or False
    do_objects       = args.objdiff or False
    version          = args.version.upper() if args.version != None else None
    report           = False
    
    
    if args.report:
        do_objects = True
        report = True
    
    
    if args.download:
        download_required_tools(version)
        return
    
    
    
    verData       = CONFIG[version]
    label         = verData["LABEL"]
    output        = OUTDIR / label
    output_report = str(OUTDIR / label / "progress.json")
    config_path   = CONFIG_DIR / label
    
    
    if args.clean:
        clean(str(output), do_objects)
        if args.clean_only:
            return
    
    match version:
        
        case "WU":
            print(f"{verData["VER"]} | Selected")
            
            config_YML          = str(config_path / verData["CONFIG_YAML"])
            config_JSON         = str(output / "config.json")
            config_splits_state = str(config_path / verData["CONFIG_SPLITS_STATE"])
            
            
            subprocess.call([DTK, "dol", "split", config_YML, str(output)])
            wii_build(config_JSON, config_splits_state, do_objects, do_skip_checksum, version)
            
            print("Not fully supported! (WIP)")
            
        case "2U" | "2E" | "2J":
            print(f"{verData["VER"]} | Selected")
            
            config_YAML = config_path / verData["CONFIG_YAML"]
            
            split.main([config_YAML], modes="all", verbose=False, make_full_disasm_for_code=do_objects)
            
            ps2_build(split.linker_writer.entries, do_objects, do_skip_checksum, version)
            
        case "PU" | "PE" | "PJ" | "WE" | "WJ":
            print(f"{verData["VER"]} | Selected")
            print("Unsupported!")
    
    if do_objects and version[0:1] != "W":
        subprocess.call(["ninja", "-f", NINJA_TARGET_BUILD])
    
    if report:
        subprocess.call(["ninja"])
        subprocess.call([str(OBJDIFF), "report", "generate", "-o", output_report])
    

if __name__ == "__main__":
    main()
