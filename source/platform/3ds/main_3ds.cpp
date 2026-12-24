// Blast Corps: Recompiled, Nintendo 3DS entry point (rt64-3ds).
#include <cinttypes>
#include <cstdio>
#include <cstring>
#include <string>
#include <sys/stat.h>
#include <dirent.h>

#include <3ds.h>

#include "recomp3ds.h"
#include "aspmain_hle.h"
#include "ovl_patches.hpp"
#include "librecomp/rsp.hpp"
#include "librecomp/game.hpp"
#include "librecomp/overlays.hpp"
#include "ultramodern/ultra64.h"

extern "C" void recomp_entrypoint(uint8_t* rdram, recomp_context* ctx);
gpr get_entrypoint_address();
extern RspUcodeFunc aspMain;
extern "C" void rmonPrintf_recomp(uint8_t* rdram, recomp_context* ctx);

namespace {

using namespace recomp3ds;
// A=A  B=B  L=Z  R=R  START=START; C buttons on X/Y/ZL/ZR and the C-Stick,
// the D-pad as the N64's D-pad.
const ButtonMap kButtons[] = {
    { KEY_A, N64_A }, { KEY_B, N64_B }, { KEY_L, N64_Z }, { KEY_R, N64_R }, { KEY_START, N64_START },
    { KEY_X, N64_CUP }, { KEY_Y, N64_CLEFT }, { KEY_ZL, N64_CDOWN }, { KEY_ZR, N64_CRIGHT },
    { KEY_DUP, N64_DUP }, { KEY_DDOWN, N64_DDOWN }, { KEY_DLEFT, N64_DLEFT }, { KEY_DRIGHT, N64_DRIGHT },
};

const MenuDefault kDefaults[] = {
    { "separation", 0 },          // 3D off until the player raises the slider row
    { "stick_deadzone", 15 },
    { "cstick_deadzone", 20 },
    { "frame_cap", 1 },
};

RspUcodeFunc* get_rsp_microcode(const OSTask* task) {
    switch (task->t.type) {
        case M_AUDTASK: return aspMain;
        default:
            fprintf(stderr, "Unknown task: %" PRIu32 "\n", task->t.type);
            return nullptr;
    }
}

// As the desktop build names them (src/main/main.cpp).
std::string get_game_thread_name(const OSThread* t) {
    std::string name = "[Game] ";
    switch (t->id) {
        case 0: name += (t->priority == 150) ? "PIMGR" : (t->priority == 80) ? "VIMGR" : "0"; break;
        case 1: name += "THREAD1"; break;
        case 3: name += "THREAD3"; break;
        default: name += std::to_string(t->id); break;
    }
    return name;
}

void on_game_init(uint8_t*, recomp_context*) {
    // As the desktop: rmonPrintf for the patches' hooks.
    recomp::overlays::add_loaded_function(0x8029A7E4, rmonPrintf_recomp);
}

using rt64_3ds::ProjKind;
using rt64_3ds::StereoClass;
// Every perspective draw is the world; orthographic draws are the HUD.
const rt64_3ds::StereoRule kRules[] = {
    { 0, 0, ProjKind::Perspective, StereoClass::World },
    { 0xFFFFFFFF, 0xFFFFFFFF, ProjKind::Perspective, StereoClass::World },
};

// ---- ROM finder: any Blast Corps USA Rev 1 dump (z64/v64/n64, any name) in
// the usual folders is copied to sdmc:/3ds/BlastCorps/blastcorps_us.z64 in
// big-endian order.
const char* kDir = "sdmc:/3ds/BlastCorps";
const char* kTarget = "sdmc:/3ds/BlastCorps/blastcorps_us.z64";

int rom_order(const uint8_t* h) {
    if (h[0] == 0x80 && h[1] == 0x37 && h[2] == 0x12 && h[3] == 0x40) return 0;   // z64
    if (h[0] == 0x37 && h[1] == 0x80 && h[2] == 0x40 && h[3] == 0x12) return 1;   // v64
    if (h[0] == 0x40 && h[1] == 0x12 && h[2] == 0x37 && h[3] == 0x80) return 2;   // n64
    return -1;
}
void to_z64(uint8_t* b, size_t n, int order) {
    if (order == 1) for (size_t i = 0; i + 1 < n; i += 2) std::swap(b[i], b[i + 1]);
    else if (order == 2) for (size_t i = 0; i + 3 < n; i += 4) { std::swap(b[i], b[i + 3]); std::swap(b[i + 1], b[i + 2]); }
}
// Game code NBCE (Blast Corps, USA), revision 1, 8 MB.
bool is_blastcorps(const char* path, int* order_out) {
    FILE* f = fopen(path, "rb");
    if (!f) return false;
    uint8_t h[0x40];
    bool ok = fread(h, 1, sizeof(h), f) == sizeof(h);
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    fclose(f);
    if (!ok || size != 0x800000) return false;
    int o = rom_order(h);
    if (o < 0) return false;
    to_z64(h, sizeof(h), o);
    if (memcmp(h + 0x3B, "NBCE", 4) != 0 || h[0x3F] != 1) return false;
    *order_out = o;
    return true;
}
bool copy_rom(const char* src, int order) {
    FILE* in = fopen(src, "rb");
    if (!in) return false;
    FILE* out = fopen(kTarget, "wb");
    if (!out) { fclose(in); return false; }
    static uint8_t buf[0x10000];
    size_t n;
    bool ok = true;
    while ((n = fread(buf, 1, sizeof(buf), in)) > 0) {
        to_z64(buf, n, order);
        if (fwrite(buf, 1, n, out) != n) { ok = false; break; }
    }
    fclose(in); fclose(out);
    if (!ok) remove(kTarget);
    return ok;
}
void find_rom() {
    mkdir("sdmc:/3ds", 0777);
    mkdir(kDir, 0777);
    mkdir("sdmc:/3ds/BlastCorps/saves", 0777);
    int order;
    if (is_blastcorps(kTarget, &order) && order == 0) return;
    const char* dirs[] = { "sdmc:/3ds/BlastCorps", "sdmc:/3ds/blastcorps", "sdmc:/roms/n64", "sdmc:/roms/N64", "sdmc:/roms",
                           "sdmc:/n64", "sdmc:/N64", "sdmc:/3ds", "sdmc:/" };
    for (const char* d : dirs) {
        DIR* dir = opendir(d);
        if (!dir) continue;
        while (struct dirent* e = readdir(dir)) {
            const char* dot = strrchr(e->d_name, '.');
            if (!dot || (strcasecmp(dot, ".z64") && strcasecmp(dot, ".n64") && strcasecmp(dot, ".v64") && strcasecmp(dot, ".rom") && strcasecmp(dot, ".bin")))
                continue;
            std::string p = std::string(d) + (d[strlen(d) - 1] == '/' ? "" : "/") + e->d_name;
            if (p == kTarget) continue;
            if (is_blastcorps(p.c_str(), &order)) {
                closedir(dir);
                if (order == 0 && strcmp(d, kDir) == 0) { rename(p.c_str(), kTarget); return; }
                copy_rom(p.c_str(), order);
                return;
            }
        }
        closedir(dir);
    }
}

}   // namespace

int main(int argc, char** argv) {
    (void)argc; (void)argv;
    find_rom();

    recomp3ds::GameDesc desc{};
    desc.game_id = u8"blastcorps_us";
    desc.sd_dir = "BlastCorps";
    desc.rom_hint = "Put your Blast Corps (USA) (Rev 1) ROM (.z64/.v64/.n64,\nany name) in sdmc:/3ds/BlastCorps/ or sdmc:/roms/n64/.";
    recomp::Version::from_string("1.0.0", desc.project_version);
    desc.mods_folder = false;
    desc.entry = recomp::GameEntry{
        .rom_hash = 0xd30bc8bd3ec41ee4ULL,
        .internal_name = "BlastCorps",
        .display_name = "Blast Corps",
        .game_id = u8"blastcorps_us",
        .mod_game_id = "bc",
        .save_type = recomp::SaveType::Eep4k,
        .thumbnail_bytes = {},
        .is_enabled = false,
        // The game inflates its own code; the decompressed ROM is only for
        // mods' hooks, and the 3DS build has no mods.
        .decompression_routine = nullptr,
        .has_compressed_code = false,
        .entrypoint_address = get_entrypoint_address(),
        .entrypoint = recomp_entrypoint,
        .on_init_callback = on_game_init,
    };
    desc.rsp.get_rsp_microcode = get_rsp_microcode;
    desc.register_overlays = blast::register_bk_overlays;
    desc.register_patches = blast::register_bk_patches;
    desc.get_game_thread_name = get_game_thread_name;
    desc.rom_room_mb = 8;
    desc.controller_pak = ultramodern::input::Pak::RumblePak;

    desc.render.game_name = "Blast Corps v1.0";
    desc.render.gbi = rt64_3ds::Gbi::F3D;       // F3D + L3D 2.0D (Blast Corps)
    desc.render.vi_width = 320;
    desc.render.vi_height = 240;
    desc.render.rules = kRules;
    desc.render.rule_count = sizeof(kRules) / sizeof(kRules[0]);
    desc.render.unclassified_persp = StereoClass::World;
    desc.render.unclassified_ortho = StereoClass::Hud;
    desc.render.crosshair_row = false;
    desc.render.early_drawn = true;
    desc.render.rect_exact_point = true;   // 1:1 HUD text without bilinear bleed (as Quest 64 v0.2)
    desc.render.narrow_cimg_offscreen = true;   // 64/120-wide images the game draws for effects stay off the screen

    // Blast Corps' aspMain is an older build than Goemon's (its tables 0x10
    // higher, an additive envelope ramp): the interpreter's Blast Corps mode,
    // bit-exact against the recompiled microcode in host tests
    // (tools/naudio_test, synthetic tasks incl. A_INIT and running voices).
    recomp3ds::aspmain_hle_set_blast_corps(true);
    desc.audio_hle = true;
    desc.audio_hle_family = recomp3ds::AudioHle::Aspmain;
    desc.audio_margin_frames = 4;
    desc.audio_async = true;

    desc.button_map = kButtons;
    desc.button_map_count = sizeof(kButtons) / sizeof(kButtons[0]);
    desc.menu_defaults = kDefaults;
    desc.menu_default_count = sizeof(kDefaults) / sizeof(kDefaults[0]);
    return recomp3ds::run(desc);
}
