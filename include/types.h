#if VERSION_PLATFORM_IS(PS2)
#include <sce/ee/include/types.h>
#endif

typedef int RwFixed;
typedef int RwInt32;
typedef unsigned int RwUInt32;
typedef short int RwInt16;
typedef short unsigned int RwUInt16;
typedef unsigned char RwUInt8;
typedef signed char RwInt8;
typedef char RwChar;
typedef float RwReal;
typedef RwInt32 RwBool;

#if VERSION_PLATFORM_IS(WII)

struct RwUInt64
{
    RwUInt32 top;
    RwUInt32 bottom;
};

struct RwInt64
{
    RwInt32 top;
    RwUInt32 bottom;
};

struct RwUInt128
{
    RwUInt64 top;
    RwUInt64 bottom;
};

struct RwInt128
{
    RwInt64 top;
    RwUInt64 bottom;
};

#elif VERSION_PLATFORM_IS(PS2)

typedef long int RwInt64;
typedef long unsigned int RwUInt64;
typedef long128 RwInt128;
typedef u_long128 RwUInt128;

#endif

typedef struct { // 0xc
	/* 0x0 */ RwReal x;
	/* 0x4 */ RwReal y;
	/* 0x8 */ RwReal z;
} RwV3d;
