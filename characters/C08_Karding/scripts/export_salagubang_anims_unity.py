import bpy
import os
import math
from mathutils import Matrix

BLEND_PATH = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
UNITY_ROOT = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/KALYEAH_BLEND_Playtest_Unity"
RIG_OUT    = os.path.join(UNITY_ROOT, "Assets/Resources/KardingVFX/SK_Prop_Salagubang.fbx")
ANIM_DIR   = os.path.join(UNITY_ROOT, "Assets/Props/SK_Prop_Salagubang/Animations")
os.makedirs(ANIM_DIR, exist_ok=True)

CLIPS = [
    ("AN_Prop_Salagubang_ShoulderPerch", 1, 48),
    ("AN_Prop_Salagubang_PalmReady",     1, 36),
    ("AN_Prop_Salagubang_FlyLoop",       1, 24),
    ("AN_Prop_Salagubang_PollenFire",    1, 18),
]

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
sc = bpy.context.scene
sc.render.fps = 30

arm_b = bpy.data.objects["ARM_Salagubang"]
mesh_b = bpy.data.objects["SK_Prop_Salagubang"]

# Print exact clavicle_l -> SOCKET_Salagubang_Shoulder_L local offset in Karding's rest pose for Unity verification!
arm_k = bpy.data.objects["C08_Karding_Armature"]
sock = bpy.data.objects.get("SOCKET_Salagubang_Shoulder_L")
if sock:
    sc.frame_set(1)
    bpy.context.view_layer.update()
    pb_cl = arm_k.pose.bones["clavicle_l"]
    cl_world = arm_k.matrix_world @ pb_cl.matrix
    rel = cl_world.inverted() @ sock.matrix_world
    loc_r, rot_r, scl_r = rel.decompose()
    print("[EXPORT] SOCKET_Salagubang_Shoulder_L rel to clavicle_l (Blender bone space):",
          "loc=", tuple(round(v, 5) for v in loc_r),
          "rot_deg=", tuple(round(math.degrees(v), 2) for v in rot_r.to_euler('XYZ')),
          "scale=", tuple(round(v, 4) for v in scl_r))

# Detach ARM_Salagubang cleanly to world origin (0,0,0) with identity transform so FBX rig & clips are pure in-place!
arm_b.parent = None
arm_b.matrix_world = Matrix.Identity(4)
mesh_b.matrix_parent_inverse = Matrix.Identity(4)
mesh_b.location = (0.0, 0.0, 0.0)
mesh_b.rotation_euler = (0.0, 0.0, 0.0)
mesh_b.scale = (1.0, 1.0, 1.0)
arm_b.hide_viewport = False
mesh_b.hide_viewport = False

# 1. Export clean rigged SK_Prop_Salagubang.fbx (mesh + 17-bone armature in rest pose, zero baked anim)
bpy.ops.object.select_all(action='DESELECT')
arm_b.select_set(True)
mesh_b.select_set(True)
bpy.context.view_layer.objects.active = arm_b
arm_b.data.pose_position = 'REST'
bpy.context.view_layer.update()

bpy.ops.export_scene.fbx(
    filepath=RIG_OUT,
    use_selection=True,
    object_types={'ARMATURE', 'MESH'},
    use_mesh_modifiers=True,
    add_leaf_bones=False,
    bake_anim=False,
    axis_forward='-Z',
    axis_up='Y',
    apply_scale_options='FBX_SCALE_NONE',
    path_mode='AUTO',
)
print(f"[EXPORT] Wrote rigged prop: {RIG_OUT}")

# 2. Export all 4 clean in-place skeletal animations (armature-only, matching SK_Prop_Salagubang Generic Avatar!)
arm_b.data.pose_position = 'POSE'
for cname, f0, f1 in CLIPS:
    act = bpy.data.actions.get(cname)
    assert act is not None, f"Missing action {cname}!"
    if not arm_b.animation_data:
        arm_b.animation_data_create()
    arm_b.animation_data.action = act
    arm_b.location = (0.0, 0.0, 0.0)
    arm_b.rotation_euler = (0.0, 0.0, 0.0)
    arm_b.scale = (1.0, 1.0, 1.0)
    sc.frame_start = f0
    sc.frame_end = f1
    sc.frame_set(f0)
    bpy.context.view_layer.update()

    bpy.ops.object.select_all(action='DESELECT')
    arm_b.select_set(True)
    bpy.context.view_layer.objects.active = arm_b

    out_path = os.path.join(ANIM_DIR, f"{cname}.fbx")
    bpy.ops.export_scene.fbx(
        filepath=out_path,
        use_selection=True,
        object_types={'ARMATURE'},
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=True,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=0.0,
        axis_forward='-Z',
        axis_up='Y',
        apply_scale_options='FBX_SCALE_NONE',
    )
    print(f"[EXPORT] Wrote anim: {out_path} ({f0}..{f1})")

# 3. Roundtrip verification of all 5 exported FBXs!
for check_path in [RIG_OUT] + [os.path.join(ANIM_DIR, f"{c[0]}.fbx") for c in CLIPS]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=check_path)
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    acts = list(bpy.data.actions)
    assert len(arms) == 1 and len(arms[0].data.bones) == 17, f"Rig check failed on {check_path}: arms={len(arms)}"
    if check_path != RIG_OUT:
        assert len(acts) >= 1, f"No action in {check_path}"
        fr = acts[0].frame_range
        print(f"[VERIFY OK] {os.path.basename(check_path):38s} bones={len(arms[0].data.bones)} frames={fr[0]:.0f}..{fr[1]:.0f}")
    else:
        assert len(meshes) == 1 and len(meshes[0].data.polygons) > 1000
        print(f"[VERIFY OK] {os.path.basename(check_path):38s} bones={len(arms[0].data.bones)} polys={len(meshes[0].data.polygons)}")

print("=== ALL SALAGUBANG RIG & 4 ANIMATION EXPORTS VERIFIED 100% ===")
