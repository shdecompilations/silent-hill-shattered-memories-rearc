#include "common.h"

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdphuff", start_pass_phuff_decoder);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdphuff", decode_mcu_DC_first);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdphuff", decode_mcu_AC_first);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdphuff", decode_mcu_DC_refine);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdphuff", decode_mcu_AC_refine);

INCLUDE_ASM("asm/nonmatchings/code/game/RWSFrameWork/Utils/jpeg-6b/jdphuff", jinit_phuff_decoder);
