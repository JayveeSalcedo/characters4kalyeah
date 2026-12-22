"""
Export ALL Approved C11_Pamela (Controller — Holens, Patintero, Bangkang Papel) Assets from Blender 5.3
directly into KALYEAH_BLEND_Playtest_Unity:
  1. 9 C11_Pamela Character Animation FBXs (30 fps, 0 .scale fcurves) -> Assets/Characters/C11_Pamela/Animations/
  2. 1 Shared Target Clip (AN_<Hero>_Target_Holens_Trip, 22f) baked natively onto ALL 12 Youngstars!
  3. 3 Watertight Hero Props + 5 Organic Street-Game/Origami VFX Meshes -> Assets/Resources/PamelaVFX/
"""

import os
import sys
import shutil
import bpy

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C11_Pamela/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_pamela_animations as pamela_anim

FINAL_CHARS_DIR  = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters"
UNITY_ROOT       = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity"
UNITY_CHARS_DIR  = os.path.join(UNITY_ROOT, "Assets", "Characters")
UNITY_ANIM_DIR   = os.path.join(UNITY_CHARS_DIR, "C11_Pamela", "Animations")
UNITY_SHARED_DIR = os.path.join(UNITY_CHARS_DIR, "Shared_Animations")
UNITY_VFX_DIR    = os.path.join(UNITY_ROOT, "Assets", "Resources", "PamelaVFX")

BLEND_ANIMS = os.path.join(FINAL_CHARS_DIR, "C11_Pamela", "C11_Pamela_AllSkills_Animations.blend")
BLEND_VFX   = os.path.join(FINAL_CHARS_DIR, "C11_Pamela", "C11_Pamela_Props_VFX_Master.blend")

ALL_12_KIDS = [
    "C01_Narda", "C02_Jumong", "C03_Inggo", "C04_Jopay",
    "C05_Oriang", "C06_Paeng", "C07_Kikay", "C08_Karding",
    "C09_Manoy", "C10_Tere", "C11_Pamela", "C12_Domeng",
]

os.makedirs(UNITY_ANIM_DIR, exist_ok=True)
os.makedirs(UNITY_SHARED_DIR, exist_ok=True)
os.makedirs(UNITY_VFX_DIR, exist_ok=True)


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


def main():
    print("\n=== [1/3] EXPORTING 9 C11_PAMELA ANIMATION CLIPS ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_ANIMS)
    arm = bpy.data.objects["C11_Pamela_Armature"]
    clips = [
        ("AN_C11_Pamela_Holens_Equip",       1, 22),
        ("AN_C11_Pamela_Holens_HoldLoop",    1, 48),
        ("AN_C11_Pamela_Holens_SpillCast",   1, 28),
        ("AN_C11_Pamela_Patintero_Equip",    1, 22),
        ("AN_C11_Pamela_Patintero_HoldLoop", 1, 48),
        ("AN_C11_Pamela_Patintero_DrawCast", 1, 32),
        ("AN_C11_Pamela_Boat_Equip",         1, 22),
        ("AN_C11_Pamela_Boat_Launch",        1, 28),
        ("AN_C11_Pamela_Boat_SteerLoop",     1, 48),
    ]
    for name, f0, f1 in clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing action {name} in {BLEND_ANIMS}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(arm, act, out_p, f0, f1)
        print(f"  [PAMELA ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    skip_shared = "--skip-shared-target" in argv

    if not skip_shared:
        print("\n=== [2/3] BAKING SHARED Target_Holens_Trip (22f) ONTO ALL 12 YOUNGSTARS ===")
        shared_specs = [
            ("Target_Holens_Trip", 22, pamela_anim.eval_target_holens_trip),
        ]
        for kid in ALL_12_KIDS:
            kid_blend = os.path.join(FINAL_CHARS_DIR, kid, f"{kid}.blend")
            bpy.ops.wm.open_mainfile(filepath=kid_blend)
            k_arm = bpy.data.objects.get(f"{kid}_Armature")
            assert k_arm is not None, f"Missing {kid}_Armature in {kid_blend}"
            k_mesh = bpy.data.objects.get(f"{kid}_LOD0") or next((o for o in bpy.data.objects if o.type == 'MESH' and kid in o.name), None)
            canonical_bones = [b.name for b in k_arm.data.bones]
            kid_anim_dir = os.path.join(UNITY_CHARS_DIR, kid, "Animations")
            os.makedirs(kid_anim_dir, exist_ok=True)
            for suffix, n_f, eval_fn in shared_specs:
                act_name = f"AN_{kid}_{suffix}"
                act = pamela_anim.bake_canonical_action(k_arm, k_mesh, act_name, n_f, eval_fn, canonical_bones)
                strip_scale_fcurves(act)
                out_p = os.path.join(kid_anim_dir, f"{act_name}.fbx")
                sz = export_armature_clip_fbx(k_arm, act, out_p, 1, n_f)
                if kid == "C03_Inggo":
                    shutil.copy2(out_p, os.path.join(UNITY_SHARED_DIR, f"AN_Shared_{suffix}.fbx"))
                print(f"  [SHARED] {act_name}.fbx ({n_f}f, {sz//1024} KB)")
    else:
        print("\n=== [2/3] SKIPPED SHARED Target_Holens_Trip (--skip-shared-target) ===")

    print("\n=== [3/3] EXPORTING 3 HERO PROPS + 5 ORGANIC VFX MESHES ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_VFX)
    exports = [
        ("SM_Prop_HolenMarble",            "SM_Prop_HolenMarble.fbx"),
        ("SM_Prop_ChalkStick",             "SM_Prop_ChalkStick.fbx"),
        ("SM_Prop_PaperSwanBoat",          "SM_Prop_PaperSwanBoat.fbx"),
        ("SM_FX_Pamela_HolensSpillField",  "SM_FX_Pamela_HolensSpillField.fbx"),
        ("SM_FX_Pamela_PatinteroTrapLine", "SM_FX_Pamela_PatinteroTrapLine.fbx"),
        ("SM_FX_Pamela_PatinteroWall",     "SM_FX_Pamela_PatinteroWall.fbx"),
        ("SM_FX_Pamela_BoatWakeRipple",    "SM_FX_Pamela_BoatWakeRipple.fbx"),
        ("SM_FX_Pamela_GroundPreviewRing", "SM_FX_Pamela_GroundPreviewRing.fbx"),
    ]
    for obj_name, fbx_name in exports:
        ob = bpy.data.objects.get(obj_name)
        assert ob is not None, f"Missing object {obj_name} in {BLEND_VFX}"
        out_p = os.path.join(UNITY_VFX_DIR, fbx_name)
        sz = export_static_mesh_fbx(ob, out_p)
        print(f"  [PAMELA ASSET] {fbx_name} ({sz//1024} KB)")

    print("\n[PAMELA UNITY EXPORT COMPLETE!]")


if __name__ == "__main__":
    main()
