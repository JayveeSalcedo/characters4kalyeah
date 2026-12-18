"""
Export ALL Approved C03_Inggo (Striker — Saranggola) Assets from Blender 5.3 into KALYEAH_BLEND_Playtest_Unity:
  1. 13 C03_Inggo Character Animation FBXs (30 fps, 0 .scale fcurves) -> Assets/Characters/C03_Inggo/Animations/
  2. 1 Shared Target Hit Animation (AN_Shared_Target_Saranggola_MarkedHit) baked natively onto ALL 12 canonical Youngstars!
  3. 7 Organic Natural Wind & Paper VFX Mesh FBXs -> Assets/Resources/InggoVFX/
  4. 3 Existing AAA Hero Props (SM_Prop_Kite, SM_Prop_KiteReel, SM_Prop_PaperPlane) + 2K PBR Textures -> Assets/Resources/InggoVFX/
"""

import os
import sys
import shutil
import bpy

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_inggo_animations as inggo_anim

FINAL_CHARS_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters"
UNITY_ROOT      = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity"
UNITY_CHARS_DIR = os.path.join(UNITY_ROOT, "Assets", "Characters")
UNITY_ANIM_DIR  = os.path.join(UNITY_CHARS_DIR, "C03_Inggo", "Animations")
UNITY_SHARED_DIR = os.path.join(UNITY_CHARS_DIR, "Shared_Animations")
UNITY_VFX_DIR   = os.path.join(UNITY_ROOT, "Assets", "Resources", "InggoVFX")
UNITY_TEX_DIR   = os.path.join(UNITY_VFX_DIR, "Textures")

BLEND_ANIMS = os.path.join(FINAL_CHARS_DIR, "C03_Inggo", "C03_Inggo_Skills_Showcase.blend")
BLEND_VFX   = os.path.join(FINAL_CHARS_DIR, "C03_Inggo", "C03_Inggo_VFX_Review.blend")

ALL_12_KIDS = [
    "C01_Narda", "C02_Jumong", "C03_Inggo", "C04_Jopay",
    "C05_Oriang", "C06_Paeng", "C07_Kikay", "C08_Karding",
    "C09_Manoy", "C10_Tere", "C11_Pamela", "C12_Domeng",
]

os.makedirs(UNITY_ANIM_DIR, exist_ok=True)
os.makedirs(UNITY_SHARED_DIR, exist_ok=True)
os.makedirs(UNITY_VFX_DIR, exist_ok=True)
os.makedirs(UNITY_TEX_DIR, exist_ok=True)


def strip_scale_fcurves(act):
    if act is None:
        return
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for cb in getattr(strip, "channelbags", []):
                for fc in list(cb.fcurves):
                    if fc.data_path.endswith(".scale"):
                        cb.fcurves.remove(fc)


def export_armature_clip_fbx(arm, act, out_fbx, f_start, f_end):
    sc = bpy.context.scene
    sc.render.fps = 30
    sc.render.fps_base = 1.0

    arm.location = (0.0, 0.0, 0.0)
    arm.rotation_mode = "XYZ"
    arm.rotation_euler = (0.0, 0.0, 0.0)
    arm.scale = (1.0, 1.0, 1.0)
    if arm.animation_data and arm.animation_data.nla_tracks:
        for tr in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(tr)

    arm.animation_data_create()
    arm.animation_data.action = act
    sc.frame_start = f_start
    sc.frame_end = f_end
    sc.frame_set(f_start)
    bpy.context.view_layer.update()

    for o in bpy.data.objects:
        o.select_set(False)
    arm.hide_viewport = False
    arm.hide_set(False)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm

    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        object_types={'ARMATURE'},
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        use_armature_deform_only=False,
        add_leaf_bones=False,
        primary_bone_axis='Y',
        secondary_bone_axis='X',
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=0.0,
    )
    return os.path.getsize(out_fbx)


def export_static_mesh_fbx(obj, out_fbx):
    for o in bpy.data.objects:
        o.select_set(False)
    obj.hide_viewport = False
    obj.hide_set(False)
    if obj.animation_data:
        obj.animation_data_clear()
    orig_parent = obj.parent
    orig_loc = obj.location.copy()
    orig_rot = obj.rotation_euler.copy()
    orig_sc  = obj.scale.copy()
    obj.parent = None
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_mode = 'XYZ'
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()

    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        object_types={'MESH'},
        use_mesh_modifiers=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z',
        axis_up='Y',
        bake_anim=False,
        mesh_smooth_type='FACE',
    )
    obj.parent = orig_parent
    obj.location = orig_loc
    obj.rotation_euler = orig_rot
    obj.scale = orig_sc
    return os.path.getsize(out_fbx)


def export_hierarchy_mesh_fbx(parent_obj, child_objs, out_fbx):
    """Export a 2-part parent/child static prop cleanly at world origin while preserving child pivot offset."""
    for o in bpy.data.objects:
        o.select_set(False)
    orig_parent = parent_obj.parent
    orig_loc = parent_obj.location.copy()
    orig_rot = parent_obj.rotation_euler.copy()
    orig_sc  = parent_obj.scale.copy()
    orig_child_rots = [(c, c.rotation_euler.copy()) for c in child_objs]

    parent_obj.hide_viewport = False
    parent_obj.hide_set(False)
    parent_obj.parent = None
    parent_obj.location = (0.0, 0.0, 0.0)
    parent_obj.rotation_mode = 'XYZ'
    parent_obj.rotation_euler = (0.0, 0.0, 0.0)
    parent_obj.scale = (1.0, 1.0, 1.0)
    parent_obj.select_set(True)
    for c in child_objs:
        c.hide_viewport = False
        c.hide_set(False)
        c.rotation_mode = 'XYZ'
        c.rotation_euler = (0.0, 0.0, 0.0)
        c.select_set(True)
    bpy.context.view_layer.objects.active = parent_obj
    bpy.context.view_layer.update()

    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        object_types={'MESH'},
        use_mesh_modifiers=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        bake_anim=False,
        mesh_smooth_type='FACE',
    )

    parent_obj.parent = orig_parent
    parent_obj.location = orig_loc
    parent_obj.rotation_euler = orig_rot
    parent_obj.scale = orig_sc
    for c, r in orig_child_rots:
        c.rotation_euler = r
    return os.path.getsize(out_fbx)


def main():
    inggo_only = "--inggo-only" in sys.argv
    print("\n=== [1/4] EXPORTING 13 C03_INGGO ANIMATION CLIPS ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_ANIMS)
    arm = bpy.data.objects["C03_Inggo_Armature"]
    clips = [
        ("AN_C03_Inggo_PaperPlane_Equip",       1, 22),
        ("AN_C03_Inggo_PaperPlane_HoldLoop",    1, 48),
        ("AN_C03_Inggo_PaperPlane_ThrowRecoil", 1, 34),
        ("AN_C03_Inggo_KiteGlide_Launch",       1, 22),
        ("AN_C03_Inggo_KiteGlide_Loop",         1, 28),
        ("AN_C03_Inggo_KiteGlide_BankL",        1, 24),
        ("AN_C03_Inggo_KiteGlide_BankR",        1, 24),
        ("AN_C03_Inggo_KiteGlide_Land",         1, 26),
        ("AN_C03_Inggo_KiteSoar_Ascent",        1, 26),
        ("AN_C03_Inggo_KiteSoar_Loop",          1, 28),
        ("AN_C03_Inggo_KiteSoar_ThrowR",        1, 18),
        ("AN_C03_Inggo_KiteSoar_ThrowFinale",   1, 24),
        ("AN_C03_Inggo_KiteSoar_Land",          1, 28),
    ]
    for name, f0, f1 in clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing action {name} in {BLEND_ANIMS}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(arm, act, out_p, f0, f1)
        print(f"  [INGGO ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    if not inggo_only:
        print("\n=== [2/4] BAKING SHARED TARGET CLIP ONTO ALL 12 YOUNGSTARS ===")
        for kid in ALL_12_KIDS:
            kid_blend = os.path.join(FINAL_CHARS_DIR, kid, f"{kid}.blend")
            bpy.ops.wm.open_mainfile(filepath=kid_blend)
            k_arm = bpy.data.objects.get(f"{kid}_Armature")
            assert k_arm is not None, f"Missing {kid}_Armature in {kid_blend}"
            k_mesh = bpy.data.objects.get(f"{kid}_LOD0") or next((o for o in bpy.data.objects if o.type == 'MESH' and kid in o.name), None)
            canonical_bones = [b.name for b in k_arm.data.bones]
            act_name = f"AN_{kid}_Target_Saranggola_MarkedHit"
            act = inggo_anim.bake_canonical_action(k_arm, k_mesh, act_name, 24, inggo_anim.eval_shared_marked_hit, canonical_bones)
            strip_scale_fcurves(act)
            kid_anim_dir = os.path.join(UNITY_CHARS_DIR, kid, "Animations")
            os.makedirs(kid_anim_dir, exist_ok=True)
            out_p = os.path.join(kid_anim_dir, f"{act_name}.fbx")
            sz = export_armature_clip_fbx(k_arm, act, out_p, 1, 24)
            if kid == "C04_Jopay":
                shutil.copy2(out_p, os.path.join(UNITY_SHARED_DIR, "AN_Shared_Target_Saranggola_MarkedHit.fbx"))
            print(f"  [SHARED TARGET] {act_name}.fbx ({sz//1024} KB)")
    else:
        print("\n=== [2/4] SKIPPING OTHER CHARACTERS (--inggo-only scope!) ===")

    print("\n=== [3/4] EXPORTING 7 DE-NOISED ORGANIC VFX MESHES + 2-PART SPINNING KARETE REEL ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_VFX)
    vfx_exports = [
        ("FX_Inggo_RecoilGustRing",       "SM_FX_Inggo_RecoilGustRing.fbx"),
        ("FX_Inggo_WindSlipstreamRibbon", "SM_FX_Inggo_WindSlipstreamRibbon.fbx"),
        ("FX_Inggo_PaperScrapsCluster",   "SM_FX_Inggo_PaperScrapsCluster.fbx"),
        ("FX_Inggo_ThermalUpdraftSwirl",  "SM_FX_Inggo_ThermalUpdraftSwirl.fbx"),
        ("FX_Inggo_GroundPreviewRing",    "SM_FX_Inggo_GroundPreviewRing.fbx"),
        ("FX_Inggo_TargetMarkHalo",       "SM_FX_Inggo_TargetMarkHalo.fbx"),
        ("FX_Inggo_KiteBuntotTail",       "SM_FX_Inggo_KiteBuntotTail.fbx"),
    ]
    for obj_name, fbx_name in vfx_exports:
        ob = bpy.data.objects.get(obj_name)
        assert ob is not None, f"Missing VFX mesh {obj_name} in {BLEND_VFX}"
        out_p = os.path.join(UNITY_VFX_DIR, fbx_name)
        sz = export_static_mesh_fbx(ob, out_p)
        print(f"  [VFX MESH] {fbx_name} ({sz//1024} KB)")

    reel_static = bpy.data.objects.get("SM_Prop_KiteReel_Static")
    reel_spin   = bpy.data.objects.get("SM_Prop_KiteReel_Spinner")
    if reel_static is not None and reel_spin is not None:
        out_reel = os.path.join(UNITY_VFX_DIR, "SM_Prop_KiteReel.fbx")
        sz = export_hierarchy_mesh_fbx(reel_static, [reel_spin], out_reel)
        print(f"  [2-PART KARETE REEL] SM_Prop_KiteReel.fbx ({sz//1024} KB)")

    print("\n=== [4/4] VERIFYING HERO PROPS & 2K PBR TEXTURES ===")
    prop_copies = [
        ("/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/export/SM_Prop_Kite.fbx", "SM_Prop_Kite.fbx"),
        ("/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/export/SM_Prop_PaperPlane.fbx", "SM_Prop_PaperPlane.fbx"),
    ]
    for src, dst_name in prop_copies:
        dst = os.path.join(UNITY_VFX_DIR, dst_name)
        shutil.copy2(src, dst)
        print(f"  [PROP FBX] {dst_name} ({os.path.getsize(dst)//1024} KB)")

    tex_copies = [
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/textures/T_Kite_BC.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/textures/T_Kite_N.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/textures/T_Kite_R.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite/textures/T_Kite_AO.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite_reel/textures/T_KiteReel_BC.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite_reel/textures/T_KiteReel_N.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite_reel/textures/T_KiteReel_R.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_kite_reel/textures/T_KiteReel_AO.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/textures/T_PaperPlane_BC.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/textures/T_PaperPlane_N.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/textures/T_PaperPlane_R.png",
        "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/stylized_paper_plane/textures/T_PaperPlane_AO.png",
    ]
    for src in tex_copies:
        dst = os.path.join(UNITY_TEX_DIR, os.path.basename(src))
        shutil.copy2(src, dst)
        print(f"  [PROP TEX] {os.path.basename(src)} ({os.path.getsize(dst)//1024} KB)")

    print("\n[INGGO UNITY EXPORT COMPLETE!]")


if __name__ == "__main__":
    main()
