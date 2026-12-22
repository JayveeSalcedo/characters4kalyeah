"""
Render unified 2x3 sunlit EEVEE V2 QA Contact Sheet for C09_Manoy -> manoy_v2_qa.png!
  Top Row (C09_Manoy_Props_VFX_Master.blend):
    1. Multi-Part Animatable WindupRacer (4 parts + exploded demo) + Kariling Tire + Bamboo Stick
    2. Sleek De-Noised You're It! Buff (waist-band orbit cleanly below shoulders/crosshair + 3 pips)
    3. Hollow-Center (>=65% negative space) Kariling Crash + Curved-Crescent Racer Dust Trail
  Bottom Row (C09_Manoy_AllSkills_Animations.blend):
    4. V2 Racer Equip / Rear-Roof Brass Key Crank (f14)
    5. V2 Authentic Kariling Top-Back Tread Hold Stance (f12)
    6. V2 Authentic Kariling Top-Back Tread Wrist-Snap Push (f14)

Blender 5.3 APIs: scene.render.engine = 'BLENDER_EEVEE', AgX color management.
"""

import os
import sys
import tempfile
import bpy
import numpy as np
from mathutils import Vector

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C09_Manoy/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_manoy_props_vfx as vfx_mod
import build_manoy_animations as anim_mod

BLEND_VFX   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C09_Manoy/C09_Manoy_Props_VFX_Master.blend"
BLEND_ANIMS = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C09_Manoy/C09_Manoy_AllSkills_Animations.blend"
OUT_PNG     = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/manoy_v2_qa.png"

PW, PH = 640, 480


def render_panel_to_array(cam_obj, label, tmp_png):
    sc = bpy.context.scene
    sc.camera = cam_obj
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = PW
    sc.render.resolution_y = PH
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 28
    if hasattr(sc.view_settings, "view_transform"):
        sc.view_settings.view_transform = 'AgX'
    sc.render.filepath = tmp_png
    bpy.ops.render.render(write_still=True)

    im = bpy.data.images.load(tmp_png, check_existing=False)
    arr = np.empty(PW * PH * 4, dtype=np.float32)
    im.pixels.foreach_get(arr)
    bpy.data.images.remove(im)
    panel = arr.reshape((PH, PW, 4))
    anim_mod.draw_label_bar(panel, label, scale=2)
    return panel


def main():
    # Register '+' glyph so all contact-sheet headers render razor-clean!
    anim_mod._FONT_5X7['+'] = ["00000", "00100", "00100", "11111", "00100", "00100", "00000"]

    tmp_dir = tempfile.mkdtemp(prefix="manoy_v2_qa_")
    panels = []

    # ------------------------------------------------------------------
    # TOP ROW: Upgraded Multi-Part Racer + De-Noised Sunlit BRANCH VFX
    # ------------------------------------------------------------------
    bpy.ops.wm.open_mainfile(filepath=BLEND_VFX)
    vfx_mod.ensure_manoy_textures()
    vfx_panels = [
        ("CAM_QA_1_HeroProps",      "1. V2 MULTI-PART RACER (4 PARTS) + TIRE + STICK"),
        ("CAM_QA_2_YoureItBuff",    "2. V2 LUSH YOU'RE IT BUFF + 3 TAYA TAG PIPS"),
        ("CAM_QA_3_KarilingAction", "3. V2 BACKLIT KARILING CRASH + RACER DUST PLUME"),
    ]
    for idx, (cam_name, label) in enumerate(vfx_panels):
        cam = bpy.data.objects[cam_name]
        panels.append(render_panel_to_array(cam, label, os.path.join(tmp_dir, f"top_{idx}.png")))

    # ------------------------------------------------------------------
    # BOTTOM ROW: Refined Authentic Filipino Racer & Kariling Stances
    # ------------------------------------------------------------------
    bpy.ops.wm.open_mainfile(filepath=BLEND_ANIMS)
    manoy_arm  = bpy.data.objects["C09_Manoy_Armature"]
    manoy_mesh = bpy.data.objects["C09_Manoy_LOD0"]
    racer_root = bpy.data.objects["PROP_ToyRacer_Root"]
    tire_root  = bpy.data.objects["PROP_Kariling_Tire_Root"]
    stick_root = bpy.data.objects["PROP_Kariling_Stick_Root"]
    slingshot  = bpy.data.objects.get("SOCKET_Slingshot_L")
    if slingshot is not None:
        anim_mod.set_hierarchy_visible(slingshot, False)

    cam_d = bpy.data.cameras.new("CAM_V2_Pose")
    cam_d.lens = 50.0
    cam_o = bpy.data.objects.new("CAM_V2_Pose", cam_d)
    bpy.context.scene.collection.objects.link(cam_o)

    def aim(loc, target):
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

    sc = bpy.context.scene
    pose_specs = [
        ("4. V2 RACER EQUIP / KEY CRANK (F14)",     "AN_C09_Manoy_Racer_Equip",       14, (-0.84, -1.78, 0.76), ( 0.00, -0.06, 0.50), "racer_windup"),
        ("5. V2 KARILING TOP-BACK TREAD HOLD (F12)","AN_C09_Manoy_Kariling_HoldLoop", 12, (-1.52, -1.58, 0.72), (-0.06, -0.12, 0.44), "kariling_hold"),
        ("6. V2 KARILING TOP-BACK STICK PUSH (F14)","AN_C09_Manoy_Kariling_PushCast", 14, (-2.14, -1.52, 0.74), (-0.04, -0.34, 0.40), "kariling_shove"),
    ]
    for idx, (label, act_name, frame, cloc, ctgt, mode) in enumerate(pose_specs):
        for po in (racer_root, tire_root, stick_root):
            anim_mod.set_hierarchy_visible(po, False)
        manoy_arm.animation_data.action = bpy.data.actions[act_name]
        sk_act = bpy.data.actions.get(f"SK_{act_name}")
        if sk_act and manoy_mesh.data.shape_keys and manoy_mesh.data.shape_keys.animation_data:
            manoy_mesh.data.shape_keys.animation_data.action = sk_act
        sc.frame_set(frame)
        bpy.context.view_layer.update()

        if mode == "racer_windup":
            anim_mod.place_racer_in_hand(racer_root, manoy_arm, mode="windup")
            anim_mod.set_hierarchy_visible(racer_root, True)
        elif mode == "kariling_hold":
            anim_mod.place_kariling_hold(tire_root, stick_root, manoy_arm)
            anim_mod.set_hierarchy_visible(tire_root, True)
            anim_mod.set_hierarchy_visible(stick_root, True)
        elif mode == "kariling_shove":
            anim_mod.place_kariling_shove(tire_root, stick_root, manoy_arm)
            anim_mod.set_hierarchy_visible(tire_root, True)
            anim_mod.set_hierarchy_visible(stick_root, True)

        aim(cloc, ctgt)
        panels.append(render_panel_to_array(cam_o, label, os.path.join(tmp_dir, f"bot_{idx}.png")))

    # Stitch 2 rows x 3 columns (1920 x 960)
    cols, rows = 3, 2
    sheet = np.zeros((rows * PH, cols * PW, 4), dtype=np.float32)
    for i, a in enumerate(panels):
        rr = rows - 1 - (i // cols)
        cc = i % cols
        sheet[rr * PH:(rr + 1) * PH, cc * PW:(cc + 1) * PW] = a

    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    im_s = bpy.data.images.new("Manoy_V2_QA_Sheet", cols * PW, rows * PH, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = OUT_PNG
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    print(f"[V2 QA SHEET SAVED] {OUT_PNG} ({cols*PW}x{rows*PH})")


if __name__ == "__main__":
    main()
