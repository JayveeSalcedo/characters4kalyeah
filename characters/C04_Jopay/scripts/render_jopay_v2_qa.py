"""
C04_Jopay V2 — Sunlit Escolta EEVEE 3x2 Verification Sheet Renderer
Renders 6 crisp panels (2880x1080 -> 3 columns x 2 rows of 960x540) into jopay_v2_qa.png:
  1. Hero 3/4: Upgraded Tabo (V-spout + live slosh water + spout pour arc) + Sili Labuyo (upturned + 5-petal calyx)
  2. De-Noised Water Splash Wave (65% clean interior) + 4-Plume Droplet Arc + Sleek Cleanse Aura
  3. De-Noised Rescue Ripple Pool + Hollow-Center Sili Burst + Ankle-Height Freeze Lock Ring
  4. TPS Back View — Sunlit Escolta Concrete Readability Across All VFX
  5. Authentic Filipino Sili-Tubig Freeze Pose (Mouth-Fanning "ANGHANG! TUBIG!" inside Freeze Lock Ring!)
  6. Live Action Check: Jopay Pouring Water Rescue (with live Pour Arc) & Clean Pepper Tag Hold Silhouette!

Blender 5.3 APIs:
  - scene.render.engine = 'BLENDER_EEVEE'
  - AgX view transform
  - bpy.data.libraries.load + bpy.data + mathutils
"""

import os
import sys
import math
import argparse
import numpy as np
import bpy
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_jopay_props_vfx as vfx_mod
import build_jopay_animations as anim_mod

JOPAY_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay"
BLEND_VFX = os.path.join(JOPAY_DIR, "C04_Jopay_VFX_Review.blend")
BLEND_ANIMS = os.path.join(JOPAY_DIR, "C04_Jopay_Skills_Showcase.blend")

MM = 0.001


def render_panel(cam_obj, label, tmp_path, pw=960, ph=540):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = pw
    sc.render.resolution_y = ph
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
    sc.view_settings.exposure = 0.0
    sc.camera = cam_obj
    sc.render.filepath = tmp_path
    bpy.ops.render.render(write_still=True)

    im = bpy.data.images.load(tmp_path, check_existing=False)
    arr = np.array(im.pixels[:], dtype=np.float32).reshape((ph, pw, 4))
    bpy.data.images.remove(im)
    try:
        os.remove(tmp_path)
    except OSError:
        pass

    vfx_mod.stamp_label(arr, label, x0=12, y_top=ph - 12, scale=2)
    return arr


def mount_v2_prop_to_hand(prop_obj, arm, forward_offset=0.042, tilt_deg=0.0):
    """Anchor V2 hero prop (-Y forward, +Z up) cleanly into Jopay's right hand_r."""
    pb = arm.pose.bones["hand_r"]
    hm = arm.matrix_world @ pb.matrix
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()

    rest_r = pb.bone.matrix_local.to_3x3().normalized()
    palm_loc = rest_r.inverted() @ Vector((1.0, 0.0, 0.0))
    palm_loc.y = 0.0
    palm_loc.normalize()
    palm_w = (hm.to_3x3() @ palm_loc).normalized()

    # V2 hero props point forward along -Y (cup/chili tip along -Y), handle along +Y!
    t_neg_y = hand_y
    t_y = -t_neg_y
    up_hint = Vector((0.0, 0.0, 1.0))
    t_x = t_y.cross(up_hint)
    if t_x.length < 1e-4:
        t_x = Vector((1.0, 0.0, 0.0))
    t_x.normalize()
    t_z = t_x.cross(t_y).normalized()

    rot3 = Matrix((t_x, t_y, t_z)).transposed()
    if abs(tilt_deg) > 1e-3:
        rot3 = rot3 @ Euler((math.radians(tilt_deg * 0.72), math.radians(-tilt_deg * 0.45), 0.0), 'XYZ').to_matrix()

    grip_pos = hand_origin + hand_y * forward_offset + palm_w * 0.010
    prop_obj.matrix_world = Matrix.Translation(grip_pos) @ rot3.to_4x4()


def render_v2_qa_sheet(out_png):
    tmp_dir = "/tmp/jopay_v2_qa_tmp"
    os.makedirs(tmp_dir, exist_ok=True)
    out_dir = os.path.dirname(out_png)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    pw, ph = 960, 540
    panels = []

    # --- PART A: Panels 1..4 from C04_Jopay_VFX_Review.blend ---
    bpy.ops.wm.open_mainfile(filepath=BLEND_VFX)
    vfx_mod.ensure_jopay_textures()

    # Make Panel 1 camera framed cleanly with full Jopay headroom, full V-spout pour arc & upturned sili!
    cam1 = bpy.data.objects["CAM_QA_1_PropsScale"]
    cam1.location = Vector((-0.08, -2.02, 0.94))
    cam1.rotation_euler = (Vector((-0.06, -0.08, 0.55)) - cam1.location).normalized().to_track_quat('-Z', 'Y').to_euler()

    panels.append(render_panel(
        cam1,
        "1: V2 TABO V-SPOUT + SLOSH + POUR ARC + SILI",
        os.path.join(tmp_dir, "_tmp_v2_p1.png"), pw, ph,
    ))
    panels.append(render_panel(
        bpy.data.objects["CAM_QA_2_WaterVFX"],
        "2: V2 WATER SPLASH - OPEN CENTER + 4-PLUME DROPS",
        os.path.join(tmp_dir, "_tmp_v2_p2.png"), pw, ph,
    ))
    panels.append(render_panel(
        bpy.data.objects["CAM_QA_3_RescueSiliVFX"],
        "3: V2 RESCUE POOL + HOLLOW SILI BURST + FREEZE",
        os.path.join(tmp_dir, "_tmp_v2_p3.png"), pw, ph,
    ))
    panels.append(render_panel(
        bpy.data.objects["CAM_QA_4_TPS_Daylight"],
        "4: TPS BACK VIEW - SUNLIT CONCRETE READABILITY",
        os.path.join(tmp_dir, "_tmp_v2_p4.png"), pw, ph,
    ))

    # --- PART B: Panels 5..6 — Authentic Sili-Tubig Freeze Pose + Live Prop Action on Sunlit Stage! ---
    bpy.ops.wm.open_mainfile(filepath=BLEND_ANIMS)
    vfx_mod.ensure_jopay_textures()

    # Replace dark checker floor with bright sunlit Escolta concrete + Manila sun so lighting matches Panels 1..4!
    old_floor = bpy.data.objects.get("SM_Showcase_Floor")
    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)
    col_stage = vfx_mod.ensure_collection("COL_Stage_V2QA")
    vfx_mod.build_sunlit_escolta_stage(col_stage)

    # Hide quick proxy showcase props from build_jopay_animations.py
    for pname in ("PROP_Tabo_Pivot", "SM_Prop_Tabo_Showcase", "PROP_Sili_Pivot", "SM_Prop_Sili_Showcase"):
        po = bpy.data.objects.get(pname)
        if po:
            po.hide_viewport = True
            po.hide_render = True

    # Append real V2 hero props & VFX from C04_Jopay_VFX_Review.blend!
    want_vfx = {
        "SM_Prop_Tabo", "SM_Prop_TaboWater", "FX_Jopay_TaboPourArc",
        "SM_Prop_SiliLabuyo", "SM_Prop_SiliCalyxStem",
        "FX_Jopay_FreezeLockRing", "FX_Jopay_RescueRipplePool",
    }
    with bpy.data.libraries.load(BLEND_VFX, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want_vfx]
    col_live = vfx_mod.ensure_collection("COL_Live_V2_Props")
    for name in want_vfx:
        ob = bpy.data.objects.get(name)
        if ob:
            anim_mod.link_exclusively(ob, col_live)
            ob.hide_viewport = False
            ob.hide_render = False

    jopay_arm = bpy.data.objects["C04_Jopay_Armature"]
    inggo_arm = bpy.data.objects["C03_Inggo_Armature"]
    ob_tabo = bpy.data.objects["SM_Prop_Tabo"]
    ob_pour = bpy.data.objects["FX_Jopay_TaboPourArc"]
    ob_sili = bpy.data.objects["SM_Prop_SiliLabuyo"]
    ob_freeze = bpy.data.objects["FX_Jopay_FreezeLockRing"]
    ob_rescue = bpy.data.objects["FX_Jopay_RescueRipplePool"]

    # Panel 5: Authentic Filipino Sili-Tubig Mouth-Fanning Freeze Pose on C03_Inggo inside V2 Ankle FreezeLockRing!
    inggo_arm.location = Vector((2.40, 0.0, 0.0))
    inggo_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    inggo_arm.animation_data.action = bpy.data.actions["AN_Shared_Target_Sili_Frozen"]
    bpy.context.scene.frame_set(4)  # Peak crisp mouth-fanning + left hand pleading "TUBIG!"
    bpy.context.view_layer.update()

    ob_freeze.location = Vector((2.40, 0.0, 0.005))
    ob_freeze.rotation_euler = Euler((0.0, 0.0, math.radians(18.0)), 'XYZ')
    ob_rescue.hide_render = True

    cam5 = vfx_mod.make_aimed_camera(
        col_stage, "CAM_V2_5_SiliFreezePose",
        loc=(1.32, -2.18, 0.94), target=(2.40, -0.02, 0.48), lens=40.0,
    )
    panels.append(render_panel(
        cam5,
        "5: V2 SILI-TUBIG FREEZE - MOUTH FAN + LOCK RING",
        os.path.join(tmp_dir, "_tmp_v2_p5.png"), pw, ph,
    ))

    # Panel 6: Jopay Water Rescue Pouring Live Stream onto Grounded Downed Buddy!
    jopay_arm.location = Vector((0.0, 0.0, 0.0))
    jopay_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    jopay_arm.animation_data.action = bpy.data.actions["AN_C04_Jopay_WaterRescue_ChannelLoop"]

    # Pose Inggo downed at identity orientation first via baked action frame 2, THEN place facing Jopay!
    inggo_arm.location = Vector((-0.04, -0.96, 0.0))
    inggo_arm.rotation_euler = Euler((0.0, 0.0, math.radians(174.0)), 'XYZ')
    inggo_arm.animation_data.action = bpy.data.actions["AN_Shared_Target_Sili_ReviveRise"]

    # Strip/freeze Inggo's action at frame 2 while Jopay plays frame 18 by baking Inggo's frame-2 pose directly
    bpy.context.scene.frame_set(2)
    bpy.context.view_layer.update()
    inggo_f2_poses = {
        pb.name: (pb.location.copy(), pb.rotation_quaternion.copy())
        for pb in inggo_arm.pose.bones
    }
    inggo_arm.animation_data.action = None

    bpy.context.scene.frame_set(18)  # Peak rhythmic pour on Jopay!
    for bname, (loc_b, rot_b) in inggo_f2_poses.items():
        pb = inggo_arm.pose.bones[bname]
        pb.rotation_mode = 'QUATERNION'
        pb.location = loc_b
        pb.rotation_quaternion = rot_b
    bpy.context.view_layer.update()

    mount_v2_prop_to_hand(ob_tabo, jopay_arm, forward_offset=0.042, tilt_deg=44.0)
    ob_pour.hide_render = False
    ob_pour.scale = Vector((0.88, 0.85, 0.88))
    ob_sili.hide_render = True
    ob_sili_calyx = bpy.data.objects.get("SM_Prop_SiliCalyxStem")
    if ob_sili_calyx:
        ob_sili_calyx.hide_render = True
    ob_freeze.hide_render = True
    ob_rescue.hide_render = False
    ob_rescue.location = Vector((-0.02, -0.48, 0.006))
    ob_rescue.scale = Vector((0.84, 0.84, 0.84))

    cam6 = vfx_mod.make_aimed_camera(
        col_stage, "CAM_V2_6_RescuePourAction",
        loc=(-1.78, -0.58, 0.82), target=(-0.02, -0.46, 0.42), lens=40.0,
    )
    panels.append(render_panel(
        cam6,
        "6: V2 WATER RESCUE POUR STREAM + DE-NOISED POOL",
        os.path.join(tmp_dir, "_tmp_v2_p6.png"), pw, ph,
    ))

    # --- Composite 3x2 Contact Sheet (2888 x 1084) ---
    pad = 4
    full_w = pw * 3 + pad * 2
    full_h = ph * 2 + pad
    canvas = np.zeros((full_h, full_w, 4), dtype=np.float32)
    canvas[:, :, :3] = 0.08
    canvas[:, :, 3] = 1.0

    # Top Row: Panels 1, 2, 3
    canvas[ph + pad : full_h, 0 : pw, :]                         = panels[0]
    canvas[ph + pad : full_h, pw + pad : pw * 2 + pad, :]        = panels[1]
    canvas[ph + pad : full_h, pw * 2 + pad * 2 : full_w, :]      = panels[2]
    # Bottom Row: Panels 4, 5, 6
    canvas[0 : ph, 0 : pw, :]                                    = panels[3]
    canvas[0 : ph, pw + pad : pw * 2 + pad, :]                   = panels[4]
    canvas[0 : ph, pw * 2 + pad * 2 : full_w, :]                 = panels[5]

    out_img = bpy.data.images.new("QA_Jopay_V2_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[V2 QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=str, required=True)
    args = parser.parse_args(argv)
    render_v2_qa_sheet(args.out)
