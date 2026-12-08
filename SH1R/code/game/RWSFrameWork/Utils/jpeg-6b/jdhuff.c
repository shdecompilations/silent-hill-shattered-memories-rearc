#include "common.h"

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdhuff", start_pass_huff_decoder);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdhuff", jpeg_make_d_derived_tbl);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdhuff", jpeg_huff_decode);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdhuff", decode_mcu);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdhuff", jinit_huff_decoder);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdhuff", jpeg_fill_bit_buffer);
