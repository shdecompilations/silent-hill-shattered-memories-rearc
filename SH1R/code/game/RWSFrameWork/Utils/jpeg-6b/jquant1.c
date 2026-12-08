#include "common.h"

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", select_ncolors);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", create_colormap);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", create_colorindex);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", create_odither_tables);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", quantize_fs_dither);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", start_pass_1_quant);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", jinit_1pass_quantizer);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", color_quantize);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", color_quantize3);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", quantize_ord_dither);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", quantize3_ord_dither);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", finish_pass_1_quant);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jquant1", new_color_map_1_quant);
