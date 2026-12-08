#include "common.h"
#include "types.h"

#include "modules/Objects/Effects/Effects.h"

/** DATA NOT ATTACHED TO SPLIT! **/

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", __Q27Effects5TrailRQ27Effects9TrailInfoP5CZoneb);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", Update__Q27Effects5TrailP5RwV3dfP11RwMatrixTag);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", ImediateRender__Q27Effects5Trail);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", RenderUpdate__Q27Effects5Trail);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", func_0017BBC8);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", UpdateData__Q27Effects21TrailAnimInterpolator);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", FindFirstAtomic__7EffectsP8RpAtomicPv);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", _$_Q27Effects5Trail);

/** Here are many more functions that are inlinment. They are not included in Ghost Rider code, however they are present in
 Gormitti debug build and they are included in the classes from the symbols of GR build.
 */

inline RwInt32 Effects::TrailStack::GetLength()
{
    return this->m_size;
}

inline Effects::TrailKey & Effects::TrailStack::GetKey(RwInt32 index)
{
    RwInt32 i;
    if (index >= this->m_size)
    {
        index = this->m_size + -1;
    }
    if (index + 1 > this->m_head)
    {
        i = this->m_head - ((index - this->STACK_SIZE) + 1);
    }
    else
    {
        i = this->m_head - (index + 1);
    }
    if (i >= this->m_size)
    {
        i = 0;
    }
    
    return this->m_Keys[i];

}

void Effects::Trail::Fade() {
    RwBool visible;
    TrailKey* key;
    

    visible = false;
    const RwInt32 span_count = m_RenderStack->GetLength();

    for (RwInt32 i = 0; i < span_count; i++)
    {
        key = &this->m_RenderStack->GetKey(i);
        
        key->intensity -= this->m_Length;
        
        if (key->intensity > 0.0f)
        {
            visible = true;
        }
        else if (key->intensity < 0.0f)
        {
            key->intensity = 0.0f;
        }
    }
    
    if (visible == false)
    {
        this->m_Dead = true;
    }
}

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", AddSpan__Q27Effects5TrailRQ27Effects8TrailKey);

void Effects::Trail::FadeToKill() {
    this->m_Dying = true;
}

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", FindTrailAtomic__7EffectsP8RpAtomicPv);

INCLUDE_ASM("asm/nonmatchings/code/game/modules/Objects/Effects/DynamicTrails", CreateTrailClump__Q27Effects5TrailUiP7RpClumpUi);
