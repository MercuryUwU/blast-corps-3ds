# Blast Corps: Recompiled for the Nintendo 3DS (rt64-3ds).
cmake_minimum_required(VERSION 3.20)
project(BlastCorps3DS LANGUAGES C CXX ASM)

set(BC_ROOT "${CMAKE_CURRENT_LIST_DIR}/../..")
set(RT64_3DS_DIR "${BC_ROOT}/lib/rt64-3ds" CACHE PATH "rt64-3ds checkout")
set(RT64_3DS_NMR_DIR "${BC_ROOT}/lib/N64ModernRuntime")
option(BC_GPR32 "32-bit N64 registers (Blast Corps saves 64-bit registers everywhere: off)" OFF)
if(BC_GPR32)
    add_compile_definitions(RECOMP_GPR32=1)
endif()
add_compile_definitions(RECOMP_BC_FULLSYNC=1)   # librecomp sp.cpp: OS_SC_SWAPBUFFER lists alone report the RDP done
add_subdirectory("${RT64_3DS_DIR}" "${CMAKE_CURRENT_BINARY_DIR}/rt64-3ds")
if(BC_GPR32)
    rt64_3ds_check_gpr32("${BC_ROOT}/RecompiledFuncs" "${BC_ROOT}/RecompiledPatches")
endif()

file(GLOB FUNC_SOURCES CONFIGURE_DEPENDS "${BC_ROOT}/RecompiledFuncs/*.c")
add_library(RecompiledFuncs STATIC ${FUNC_SOURCES} "${BC_ROOT}/RecompiledFuncs/lookup.cpp")
target_include_directories(RecompiledFuncs PRIVATE
    "${BC_ROOT}/RecompiledFuncs" "${CMAKE_CURRENT_LIST_DIR}"
    "${RT64_3DS_NMR_DIR}/N64Recomp/include" "${RT64_3DS_NMR_DIR}/ultramodern/include" "${RT64_3DS_NMR_DIR}/librecomp/include"
    "${BC_ROOT}/include")
target_compile_options(RecompiledFuncs PRIVATE
    -O2 -fno-strict-aliasing -w -Wno-implicit-function-declaration -Wno-error=implicit-function-declaration
    # Unwind tables: Blast Corps ends threads (osDestroyThread) while they run
    # recompiled code, and the runtime unwinds them with an exception; without
    # tables the unwind stops at the first recompiled frame: std::terminate.
    -fexceptions -funwind-tables
    -include "${CMAKE_CURRENT_LIST_DIR}/blastcorps_host_protos.h")

add_library(RecompiledPatches STATIC
    "${BC_ROOT}/RecompiledPatches/patches.c"
    "${BC_ROOT}/RecompiledPatches/patches_bin.c")
target_include_directories(RecompiledPatches PRIVATE
    "${BC_ROOT}/RecompiledPatches" "${CMAKE_CURRENT_LIST_DIR}"
    "${RT64_3DS_NMR_DIR}/N64Recomp/include" "${RT64_3DS_NMR_DIR}/ultramodern/include" "${RT64_3DS_NMR_DIR}/librecomp/include")
target_compile_options(RecompiledPatches PRIVATE
    -O2 -fno-strict-aliasing -w -Wno-implicit-function-declaration -Wno-error=implicit-function-declaration
    -fexceptions -funwind-tables)

add_executable(BlastCorps3DS
    main_3ds.cpp
    recomp_api_3ds.cpp
    "${BC_ROOT}/rsp/aspMain.cpp"
    "${BC_ROOT}/src/main/register_overlays.cpp"
    "${BC_ROOT}/src/main/register_patches.cpp")
target_include_directories(BlastCorps3DS PRIVATE
    "${CMAKE_CURRENT_LIST_DIR}" "${BC_ROOT}/include" "${BC_ROOT}"
    "${BC_ROOT}/RecompiledFuncs" "${BC_ROOT}/RecompiledPatches"
    "${RT64_3DS_NMR_DIR}/N64Recomp/include" "${RT64_3DS_NMR_DIR}/thirdparty")
target_compile_options(BlastCorps3DS PRIVATE -O2 -Wno-unused-parameter)
set_source_files_properties("${BC_ROOT}/rsp/aspMain.cpp" PROPERTIES COMPILE_OPTIONS "-O3;-fno-strict-aliasing")
target_link_libraries(BlastCorps3DS PRIVATE
    recomp_3ds rt64_3ds RecompiledPatches RecompiledFuncs ultramodern librecomp citro3d ctru m)
target_link_options(BlastCorps3DS PRIVATE "-Wl,-Map,${CMAKE_CURRENT_BINARY_DIR}/BlastCorps3DS.map")
rt64_3ds_check_patch_ram(BlastCorps3DS "${BC_ROOT}/patches/patches.map")

set(BC_TITLE "Blast Corps")
set(BC_DESCRIPTION "Blast Corps for 3DS v1.0 - native port")
add_3dsx(BlastCorps3DS TITLE "${BC_TITLE}" DESCRIPTION "${BC_DESCRIPTION}"
         ICON "${CMAKE_CURRENT_LIST_DIR}/icon.png")
include("${RT64_3DS_DIR}/cmake/Cia.cmake")
add_cia(BlastCorps3DS RSF "${RT64_3DS_DIR}/cia/template.rsf" TITLE "${BC_TITLE}" PRODUCT "BLASTCORPS-3DS" UNIQUEID 0xF8C64
        ICON "${CMAKE_CURRENT_LIST_DIR}/icon.png" DESCRIPTION "${BC_DESCRIPTION}" AUTHOR "v1.0"
        BANNER_CGFX "${CMAKE_CURRENT_LIST_DIR}/banner.cgfx" BANNER_WAV "${CMAKE_CURRENT_LIST_DIR}/banner.wav"
        OLD3DS_MODE 80MB)
