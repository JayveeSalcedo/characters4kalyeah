"""
C03_Inggo V2 Cultural Authenticity, Live Props & AAA Balanced VFX Verification Contact Sheet Renderer
Blender 5.3.0 EEVEE / AgX — Renders 4 sunlit Manila daylight QA panels into a 1920x1080 2x2 sheet:
  1. De-noised V2 VFX Kit (Thermal Updraft, Recoil Gust Crescent, Slipstream, Hollow Paper Scraps, Mark Halo)
  2. Close-up: 2-Part Spinning Karete Wrist Reel + Saranggola Kite + 6-Bow Buntot Tail
  3. Upgraded S1 PaperPlane_ThrowRecoil (Filipino Lipad Sipa inside-instep flick-kick F15)
  4. Upgraded Ult KiteSoar_ThrowFinale (1-hand Kite Soar + Dart Flick + Sipa Scissor + positive hair gap F12)
"""

import os
import sys
import math
import numpy as np
import bpy
from mathutils import Vector, Euler

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_inggo_vfx as vfx_mod
import build_inggo_animations as anim_mod

BLEND_VFX   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/C03_Inggo_VFX_Review.blend"
BLEND_ANIMS = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/C03_Inggo_Skills_Showcase.blend"
OUT_PNG     = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/inggo_v2_qa.png"

PW, PH = 960, 540


def configure_eevee(sc):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = PW
    sc.render.resolution_y = PH
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 32
    if hasattr(sc.view_settings, "view_transform"):
        sc.view_settings.view_transform = 'AgX'
    if hasattr(sc.view_settings, "look"):
        try:
            sc.view_settings.look = 'AgX - Medium High Contrast'
        except Exception:
            pass
    sc.view_settings.exposure = 0.05


def render_panel(cam_obj, label, tmp_path):
    sc = bpy.context.scene
    configure_eevee(sc)
    sc.camera = cam_obj
    sc.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)

    im = bpy.data.images.load(tmp_path, check_existing=False)
    arr = np.array(im.pixels[:], dtype=np.float32).reshape((PH, PW, 4))
    bpy.data.images.remove(im)
    try:
        os.remove(tmp_path)
    except OSError:
        pass
    vfx_mod.stamp_label(arr, label, x0=12, y_top=PH - 12, scale=2)
    return arr


def make_cam(name, loc, target, lens=36.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 100.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - Vector(loc)).normalized().to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(co)
    return co


def main():
    tmp_dir = "/tmp"
    out_dir = os.path.dirname(OUT_PNG)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    panels = []

    # --- Panels 1 & 2 from C03_Inggo_VFX_Review.blend ---
    bpy.ops.wm.open_mainfile(filepath=BLEND_VFX)
    cam_vfx_overview = make_cam(
        "CAM_V2_Overview",
        loc=(-0.25, -9.20, 5.10),
        target=(-0.10, -1.25, 0.96),
        lens=33.0,
    )
    panels.append(render_panel(
        cam_vfx_overview,
        "1: V2 DE-NOISED VFX KIT - 65 PCT NEGATIVE SPACE",
        os.path.join(tmp_dir, "_tmp_v2_p1.png"),
    ))

    # Full sunlit hero frame of Inggo + wrist-mounted 2-part Karete reel + FULL Saranggola + 6-bow Buntot (zero crop!)
    cam_reel_kite = make_cam(
        "CAM_V2_KareteKite",
        loc=(2.35, -2.65, 1.48),
        target=(0.18, 0.15, 1.12),
        lens=31.0,
    )
    panels.append(render_panel(
        cam_reel_kite,
        "2: 2-PART SPINNING KARETE REEL + SARANGGOLA + BUNTOT",
        os.path.join(tmp_dir, "_tmp_v2_p2.png"),
    ))

    # --- Panels 3 & 4 from C03_Inggo_Skills_Showcase.blend ---
    bpy.ops.wm.open_mainfile(filepath=BLEND_ANIMS)
    arm = bpy.data.objects["C03_Inggo_Armature"]
    kite_piv = bpy.data.objects["PROP_Kite_Pivot"]
    plane_piv = bpy.data.objects["PROP_PaperPlane_Pivot"]
    # Hide witness Jopay so Inggo reads cleanly in Panels 3 & 4
    col_j = bpy.data.collections.get("COL_Target_C04_Jopay")
    if col_j:
        for o in col_j.objects:
            o.hide_viewport = True
            o.hide_render = True
    # Also hide tag plane
    tag_p = bpy.data.objects.get("PROP_PaperPlane_Pivot_Tag")
    if tag_p:
        for o in [tag_p] + list(tag_p.children):
            o.hide_render = True

    # Panel 3: Upgraded S1 PaperPlane_ThrowRecoil (Lipad Sipa inside-instep flick-kick at F15!)
    arm.animation_data.action = bpy.data.actions["AN_C03_Inggo_PaperPlane_ThrowRecoil"]
    bpy.context.scene.frame_set(15)
    bpy.context.view_layer.update()
    for o in [kite_piv] + list(kite_piv.children):
        o.hide_render = True
    for o in [plane_piv] + list(plane_piv.children):
        o.hide_render = True

    cam_s1 = make_cam(
        "CAM_V2_S1Recoil",
        loc=(-1.55, -2.05, 1.18),
        target=(0.00, 0.08, 0.64),
        lens=46.0,
    )
    panels.append(render_panel(
        cam_s1,
        "3: S1 THROW RECOIL - LIPAD SIPA INSTEP FLICK F15",
        os.path.join(tmp_dir, "_tmp_v2_p3.png"),
    ))

    # Panel 4: Upgraded Ult KiteSoar_ThrowFinale (1-hand Kite Soar + Dart Flick + Sipa Scissor F12!)
    arm.animation_data.action = bpy.data.actions["AN_C03_Inggo_KiteSoar_ThrowFinale"]
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()
    u12 = 11.0 / 23.0
    kmat12 = anim_mod.resolve_kite_matrix_for_posed_arm(arm, anim_mod.eval_ult_throw_finale(u12)["kite_spec"])
    kite_piv.matrix_world = kmat12
    for o in [kite_piv] + list(kite_piv.children):
        o.hide_render = False
    anim_mod.place_paper_plane_in_hand(plane_piv, arm)
    # Offset released dart slightly forward from fingertips so release reads crisply!
    plane_piv.location += Vector((-0.04, -0.18, -0.02))
    for o in [plane_piv] + list(plane_piv.children):
        o.hide_render = False

    cam_ult = make_cam(
        "CAM_V2_UltFinale",
        loc=(-1.75, 2.25, 1.48),
        target=(0.02, 0.12, 0.86),
        lens=38.0,
    )
    panels.append(render_panel(
        cam_ult,
        "4: ULT KITE SOAR FINALE - SIPA SCISSOR + DART FLICK F12",
        os.path.join(tmp_dir, "_tmp_v2_p4.png"),
    ))

    # Compose crisp 2x2 grid (1924x1084)
    pad = 4
    full_w = PW * 2 + pad
    full_h = PH * 2 + pad
    canvas = np.zeros((full_h, full_w, 4), dtype=np.float32)
    canvas[:, :, :3] = 0.08
    canvas[:, :, 3] = 1.0
    canvas[PH + pad : full_h, 0:PW, :]           = panels[0]
    canvas[PH + pad : full_h, PW + pad : full_w] = panels[1]
    canvas[0:PH, 0:PW, :]                        = panels[2]
    canvas[0:PH, PW + pad : full_w]              = panels[3]

    out_img = bpy.data.images.new("QA_Inggo_V2_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = OUT_PNG
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[V2 QA CONTACT SHEET SAVED] {OUT_PNG} ({full_w}x{full_h})")


if __name__ == "__main__":
    main()
