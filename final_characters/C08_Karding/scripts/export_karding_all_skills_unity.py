"""
Export & Roundtrip-Verify ALL 3 Approved C08 Karding Skills (Animations + Rigged Props + Organic VFX Meshes)
from Blender 5.3 directly into KALYEAH_BLEND_Playtest_Unity!

Exports:
  1. Animations -> KALYEAH_BLEND_Playtest_Unity/Assets/Characters/C08_Karding/Animations/ (18 clips, 30 FPS, 102 bones):
     - Skill 1 (Salagubang — sliced fresh from final polished two-hand grip showcase!):
       * AN_C08_Karding_Salagubang_Equip.fbx
       * AN_C08_Karding_Salagubang_HoldLoop.fbx
       * AN_C08_Karding_Salagubang_Launch.fbx
       * AN_C08_Karding_Salagubang_PilotLoop.fbx
       * AN_C08_Karding_Salagubang_TugDart.fbx
       * AN_C08_Karding_Salagubang_Recall.fbx
     - Skill 2 (Tagu-Taguan Hiding Spot — all 10 movement/stance-aware clips!):
       * AN_C08_Karding_TaguTaguan_Wrap.fbx (+ RunBrakeWrap, CrouchWrap, AirLandWrap, HideLoop, RevealMove/Walk/Run/Jump/Shoot)
     - Ultimate (Seeker's Count — Eyes-Covered Peek + High-Knee Hero Stomp + Hunter Action Crouch!):
       * AN_C08_Karding_Ult_SeekersCount_CountAndStomp.fbx
       * AN_C08_Karding_Ult_SeekersCount_Recover.fbx

  2. Rigged Props & Bespoke Blender VFX Meshes -> KALYEAH_BLEND_Playtest_Unity/Assets/Resources/KardingVFX/:
     - SK_Prop_Salagubang.fbx        (Rigged glossy black beetle + 17 bones!)
     - SM_Prop_KareteSpool.fbx       (Centered barrel + wound sinulid thread @ 0.80x!)
     - SM_Prop_KardingBeetleCrest.fbx (Salagubang beetle-wing diamond tag crest!)
     - SM_Prop_KardingChalk_3.fbx / _2.fbx / _1.fbx
     - SM_Prop_KardingMaskCrest.fbx  (Sleek angular superhero mask + breathing wind-echo arcs!)
     - SM_Prop_KardingDustCloud.fbx  (Organic single-shell feathered concrete dust cloud!)
     - SM_Prop_KardingPebble.fbx     (Chunky barangay asphalt pebble!)
     - SM_Prop_KardingWindRibbon.fbx (Curved tapered wind-gust ribbon!)
     - SM_Prop_KardingWaveDome.fbx   (Undulating organic atmospheric mist dome!)
"""

import os
import bpy

UNITY_ANIM_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity/Assets/Characters/C08_Karding/Animations"
UNITY_VFX_DIR  = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity/Assets/Resources/KardingVFX"

BLEND_S1 = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
BLEND_S2 = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill2_TaguTaguan.blend"
BLEND_ULT = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Ult_SeekersCount.blend"
BLEND_BEETLE = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/SK_Prop_Salagubang.blend"

os.makedirs(UNITY_ANIM_DIR, exist_ok=True)
os.makedirs(UNITY_VFX_DIR, exist_ok=True)


def slice_action_shifted(src_act, new_name, f0, f1):
    """Slice a Blender 5.3 layered action [f0..f1] cleanly shifted to start at frame 1."""
    old = bpy.data.actions.get(new_name)
    if old:
        bpy.data.actions.remove(old)
    act = src_act.copy()
    act.name = new_name
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    # Sample every frame densely so bezier tangents across boundaries never drift!
                    samples = [(fx - f0 + 1.0, fc.evaluate(fx)) for fx in range(f0, f1 + 1)]
                    fc.keyframe_points.clear()
                    for nx, ny in samples:
                        fc.keyframe_points.insert(nx, ny)
                    fc.update()
    return act


def export_armature_clip_fbx(arm, act, out_fbx, f_start, f_end):
    sc = bpy.context.scene
    sc.render.fps = 30
    sc.render.fps_base = 1.0

    # Zero world root transform so all gameplay clips are clean in-place at origin!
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


def export_static_prop_fbx(objs, out_fbx, zero_root=True, keep_scale=False):
    for o in bpy.data.objects:
        o.select_set(False)
    saved = []
    for ob in objs:
        ob.hide_viewport = False
        ob.hide_set(False)
        saved.append((ob, ob.parent, ob.location.copy(), ob.rotation_euler.copy(), ob.scale.copy()))
        if zero_root:
            ob.parent = None
            ob.location = (0.0, 0.0, 0.0)
            ob.rotation_euler = (0.0, 0.0, 0.0)
            if not keep_scale:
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
    exported_anims = []
    exported_props = []

    # =========================================================================
    # 1. SKILL 1: SALAGUBANG ANIMATIONS + KARETE SPOOL + BEETLE TAG CREST
    # =========================================================================
    print("\n=== EXPORTING SKILL 1 (SALAGUBANG) ANIMATIONS & PROPS ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_S1)
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    master_s1 = k_arm.animation_data.action
    assert master_s1 is not None, "Missing Skill 1 master action!"

    s1_slices = [
        ("AN_C08_Karding_Salagubang_Equip",     40,  58),
        ("AN_C08_Karding_Salagubang_HoldLoop",  58,  88),
        ("AN_C08_Karding_Salagubang_Launch",    88, 118),
        ("AN_C08_Karding_Salagubang_PilotLoop", 122, 170),
        ("AN_C08_Karding_Salagubang_TugDart",   171, 186),
        ("AN_C08_Karding_Salagubang_Recall",    248, 288),
    ]
    for name, f0, f1 in s1_slices:
        act = slice_action_shifted(master_s1, name, f0, f1)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(k_arm, act, out_p, 1, f1 - f0 + 1)
        exported_anims.append((name, out_p, f1 - f0 + 1))
        print(f"  [ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # Export centered Wooden Karete Spool + Wound Thread @ 0.80x scale!
    spool = bpy.data.objects["SM_Prop_KareteSpool"]
    thread = bpy.data.objects.get("SM_Prop_KareteSpool_Thread")
    if spool.animation_data:
        spool.animation_data_clear()
    spool.parent = None
    spool.location = (0.0, 0.0, 0.0)
    spool.rotation_euler = (0.0, 0.0, 0.0)
    spool.scale = (0.80, 0.80, 0.80)
    spool_objs = [spool] + ([thread] if thread else [])
    if thread:
        thread.parent = spool
        thread.location = (0.0, 0.0, 0.0)
        thread.rotation_euler = (0.0, 0.0, 0.0)
        thread.scale = (1.0, 1.0, 1.0)
    p_spool = os.path.join(UNITY_VFX_DIR, "SM_Prop_KareteSpool.fbx")
    sz = export_static_prop_fbx(spool_objs, p_spool, zero_root=False)
    exported_props.append(("SM_Prop_KareteSpool", p_spool))
    print(f"  [PROP] SM_Prop_KareteSpool.fbx ({sz//1024} KB)")

    # Export Salagubang Beetle-Wing Diamond Tag Crest!
    crest = bpy.data.objects.get("FX_V2_SalagubangTagCrest")
    if crest:
        if crest.animation_data:
            crest.animation_data_clear()
        p_crest = os.path.join(UNITY_VFX_DIR, "SM_Prop_KardingBeetleCrest.fbx")
        sz = export_static_prop_fbx([crest], p_crest, zero_root=True)
        exported_props.append(("SM_Prop_KardingBeetleCrest", p_crest))
        print(f"  [PROP] SM_Prop_KardingBeetleCrest.fbx ({sz//1024} KB)")

    # =========================================================================
    # 2. RIGGED GLOSSY BLACK SALAGUBANG BEETLE (from SK_Prop_Salagubang.blend)
    # =========================================================================
    print("\n=== EXPORTING RIGGED SK_Prop_Salagubang.fbx ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_BEETLE)
    b_arm = bpy.data.objects["ARM_Salagubang"]
    b_mesh = bpy.data.objects["SK_Prop_Salagubang"]
    for o in bpy.data.objects:
        o.select_set(False)
    b_arm.location = (0.0, 0.0, 0.0)
    b_arm.rotation_euler = (0.0, 0.0, 0.0)
    b_arm.scale = (1.0, 1.0, 1.0)
    b_arm.select_set(True)
    b_mesh.select_set(True)
    bpy.context.view_layer.objects.active = b_arm
    p_beetle = os.path.join(UNITY_VFX_DIR, "SK_Prop_Salagubang.fbx")
    bpy.ops.export_scene.fbx(
        filepath=p_beetle,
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
    exported_props.append(("SK_Prop_Salagubang", p_beetle))
    print(f"  [RIGGED PROP] SK_Prop_Salagubang.fbx ({os.path.getsize(p_beetle)//1024} KB)")

    # =========================================================================
    # 3. SKILL 2: TAGU-TAGUAN HIDING SPOT (ALL 10 CLIPS!)
    # =========================================================================
    print("\n=== EXPORTING SKILL 2 (TAGU-TAGUAN) 10 ANIMATIONS ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_S2)
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    s2_clips = [
        ("AN_C08_Karding_TaguTaguan_Wrap",         1, 24),
        ("AN_C08_Karding_TaguTaguan_RunBrakeWrap", 1, 22),
        ("AN_C08_Karding_TaguTaguan_CrouchWrap",   1, 18),
        ("AN_C08_Karding_TaguTaguan_AirLandWrap",  1, 20),
        ("AN_C08_Karding_TaguTaguan_HideLoop",     1, 61),
        ("AN_C08_Karding_TaguTaguan_RevealMove",   1, 18),
        ("AN_C08_Karding_TaguTaguan_RevealWalk",   1, 16),
        ("AN_C08_Karding_TaguTaguan_RevealRun",    1, 16),
        ("AN_C08_Karding_TaguTaguan_RevealJump",   1, 18),
        ("AN_C08_Karding_TaguTaguan_RevealShoot",  1, 16),
    ]
    for name, f0, f1 in s2_clips:
        act = bpy.data.actions.get(name)
        assert act is not None, f"Missing S2 action {name}"
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(k_arm, act, out_p, f0, f1)
        exported_anims.append((name, out_p, f1 - f0 + 1))
        print(f"  [ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # =========================================================================
    # 4. ULTIMATE: SEEKER'S COUNT ANIMATIONS + NATURAL ORGANIC VFX MESHES!
    # =========================================================================
    print("\n=== EXPORTING ULTIMATE (SEEKER'S COUNT) ANIMATIONS & NATURAL VFX MESHES ===")
    bpy.ops.wm.open_mainfile(filepath=BLEND_ULT)
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    master_ult = bpy.data.actions.get("AN_C08_Karding_Ult_SeekersCount_Showcase") or k_arm.animation_data.action
    assert master_ult is not None, "Missing Ult showcase action!"

    ult_slices = [
        ("AN_C08_Karding_Ult_SeekersCount_CountAndStomp", 1, 118),
        ("AN_C08_Karding_Ult_SeekersCount_Recover",       234, 270),
    ]
    for name, f0, f1 in ult_slices:
        act = slice_action_shifted(master_ult, name, f0, f1)
        out_p = os.path.join(UNITY_ANIM_DIR, f"{name}.fbx")
        sz = export_armature_clip_fbx(k_arm, act, out_p, 1, f1 - f0 + 1)
        exported_anims.append((name, out_p, f1 - f0 + 1))
        print(f"  [ANIM] {name}.fbx ({f1-f0+1}f, {sz//1024} KB)")

    # Export bespoke Blender natural VFX meshes (Chalk 3/2/1, Mask + Echo Arcs, Dust Cloud, Pebble, Wind Ribbon, Wave Dome)
    vfx_exports = [
        (["SM_Prop_ChalkNum_3"],  "SM_Prop_KardingChalk_3.fbx"),
        (["SM_Prop_ChalkNum_2"],  "SM_Prop_KardingChalk_2.fbx"),
        (["SM_Prop_ChalkNum_1"],  "SM_Prop_KardingChalk_1.fbx"),
        (["FX_Ult_MaskLockIcon_Jumong", "FX_Ult_MaskEchoArcs_Jumong"], "SM_Prop_KardingMaskCrest.fbx"),
        (["FX_Ult_NaturalDust_00"],  "SM_Prop_KardingDustCloud.fbx"),
        (["FX_Ult_StompPebble_00"],  "SM_Prop_KardingPebble.fbx"),
        (["FX_Ult_WindRibbon_00"],   "SM_Prop_KardingWindRibbon.fbx"),
        (["FX_Ult_NaturalWaveDome_0"], "SM_Prop_KardingWaveDome.fbx"),
    ]
    for obj_names, fbx_name in vfx_exports:
        obs = [bpy.data.objects[n] for n in obj_names if n in bpy.data.objects]
        assert len(obs) == len(obj_names), f"Missing objects {obj_names} for {fbx_name}"
        for ob in obs:
            if ob.animation_data:
                ob.animation_data_clear()
        out_p = os.path.join(UNITY_VFX_DIR, fbx_name)
        sz = export_static_prop_fbx(obs, out_p, zero_root=True)
        exported_props.append((fbx_name[:-4], out_p))
        print(f"  [VFX MESH] {fbx_name} ({sz//1024} KB)")

    # =========================================================================
    # 5. STRICT FBX ROUNDTRIP VERIFICATION (ALL 18 ANIMATIONS + ALL PROPS!)
    # =========================================================================
    print("\n=== FBX ROUNDTRIP VERIFICATION ===")
    for name, fbx_path, exp_frames in exported_anims:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 30
        bpy.ops.import_scene.fbx(filepath=fbx_path)
        arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
        assert len(arms) == 1, f"{name}: expected 1 armature, got {len(arms)}"
        nb = len(arms[0].data.bones)
        assert nb == 102, f"{name}: expected 102 bones, got {nb}"
        assert len(bpy.data.actions) >= 1, f"{name}: no action imported!"
        r0, r1 = bpy.data.actions[0].frame_range
        dur = round(r1 - r0 + 1)
        assert abs(dur - exp_frames) <= 1, f"{name}: expected {exp_frames}f, got {dur}f"
        print(f"  [PASS ANIM] {name:46s} | 102 bones | {dur:3d}f")

    for name, fbx_path in exported_props:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=fbx_path)
        meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        assert len(meshes) >= 1, f"{name}: no mesh imported!"
        tris = sum(sum(max(1, len(p.vertices) - 2) for p in m.data.polygons) for m in meshes)
        print(f"  [PASS PROP] {name:30s} | {len(meshes)} mesh(es) | {tris:5d} tris")

    print(f"\nALL {len(exported_anims)} KARDING ANIMATIONS & {len(exported_props)} PROPS/VFX MESHES EXPORTED & VERIFIED!")


if __name__ == "__main__":
    main()
