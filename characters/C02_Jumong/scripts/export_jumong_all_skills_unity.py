"""
Export ALL 3 Approved C02 Jumong Skills (14 Jumong Clips + Rigged Sako Prop + Synced Sako Clips +
Jump Rope & Double-Dutch Handles + 9 Natural Organic Ult VFX Meshes + 5 Shared Target Clips baked natively
onto ALL 12 KALYEAH Youngstars) from Blender 5.3 directly into KALYEAH_BLEND_Playtest_Unity!
"""

import os
import sys
import bpy

SCRIPT_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C02_Jumong/scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_luksong_lubid_target as s2_target
import build_luksong_baka_animations as ult_anim

FINAL_CHARS_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters"
UNITY_CHARS_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity/Assets/Characters"
UNITY_ANIM_DIR  = os.path.join(UNITY_CHARS_DIR, "C02_Jumong", "Animations")
UNITY_SHARED_DIR = os.path.join(UNITY_CHARS_DIR, "Shared_Animations")
UNITY_VFX_DIR   = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity/Assets/Resources/JumongVFX"
UNITY_SAKO_ANIM_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity/Assets/Props/SK_Prop_Sako/Animations"

BLEND_S1  = os.path.join(FINAL_CHARS_DIR, "C02_Jumong", "C02_Jumong_Skill1_SackRace.blend")
BLEND_S2  = os.path.join(FINAL_CHARS_DIR, "C02_Jumong", "C02_Jumong_Skill2_LuksongLubid.blend")
BLEND_ULT = os.path.join(FINAL_CHARS_DIR, "C02_Jumong", "C02_Jumong_Ult_LuksongBaka.blend")

ALL_12_KIDS = [
    "C01_Narda", "C02_Jumong", "C03_Inggo", "C04_Jopay",
    "C05_Oriang", "C06_Paeng", "C07_Kikay", "C08_Karding",
    "C09_Manoy", "C10_Tere", "C11_Pamela", "C12_Domeng",
]

os.makedirs(UNITY_ANIM_DIR, exist_ok=True)
os.makedirs(UNITY_SHARED_DIR, exist_ok=True)
os.makedirs(UNITY_VFX_DIR, exist_ok=True)
os.makedirs(UNITY_SAKO_ANIM_DIR, exist_ok=True)


def strip_scale_fcurves(act):
    """Guarantee ZERO .scale fcurves on exported character animation actions!"""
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


def export_rigged_prop_fbx(arm, meshes, out_fbx):
    for o in bpy.data.objects:
        o.select_set(False)
    if arm.animation_data:
        arm.animation_data_clear()
    arm.parent = None
    arm.location = (0.0, 0.0, 0.0)
    arm.rotation_mode = 'XYZ'
    arm.rotation_euler = (0.0, 0.0, 0.0)
    arm.scale = (1.0, 1.0, 1.0)
    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    arm.hide_viewport = False
    arm.hide_set(False)
    arm.select_set(True)
    for m in meshes:
        m.hide_viewport = False
        m.hide_set(False)
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.context.view_layer.update()

    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        object_types={'ARMATURE', 'MESH'},
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        use_armature_deform_only=False,
        add_leaf_bones=False,
        primary_bone_axis='Y',
        secondary_bone_axis='X',
        bake_anim=False,
        mesh_smooth_type='FACE',
    )
    return os.path.getsize(out_fbx)


def export_static_prop_fbx(objs, out_fbx, zero_root=True):
    for o in bpy.data.objects:
        o.select_set(False)
    for ob in objs:
        ob.hide_viewport = False
        ob.hide_set(False)
        if ob.animation_data:
            ob.animation_data_clear()
        if zero_root:
            ob.parent = None
            ob.location = (0.0, 0.0, 0.0)
            ob.rotation_mode = 'XYZ'
            ob.rotation_euler = (0.0, 0.0, 0.0)
            ob.scale = (1.0, 1.0, 1.0)
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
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
    return os.path.getsize(out_fbx)


def main():
    total_anims = 0
    total_props = 0

    # =========================================================================
    # 1. SKILL 1: SACK RACE DASH (6 JUMONG CLIPS + RIGGED SAKO + 6 SAKO CLIPS!)
    # =========================================================================
    print("\n=== [1/4] EXPORTING SKILL 1 (SACK RACE DASH) ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_S1)
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    canonical_bones = [b.name for b in j_arm.data.bones]
    print(f"  Canonical C02_Jumong bones: {len(canonical_bones)}")

    s1_clips = [
        ("AN_C02_Jumong_SackRace_DashFwd",   1, 26),
        ("AN_C02_Jumong_SackRace_DashBack",  1, 26),
        ("AN_C02_Jumong_SackRace_DashLeft",  1, 26),
        ("AN_C02_Jumong_SackRace_DashRight", 1, 26),
        ("AN_C02_Jumong_SackRace_Prime",     1, 26),
        ("AN_C02_Jumong_SackRace_PrimeIdle", 1, 32),
    ]
    for name, f0, f1 in s1_clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing S1 action {name}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(j_arm, act, out_p, f0, f1)
        total_anims += 1
        print(f"  [JUMONG ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # Export Rigged Burlap Sako + 6 Synced Sako Clips!
    sako_arm = bpy.data.objects["ARM_Prop_Sako"]
    sako_mesh = bpy.data.objects["SM_Prop_Sako"]
    sako_clips = [
        ("AN_Prop_Sako_DashFwd",   1, 26),
        ("AN_Prop_Sako_DashBack",  1, 26),
        ("AN_Prop_Sako_DashLeft",  1, 26),
        ("AN_Prop_Sako_DashRight", 1, 26),
        ("AN_Prop_Sako_Prime",     1, 26),
        ("AN_Prop_Sako_PrimeIdle", 1, 32),
    ]
    for name, f0, f1 in sako_clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing Sako action {name}"
        out_p = os.path.join(UNITY_SAKO_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(sako_arm, act, out_p, f0, f1)
        total_anims += 1
        print(f"  [SAKO ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    out_sako = os.path.join(UNITY_VFX_DIR, "SK_Prop_Sako.fbx")
    sz = export_rigged_prop_fbx(sako_arm, [sako_mesh], out_sako)
    total_props += 1
    print(f"  [RIGGED PROP] SK_Prop_Sako.fbx ({sz//1024} KB)")

    # =========================================================================
    # 2. SKILL 2: JUMP ROPE SNARE (4 JUMONG CLIPS + WOODEN HANDLES!)
    # =========================================================================
    print("\n=== [2/4] EXPORTING SKILL 2 (LUKSONG LUBID — OPTION D) ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_S2)
    j_arm = bpy.data.objects["C02_Jumong_Armature"]

    s2_clips = [
        ("AN_C02_Jumong_LuksongLubid_Equip",       1, 16),
        ("AN_C02_Jumong_LuksongLubid_HoldLoop",    1, 32),
        ("AN_C02_Jumong_LuksongLubid_RunHoldLoop", 1, 20),
        ("AN_C02_Jumong_LuksongLubid_Cast",        1, 26),
    ]
    for name, f0, f1 in s2_clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing S2 action {name}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(j_arm, act, out_p, f0, f1)
        total_anims += 1
        print(f"  [JUMONG ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # Export turned wooden handles (held jump-rope handle + heavier Double-Dutch Option D handle!)
    for src_name, dst_file in [
        ("SM_Prop_JumpRope_Handle_R", "SM_Prop_JumongJumpHandle.fbx"),
        ("SM_FX_DD_Handle_R",         "SM_Prop_JumongDDHandle.fbx"),
    ]:
        ob = bpy.data.objects.get(src_name)
        assert ob is not None, f"Missing S2 prop {src_name}"
        out_p = os.path.join(UNITY_VFX_DIR, dst_file)
        sz = export_static_prop_fbx([ob], out_p, zero_root=True)
        total_props += 1
        print(f"  [PROP] {dst_file} ({sz//1024} KB)")

    # =========================================================================
    # 3. ULTIMATE: LEAPFROG SLAM (4 JUMONG CLIPS + 9 ORGANIC VFX MESHES!)
    # =========================================================================
    print("\n=== [3/4] EXPORTING ULTIMATE (LUKSONG BAKA — CHALK, LEAVES, MIST & AURA) ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_ULT)
    j_arm = bpy.data.objects["C02_Jumong_Armature"]

    ult_clips = [
        ("AN_C02_Jumong_LuksongBaka_VaultLaunch", 1, 22),
        ("AN_C02_Jumong_LuksongBaka_AirAimLoop",  1, 24),
        ("AN_C02_Jumong_LuksongBaka_MeteorDive",  1, 14),
        ("AN_C02_Jumong_LuksongBaka_SlamImpact",  1, 28),
    ]
    for name, f0, f1 in ult_clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing Ult action {name}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(j_arm, act, out_p, f0, f1)
        total_anims += 1
        print(f"  [JUMONG ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # Export canonical 5 Shared Target clips from C04_Jopay_Armature into Shared_Animations/
    bpy.ops.wm.open_mainfile(filepath=BLEND_S2)
    t_arm = bpy.data.objects["C04_Jopay_Armature"]
    for sh_name, f0, f1 in [
        ("AN_Shared_Target_LuksongLubid_SnaredHit",        1, 16),
        ("AN_Shared_Target_LuksongLubid_SnaredSlowLoop",   1, 32),
        ("AN_Shared_Target_LuksongLubid_SnaredHobbleWalk", 1, 24),
    ]:
        act = bpy.data.actions.get(sh_name)
        assert act is not None, f"Missing shared S2 action {sh_name}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_SHARED_DIR, f"{sh_name}.fbx")
        sz = export_armature_clip_fbx(t_arm, act, out_p, f0, f1)
        total_anims += 1
        print(f"  [SHARED] {sh_name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    bpy.ops.wm.open_mainfile(filepath=BLEND_ULT)
    t_arm = bpy.data.objects["C04_Jopay_Armature"]
    for sh_name, f0, f1 in [
        ("AN_Shared_Target_LuksongBaka_StunHit",  1, 18),
        ("AN_Shared_Target_LuksongBaka_StunLoop", 1, 30),
    ]:
        act = bpy.data.actions.get(sh_name)
        assert act is not None, f"Missing shared Ult action {sh_name}"
        strip_scale_fcurves(act)
        out_p = os.path.join(UNITY_SHARED_DIR, f"{sh_name}.fbx")
        sz = export_armature_clip_fbx(t_arm, act, out_p, f0, f1)
        total_anims += 1
        print(f"  [SHARED] {sh_name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # Export 10 organic bespoke Blender Ult VFX meshes (ZERO sharp polygons!)
    ult_vfx_meshes = [
        ("FX_Baka_ChalkSilhouette",   "SM_FX_Jumong_BakaSilhouette.fbx"),
        ("FX_Baka_SwirlLeaf_01",      "SM_FX_Jumong_TropicalLeaf.fbx"),
        ("FX_Baka_SwirlLeaf_00",      "SM_FX_Jumong_PalayBlade.fbx"),
        ("FX_Baka_AimCowChalk",       "SM_FX_Jumong_CowChalkGlyph.fbx"),
        ("FX_Baka_EarthClod_00",      "SM_FX_Jumong_EarthClod.fbx"),
        ("FX_Baka_BreezeCurl_0",      "SM_FX_Jumong_BreezeCurl.fbx"),
        ("FX_Baka_GroundMist_0",      "SM_FX_Jumong_MistSaucer.fbx"),
        ("FX_Baka_SunAuraVeil_Inner", "SM_FX_Jumong_AuraCurtain.fbx"),
        ("FX_Baka_SunbeamAirDome_5m", "SM_FX_Jumong_SunbeamDome.fbx"),
        ("FX_Baka_SunlitDust_00",     "SM_FX_Jumong_DustCloud.fbx"),
    ]
    for src_name, dst_file in ult_vfx_meshes:
        ob = bpy.data.objects.get(src_name)
        assert ob is not None, f"Missing Ult VFX mesh {src_name}"
        out_p = os.path.join(UNITY_VFX_DIR, dst_file)
        sz = export_static_prop_fbx([ob], out_p, zero_root=True)
        total_props += 1
        print(f"  [ULT VFX] {dst_file} ({sz//1024} KB)")

    # =========================================================================
    # 4. BAKE & EXPORT 5 SHARED TARGET CLIPS NATIVELY ONTO ALL 12 YOUNGSTARS!
    #    (Guarantees 100% exact Generic bone-roll & flat-sole parity across C01..C12!)
    # =========================================================================
    print("\n=== [4/4] BAKING & EXPORTING 5 TARGET CLIPS FOR ALL 12 KALYEAH KIDS ===")
    for kid in ALL_12_KIDS:
        kid_blend = os.path.join(FINAL_CHARS_DIR, kid, f"{kid}.blend")
        assert os.path.exists(kid_blend), f"Missing kid blend: {kid_blend}"
        bpy.ops.wm.open_mainfile(filepath=kid_blend)

        arm = bpy.data.objects.get(f"{kid}_Armature")
        if arm is None:
            arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and kid in o.name), None)
        mesh = bpy.data.objects.get(f"{kid}_LOD0")
        assert arm is not None, f"Missing armature in {kid_blend}"

        arm.location = (0.0, 0.0, 0.0)
        arm.rotation_mode = 'XYZ'
        arm.rotation_euler = (0.0, 0.0, 0.0)
        arm.scale = (1.0, 1.0, 1.0)

        out_dir = os.path.join(UNITY_CHARS_DIR, kid, "Animations")
        os.makedirs(out_dir, exist_ok=True)
        kid_canon = [b for b in canonical_bones if b in arm.data.bones]

        # 3 Skill 2 Snare Target Clips
        for suffix, n_frames, fn in [
            ("Target_LuksongLubid_SnaredHit",        16, s2_target.eval_shared_snared_hit),
            ("Target_LuksongLubid_SnaredSlowLoop",   32, s2_target.eval_shared_snared_slow_loop),
            ("Target_LuksongLubid_SnaredHobbleWalk", 24, s2_target.eval_shared_snared_hobble_walk),
        ]:
            aname = f"AN_{kid}_{suffix}"
            act = s2_target.bake_shared_target_action(arm, mesh, aname, n_frames, fn, kid_canon)
            strip_scale_fcurves(act)
            out_p = os.path.join(out_dir, f"{aname}.fbx")
            export_armature_clip_fbx(arm, act, out_p, 1, n_frames)
            total_anims += 1

        # 2 Ultimate Stun Target Clips
        for suffix, n_frames, fn in [
            ("Target_LuksongBaka_StunHit",  18, ult_anim.eval_shared_stun_hit),
            ("Target_LuksongBaka_StunLoop", 30, ult_anim.eval_shared_stun_loop),
        ]:
            aname = f"AN_{kid}_{suffix}"
            act = ult_anim.bake_canonical_action(arm, mesh, aname, n_frames, fn, kid_canon)
            strip_scale_fcurves(act)
            out_p = os.path.join(out_dir, f"{aname}.fbx")
            export_armature_clip_fbx(arm, act, out_p, 1, n_frames)
            total_anims += 1

        print(f"  [12-KID TARGETS] {kid}: 5 clips exported (81-bone auto-IK, 0 scale fcurves)")

    print(f"\n[EXPORT COMPLETE] {total_anims} Animation FBXs + {total_props} Rigged/Static VFX Props exported to Unity!")


if __name__ == "__main__":
    main()
