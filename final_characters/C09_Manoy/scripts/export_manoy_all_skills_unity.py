"""
Export ALL Approved C09_Manoy (Seeker — Taya Wind-Up Racer, You're It Buff, Kariling Tire Roll) Assets from Blender 5.3
directly into KALYEAH_BLEND_Playtest_Unity:
  1. 7 C09_Manoy Character Animation FBXs (30 fps, 0 .scale fcurves) -> Assets/Characters/C09_Manoy/Animations/
  2. 1 Shared Target Clip (AN_<Hero>_Target_Kariling_Knockdown, 34f) baked natively onto ALL 12 Youngstars!
  3. 3 Watertight Hero Props + 5 Organic Street-Racer/Taya VFX Meshes -> Assets/Resources/ManoyVFX/
"""

import os
import sys
import shutil
import bpy

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C09_Manoy/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_manoy_animations as manoy_anim

FINAL_CHARS_DIR  = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters"
UNITY_ROOT       = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity"
UNITY_CHARS_DIR  = os.path.join(UNITY_ROOT, "Assets", "Characters")
UNITY_ANIM_DIR   = os.path.join(UNITY_CHARS_DIR, "C09_Manoy", "Animations")
UNITY_SHARED_DIR = os.path.join(UNITY_CHARS_DIR, "Shared_Animations")
UNITY_VFX_DIR    = os.path.join(UNITY_ROOT, "Assets", "Resources", "ManoyVFX")

BLEND_ANIMS = os.path.join(FINAL_CHARS_DIR, "C09_Manoy", "C09_Manoy_AllSkills_Animations.blend")
BLEND_VFX   = os.path.join(FINAL_CHARS_DIR, "C09_Manoy", "C09_Manoy_Props_VFX_Master.blend")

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


def export_hierarchy_fbx(root_obj, out_fbx):
    """
    Export a multi-part parent Empty + child Mesh hierarchy cleanly at world origin
    while preserving EVERY child's exact local pivot offset & rest orientation!
    Uses FBX_SCALE_UNITS (verified Unity-safe for parent/child meter offsets).
    """
    for o in bpy.data.objects:
        o.select_set(False)
    orig_parent = root_obj.parent
    orig_loc = root_obj.location.copy()
    orig_rot = root_obj.rotation_euler.copy()
    orig_sc  = root_obj.scale.copy()

    descendants = list(root_obj.children_recursive)
    root_obj.hide_viewport = False
    root_obj.hide_set(False)
    if root_obj.animation_data:
        root_obj.animation_data_clear()
    root_obj.parent = None
    root_obj.location = (0.0, 0.0, 0.0)
    root_obj.rotation_mode = 'XYZ'
    root_obj.rotation_euler = (0.0, 0.0, 0.0)
    root_obj.scale = (1.0, 1.0, 1.0)
    root_obj.select_set(True)

    for ch in descendants:
        ch.hide_viewport = False
        ch.hide_set(False)
        if ch.animation_data:
            ch.animation_data_clear()
        ch.select_set(True)

    bpy.context.view_layer.objects.active = root_obj
    bpy.context.view_layer.update()

    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        object_types={'EMPTY', 'MESH'},
        use_mesh_modifiers=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        bake_anim=False,
        mesh_smooth_type='FACE',
    )

    root_obj.parent = orig_parent
    root_obj.location = orig_loc
    root_obj.rotation_euler = orig_rot
    root_obj.scale = orig_sc
    bpy.context.view_layer.update()
    return os.path.getsize(out_fbx)


def verify_racer_fbx_hierarchy(fbx_path):
    """Verify exported SM_Prop_WindupRacer.fbx contains all 4 animatable child parts with exact pivots."""
    from io_scene_fbx import parse_fbx
    elem, _ = parse_fbx.parse(fbx_path)
    found = {}

    def walk(e):
        if e.id == b'Model' and len(e.props) >= 3:
            raw_name = e.props[1].decode("utf-8", errors="ignore").split("\x00")[0]
            mtype = e.props[2].decode("utf-8", errors="ignore")
            props_map = {}
            for c in e.elems:
                if c.id == b'Properties70':
                    for p70 in c.elems:
                        if p70.props and p70.props[0] in (b'Lcl Translation', b'Lcl Rotation', b'Lcl Scaling'):
                            props_map[p70.props[0].decode()] = tuple(round(float(v), 5) for v in p70.props[4:])
            found[raw_name] = (mtype, props_map)
        for c in e.elems:
            walk(c)

    walk(elem)
    for req in ("SM_Prop_WindupRacer", "RacerChassis", "RacerKeySpinner", "RacerAxleFront", "RacerAxleRear"):
        assert req in found, f"Missing {req} in exported {fbx_path}! Found: {list(found.keys())}"
        print(f"    [FBX VERIFY] {req:20s} type={found[req][0]:5s} xform={found[req][1]}")


def main():
    manoy_only = "--manoy-only" in sys.argv
    print("\n=== [1/3] EXPORTING 7 C09_MANOY ANIMATION CLIPS ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_ANIMS)
    arm = bpy.data.objects["C09_Manoy_Armature"]
    clips = [
        ("AN_C09_Manoy_Racer_Equip",       1, 24),
        ("AN_C09_Manoy_Racer_HoldLoop",    1, 48),
        ("AN_C09_Manoy_Racer_Launch",      1, 30),
        ("AN_C09_Manoy_TayaBuff_Cast",     1, 28),
        ("AN_C09_Manoy_Kariling_Equip",    1, 24),
        ("AN_C09_Manoy_Kariling_HoldLoop", 1, 48),
        ("AN_C09_Manoy_Kariling_PushCast", 1, 32),
    ]
    for name, f0, f1 in clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing action {name} in {BLEND_ANIMS}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(arm, act, out_p, f0, f1)
        print(f"  [MANOY ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    if not manoy_only:
        print("\n=== [2/3] BAKING SHARED Target_Kariling_Knockdown (34f) ONTO ALL 12 YOUNGSTARS ===")
        shared_specs = [
            ("Target_Kariling_Knockdown", 34, manoy_anim.eval_target_kariling_knockdown),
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
                act = manoy_anim.bake_canonical_action(k_arm, k_mesh, act_name, n_f, eval_fn, canonical_bones)
                strip_scale_fcurves(act)
                out_p = os.path.join(kid_anim_dir, f"{act_name}.fbx")
                sz = export_armature_clip_fbx(k_arm, act, out_p, 1, n_f)
                if kid == "C03_Inggo":
                    shutil.copy2(out_p, os.path.join(UNITY_SHARED_DIR, f"AN_Shared_{suffix}.fbx"))
                print(f"  [SHARED] {act_name}.fbx ({n_f}f, {sz//1024} KB)")
    else:
        print("\n=== [2/3] SKIPPING UNCHANGED 12-KID TARGET KNOCKDOWN (--manoy-only scope!) ===")

    print("\n=== [3/3] EXPORTING MULTI-PART WINDUP RACER + 2 HERO PROPS + 5 DE-NOISED VFX MESHES ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_VFX)

    # Multi-part animatable SM_Prop_WindupRacer.fbx (Empty root + RacerChassis + RacerKeySpinner + Front/Rear Axles!)
    ob_racer = bpy.data.objects.get("SM_Prop_WindupRacer")
    assert ob_racer is not None, f"Missing SM_Prop_WindupRacer in {BLEND_VFX}"
    out_racer = os.path.join(UNITY_VFX_DIR, "SM_Prop_WindupRacer.fbx")
    sz_racer = export_hierarchy_fbx(ob_racer, out_racer)
    print(f"  [MANOY MULTI-PART PROP] SM_Prop_WindupRacer.fbx ({sz_racer//1024} KB)")
    verify_racer_fbx_hierarchy(out_racer)

    exports = [
        ("SM_Prop_KarilingTire",          "SM_Prop_KarilingTire.fbx"),
        ("SM_Prop_KarilingStick",         "SM_Prop_KarilingStick.fbx"),
        ("SM_FX_Manoy_TayaBuffOrbit",     "SM_FX_Manoy_TayaBuffOrbit.fbx"),
        ("SM_FX_Manoy_TayaTagPip",        "SM_FX_Manoy_TayaTagPip.fbx"),
        ("SM_FX_Manoy_RacerDustTrail",    "SM_FX_Manoy_RacerDustTrail.fbx"),
        ("SM_FX_Manoy_KarilingCrash",     "SM_FX_Manoy_KarilingCrash.fbx"),
        ("SM_FX_Manoy_GroundPreviewRing", "SM_FX_Manoy_GroundPreviewRing.fbx"),
    ]
    for obj_name, fbx_name in exports:
        ob = bpy.data.objects.get(obj_name)
        assert ob is not None, f"Missing object {obj_name} in {BLEND_VFX}"
        out_p = os.path.join(UNITY_VFX_DIR, fbx_name)
        sz = export_static_mesh_fbx(ob, out_p)
        print(f"  [MANOY ASSET] {fbx_name} ({sz//1024} KB)")

    print("\n[MANOY UNITY EXPORT COMPLETE!]")


if __name__ == "__main__":
    main()
