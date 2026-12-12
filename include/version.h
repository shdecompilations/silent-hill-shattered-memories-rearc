#ifndef _VERSION_H
#define _VERSION_H

// From SH1 Decomp

/** @brief Defines platform, region and revision-specific version macros based on the `VER_XXX` target.
 *
 * Supports both region-gated code, platform-gated code and date-based gating where changes are known to propagate
 * forward across releases.
 *
 * Three styles of version check macros are defined:
 *
 * - `VERSION_IS(USA)` — matches a single release exactly. Use for things that
 *   differ between every build, e.g. random padding bytes or raw addresses.
 *
 * - `VERSION_REGION_IS(NTSC)` — matches all releases in a region. Use for
 *   region-specific behavior, e.g. Japanese text rendering.
 *
 * - `VERSION_PLATFORM_IS(PS2)` — matches all releases in a platform. Use for
 *   platform-specific code, e.g. Library headers, control code.
 *
 * - `VERSION_EQUAL_OR_NEWER(USA)` / `VERSION_EQUAL_OR_OLDER(EUR)` — matches
 *   by build date. Use for changes introduced in one release and carried
 *   forward, e.g. bugfixes.
 */

/** @brief Checks if the build target is a specific release.
 *
 * @param release Release identifier (USA, EUR, JAP).
 */
#define VERSION_IS(release) ((VERSION_##release) != 0)

/** @brief Checks if the build target matches a given region.
 *
 * @param region Region identifier (NTSC, PAL, NTSCJ).
 */
#define VERSION_REGION_IS(region) ((VERSION_##region) != 0)

/** @brief Checks if the build target matches a given platform.
 *
 * @param platform Platform identifier (WII, PS2, PSP).
 */
#define VERSION_PLATFORM_IS(platform) ((VERSION_##platform) != 0)

/** @brief Checks if the build target version is equal to or newer than the given release.
 *
 * @param release Release to compare against (USA, EUR, JAP).
 * @param platform Platform identifier (WII, PS2, PSP).
 */
#define VERSION_EQUAL_OR_NEWER(release, platform) (VERSION_DATE >= VERSION_DATE_##release_##platform)

/** @brief Checks if the build target version is equal to or older than the given release.
 *
 * @param release Release to compare against (USA, EUR, JAP).
 * @param platform Platform identifier (WII, PS2, PSP).
 */
#define VERSION_EQUAL_OR_OLDER(release, platform) (VERSION_DATE <= VERSION_DATE_##release_##platform)

// Note: Wii doesn't come with dates included so instead is using the disc's production date.
// Version defines that code can test against.
#define VERSION_DATE_WII_USA   091026
#define VERSION_DATE_PSP_USA   091203               // }
#define VERSION_DATE_PSP_EUR   VERSION_DATE_PSP_USA // } Note: Both American and European PSP builds were compiled the same day.
#define VERSION_DATE_PS2_USA   091206
#define VERSION_DATE_WII_EUR   091208
#define VERSION_DATE_PS2_EUR   091215
#define VERSION_DATE_PSP_JAP   100113
#define VERSION_DATE_PS2_JAP   100125
#define VERSION_DATE_WII_JAP   100204



#if defined(VER_USA)

#define VERSION_NTSC 1

#if defined(PLAT_WII) // SILENT HILL: SHATTERED MEMORIES (R5WEA4) 

    #define VERSION_WII 1
    #define VERSION_DATE VERSION_DATE_WII_USA

#elif defined(PLAT_PS2) // SILENT HILL: SHATTERED MEMORIES (SLUS-21899) 

    #define VERSION_PS2 1
    #define VERSION_DATE VERSION_DATE_PS2_USA
    
#elif defined(PLAT_PSP) // SILENT HILL: SHATTERED MEMORIES (ULUS-10450) 

    #define VERSION_PSP 1
    #define VERSION_DATE VERSION_DATE_PSP_USA

#endif

#elif defined(VER_EUR)

#define VERSION_EUR 1

#if defined(PLAT_WII) // SILENT HILL: SHATTERED MEMORIES (SHLPA4) 

    #define VERSION_WII 1
    #define VERSION_DATE VERSION_DATE_WII_EUR

#elif defined(PLAT_PS2) // SILENT HILL: SHATTERED MEMORIES (SLES-55569) 

    #define VERSION_PS2 1
    #define VERSION_DATE VERSION_DATE_PS2_EUR
    
#elif defined(PLAT_PSP) // SILENT HILL: SHATTERED MEMORIES (ULES-01352) 

    #define VERSION_PSP 1
    #define VERSION_DATE VERSION_DATE_PSP_EUR

#endif

#elif defined(VER_JAP)

#define VERSION_JAP 1

#if defined(PLAT_WII) // SILENT HILL: SHATTERED MEMORIES (R5WJA4)

    #define VERSION_WII 1
    #define VERSION_DATE VERSION_DATE_WII_JAP

#elif defined(PLAT_PS2) // SILENT HILL: SHATTERED MEMORIES (SLPM-55231)

    #define VERSION_PS2 1
    #define VERSION_DATE VERSION_DATE_PS2_JAP
    
#elif defined(PLAT_PSP) // SILENT HILL: SHATTERED MEMORIES (ULJM-05564)

    #define VERSION_PSP 1
    #define VERSION_DATE VERSION_DATE_PSP_JAP

#endif

#endif

#endif