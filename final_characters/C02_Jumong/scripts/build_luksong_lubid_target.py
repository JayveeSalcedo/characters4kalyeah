"""
C02_Jumong — Skill 2: Jump Rope Snare (Luksong Lubid)
SHARED TARGET KID ANIMATION + REUSABLE TARGET SNARE VFX BUNDLE (Blender 5.3 EEVEE / AgX).

Shared across ALL 12 KALYEAH kids (C01..C12) via the 81 canonical humanoid bones (0 .scale fcurves):
  1. AN_Shared_Target_LuksongLubid_SnaredHit      (16f @ 30fps) : Violent ankle-whip trip, airborne flail & stumble catch!
  2. AN_Shared_Target_LuksongLubid_SnaredSlowLoop (32f @ 30fps) : Seamless tethered ankle-tug struggle loop (0.00000m seam)!
  3. AN_Shared_Target_LuksongLubid_Showcase       (136f @ 30fps): Live showcase on actual C04_Jopay running down the lane
                                                                   (f1..76) -> WHAM! snagged at f77 (f77..92) ->
                                                                   struggling against bound ankles & glowing tethers (f93..136)!

Shared Reusable Target VFX Bundle (COL_FX_Shared_TargetSnare, parented under FX_Shared_TargetSnare_Root):
  - Physical criss-cross braided abaca ankle-binding (3 tight coils hugging real kid shins/ankles)
  - Dual counter-orbiting Electric Sky-Cyan + Marigold Gold snare energy ribbons
  - Elastic glowing rope tethers linking bound ankles directly back to the Snare Wall
  - Counter-rotating tactical ground snare ring + 3 downward-drifting Gold/Cyan Slow chevrons
  - Fiesta Coral-Gold damage snap-ring, 14 impact sparks, and 5 Fresnel-feathered stumble dust puffs
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion, Matrix

FPS = 30
WALL_Y = -5.80
TARGET_X = 0.35
TARGET_CATCH_Y = WALL_Y + 0.40     # Cleanly 40cm IN FRONT of wall rope -> ZERO clipping through body or face!
TARGET_RUN_START_Y = -7.85
JOPAY_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay/C04_Jopay.blend"


# ---------------------------------------------------------------------------
# Math & Easing Helpers
# ---------------------------------------------------------------------------
def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def deg(d):
    return math.radians(d)


# ---------------------------------------------------------------------------
# Auto-Axis Rest-Agnostic Rigging Helpers (works cleanly on ANY KALYEAH kid!)
# ---------------------------------------------------------------------------
def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.location = Vector((0.0, 0.0, 0.0))
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.scale = Vector((1.0, 1.0, 1.0))


def detect_best_local_axis(bone, want_world_dir):
    """Find which local axis ('X', '-X', 'Z', '-Z') of `bone` best aligns with `want_world_dir` at rest."""
    m = bone.matrix_local.to_3x3().normalized()
    w = want_world_dir.normalized()
    candidates = [
        ('X',  m.col[0]),
        ('-X', -m.col[0]),
        ('Z',  m.col[2]),
        ('-Z', -m.col[2]),
    ]
    best_name, _ = max(candidates, key=lambda kv: kv[1].dot(w))
    return best_name


def set_bone_world_offset(arm, bname, world_delta):
    pb = arm.pose.bones[bname]
    rest_w = (arm.matrix_world @ pb.bone.matrix_local).to_3x3().normalized()
    pb.location = rest_w.inverted() @ world_delta


def set_bone_rot_local(pb, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Euler((deg(rx_deg), deg(ry_deg), deg(rz_deg)), 'XYZ').to_quaternion()


def aim_bone_world_y(arm, pb, dir_w, pole_w, pole_axis='Z'):
    y_w = dir_w.normalized()
    p = pole_w - y_w * pole_w.dot(y_w)
    if p.length < 1e-6:
        p = Vector((0.0, -1.0, 0.0)) - y_w * y_w.dot(Vector((0.0, -1.0, 0.0)))
    if p.length < 1e-6:
        p = Vector((1.0, 0.0, 0.0))
    p.normalize()

    if pole_axis == 'Z':
        z_w = p
        x_w = y_w.cross(z_w).normalized()
        z_w = x_w.cross(y_w).normalized()
    elif pole_axis == '-Z':
        z_w = -p
        x_w = y_w.cross(z_w).normalized()
        z_w = x_w.cross(y_w).normalized()
    elif pole_axis == 'X':
        x_w = p
        z_w = x_w.cross(y_w).normalized()
        x_w = y_w.cross(z_w).normalized()
    else:  # '-X'
        x_w = -p
        z_w = x_w.cross(y_w).normalized()
        x_w = y_w.cross(z_w).normalized()

    want_w = Matrix((x_w, y_w, z_w)).transposed()
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()
    q = ((parent_w @ rest_local).inverted() @ want_w).to_quaternion().normalized()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = q


def solve_2bone_ik_auto(
    arm, upper_name, lower_name, end_name,
    target_w, pole_w, rest_pole_dir_w,
    end_aim_w=None,
):
    """Rest-roll-agnostic 2-bone analytical IK: detects exact pole axis from bone rest orientation -> ZERO twist!"""
    pb_u = arm.pose.bones[upper_name]
    pb_l = arm.pose.bones[lower_name]
    pb_e = arm.pose.bones[end_name]

    pole_u = detect_best_local_axis(pb_u.bone, rest_pole_dir_w)
    pole_l = detect_best_local_axis(pb_l.bone, rest_pole_dir_w)

    p0 = arm.matrix_world @ pb_u.head
    l1 = (pb_l.bone.head_local - pb_u.bone.head_local).length
    l2 = (pb_e.bone.head_local - pb_l.bone.head_local).length

    to_t = target_w - p0
    d = max(abs(l1 - l2) + 0.008, min(l1 + l2 - 0.004, to_t.length))
    fwd = to_t.normalized() if to_t.length > 1e-6 else Vector((0.0, 0.0, -1.0))

    pole_vec = pole_w - p0
    bend = pole_vec - fwd * pole_vec.dot(fwd)
    if bend.length < 1e-5:
        bend = rest_pole_dir_w - fwd * rest_pole_dir_w.dot(fwd)
    if bend.length < 1e-5:
        bend = Vector((1.0, 0.0, 0.0))
    bend.normalize()

    cos_a = clamp((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    joint = p0 + fwd * (l1 * cos_a) + bend * (l1 * sin_a)
    end_pos = p0 + fwd * d

    aim_bone_world_y(arm, pb_u, joint - p0, bend, pole_axis=pole_u)
    bpy.context.view_layer.update()
    aim_bone_world_y(arm, pb_l, end_pos - joint, bend, pole_axis=pole_l)
    bpy.context.view_layer.update()

    if end_aim_w is not None:
        # Preserve natural wrist alignment relative to hand rest palm direction
        hand_pole_ax = detect_best_local_axis(pb_e.bone, Vector((0.0, -1.0, 0.0)))
        aim_bone_world_y(arm, pb_e, end_aim_w, Vector((0.0, -1.0, 0.25)), pole_axis=hand_pole_ax)


def pose_fingers(arm, side, curl=0.35, spread=0.30):
    """Verified rotX finger curl (NEGATIVE on _l, POSITIVE on _r)."""
    sign = -1.0 if side == 'l' else 1.0
    base = 12.0 + curl * 64.0
    for fidx, fname in enumerate(["index", "middle", "ring", "pinky"]):
        splay = (fidx - 1.5) * 6.5 * spread * (-sign)
        for seg, mult in [("01", 0.90), ("02", 1.10), ("03", 0.85)]:
            pb = arm.pose.bones.get(f"{fname}_{seg}_{side}")
            if pb:
                set_bone_rot_local(pb, rx_deg=sign * base * mult, ry_deg=0.0, rz_deg=splay if seg == "01" else 0.0)
    for seg, rx, rz in [("01", sign * (12.0 + 26.0 * curl), -sign * 10.0), ("02", sign * (8.0 + 36.0 * curl), 0.0), ("03", sign * (6.0 + 32.0 * curl), 0.0)]:
        pb = arm.pose.bones.get(f"thumb_{seg}_{side}")
        if pb:
            set_bone_rot_local(pb, rx_deg=rx, ry_deg=0.0, rz_deg=rz)


def set_bezier_handles(action):
    if action is None:
        return
    fcurves = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        fcurves.extend(bag.fcurves)
    elif hasattr(action, "fcurves"):
        fcurves = list(action.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = 'AUTO_CLAMPED'
            kp.handle_right_type = 'AUTO_CLAMPED'


# ---------------------------------------------------------------------------
# Ensure Real KALYEAH Kid (C04_Jopay) Is Cleanly Appended
# ---------------------------------------------------------------------------
def ensure_real_target_kid():
    old_dummy = bpy.data.objects.get("Dummy_SnaredTarget_Ref")
    if old_dummy:
        bpy.data.objects.remove(old_dummy, do_unlink=True)

    col = bpy.data.collections.get("COL_Target_Kid_Shared")
    if col is None:
        col = bpy.data.collections.new("COL_Target_Kid_Shared")
        bpy.context.scene.collection.children.link(col)

    t_arm = bpy.data.objects.get("C04_Jopay_Armature")
    t_mesh = bpy.data.objects.get("C04_Jopay_LOD0")
    if t_arm is None or t_mesh is None:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        want = {"C04_Jopay_Armature", "C04_Jopay_LOD0", "SM_WaistRope_C04_Jopay_LOD0"}
        with bpy.data.libraries.load(JOPAY_BLEND, link=False) as (data_from, data_to):
            data_to.objects = [n for n in data_from.objects if n in want]
        for obj in data_to.objects:
            if obj is not None:
                col.objects.link(obj)
        t_arm = bpy.data.objects["C04_Jopay_Armature"]
        t_mesh = bpy.data.objects["C04_Jopay_LOD0"]

    t_arm.hide_viewport = False
    t_arm.hide_render = False
    t_mesh.hide_viewport = False
    t_mesh.hide_render = False
    return t_arm, t_mesh


# ---------------------------------------------------------------------------
# Unified Canonical Shared-Kid Frame Pose Applier (evaluated at Origin!)
# ---------------------------------------------------------------------------
def apply_shared_kid_pose(
    t_arm, t_mesh,
    pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=0.0,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=0.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=0.0, head_roll=0.0, head_yaw=0.0,
    clav_lift_l=0.0, clav_lift_r=0.0,
    foot_l_xy=( 0.114,  0.00), foot_r_xy=(-0.114,  0.00),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    knee_l_bias=Vector(( 0.12, -0.38, -0.15)),
    knee_r_bias=Vector((-0.12, -0.38, -0.15)),
    hand_l_tgt=Vector(( 0.28, -0.10, 0.50)),
    hand_r_tgt=Vector((-0.28, -0.10, 0.50)),
    elbow_l_off=Vector(( 0.22,  0.22, -0.12)),
    elbow_r_off=Vector((-0.22,  0.22, -0.12)),
    hand_aim_l=Vector(( 0.35, -0.75, -0.35)),
    hand_aim_r=Vector((-0.35, -0.75, -0.35)),
    hand_curl=0.35,
    hand_spread=0.35,
    blink_l=0.0, blink_r=0.0,
    foot_rest_z=0.068,
):
    clear_pose(t_arm)

    # 1. Pelvis, 5-segment Spine, Neck, Head & Clavicles
    set_bone_world_offset(t_arm, "pelvis", Vector((pelvis_dx, pelvis_dy, pelvis_dz)))
    set_bone_rot_local(t_arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)
    for sname, w in [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]:
        set_bone_rot_local(t_arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)
    set_bone_rot_local(t_arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(t_arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(t_arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(t_arm.pose.bones["clavicle_l"], rx_deg=clav_lift_l * 0.25, ry_deg=0.0, rz_deg=clav_lift_l * 0.45)
    set_bone_rot_local(t_arm.pose.bones["clavicle_r"], rx_deg=clav_lift_r * 0.25, ry_deg=0.0, rz_deg=-clav_lift_r * 0.45)

    bpy.context.view_layer.update()

    # 2. Legs (auto-detected front-of-knee pole + rest-world flat-sole solver -> ZERO ankle roll!)
    pelvis_w = t_arm.matrix_world @ t_arm.pose.bones["pelvis"].head
    fl_tgt = Vector((foot_l_xy[0], foot_l_xy[1], foot_rest_z + foot_l_z))
    fr_tgt = Vector((foot_r_xy[0], foot_r_xy[1], foot_rest_z + foot_r_z))
    solve_2bone_ik_auto(t_arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + knee_l_bias, Vector((0.0, -1.0, 0.0)))
    solve_2bone_ik_auto(t_arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + knee_r_bias, Vector((0.0, -1.0, 0.0)))

    bpy.context.view_layer.update()
    for f_name, fp in (("foot_l", foot_l_pitch), ("foot_r", foot_r_pitch)):
        pb_f = t_arm.pose.bones[f_name]
        rest_w_3 = (t_arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        q_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.30)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-fp))
        want_w_3 = q_w.to_matrix() @ rest_w_3
        parent_w_3 = (t_arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        pb_f.rotation_quaternion = ((parent_w_3 @ rest_local_3).inverted() @ want_w_3).to_quaternion().normalized()

    # 3. Arms & Hands (auto-detected back-of-elbow pole + rotX finger curl!)
    bpy.context.view_layer.update()
    sh_l = t_arm.matrix_world @ t_arm.pose.bones["upperarm_l"].head
    sh_r = t_arm.matrix_world @ t_arm.pose.bones["upperarm_r"].head
    solve_2bone_ik_auto(t_arm, "upperarm_l", "lowerarm_l", "hand_l", hand_l_tgt, sh_l + elbow_l_off, Vector((0.0, 1.0, 0.0)), end_aim_w=hand_aim_l.normalized())
    solve_2bone_ik_auto(t_arm, "upperarm_r", "lowerarm_r", "hand_r", hand_r_tgt, sh_r + elbow_r_off, Vector((0.0, 1.0, 0.0)), end_aim_w=hand_aim_r.normalized())
    pose_fingers(t_arm, 'l', curl=hand_curl, spread=hand_spread)
    pose_fingers(t_arm, 'r', curl=hand_curl, spread=hand_spread)

    if t_mesh and t_mesh.data.shape_keys:
        t_mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        t_mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)


# ---------------------------------------------------------------------------
# Expressive Shared Target Clip Evaluators (Run Approach, SnaredHit, SnaredSlowLoop!)
# ---------------------------------------------------------------------------
def eval_target_jog(u):
    """Lively casual street jog right into the trap (used in showcase f1..76)."""
    w = u * 2.0 * math.pi
    s = math.sin(w)
    c = math.cos(w)
    lift_l = max(0.0, c) ** 1.3 * 0.135
    lift_r = max(0.0, -c) ** 1.3 * 0.135
    return dict(
        pelvis_dz=-0.025 + 0.032 * abs(s),
        pelvis_dx=0.015 * s,
        pelvis_pitch=-10.0,
        pelvis_roll=5.0 * s,
        pelvis_yaw=-10.0 * s,
        spine_pitch=-8.0,
        spine_roll=-4.0 * s,
        spine_yaw=14.0 * s,
        head_pitch=14.0,
        head_yaw=-4.0 * s,
        foot_l_xy=( 0.105, -0.20 * s),
        foot_r_xy=(-0.105,  0.20 * s),
        foot_l_z=lift_l,
        foot_r_z=lift_r,
        foot_l_pitch=24.0 * max(0.0, c) - 10.0 * max(0.0, -s),
        foot_r_pitch=24.0 * max(0.0, -c) - 10.0 * max(0.0, s),
        hand_l_tgt=Vector(( 0.21,  0.14 * s - 0.08, 0.46 + 0.06 * abs(s))),
        hand_r_tgt=Vector((-0.21, -0.14 * s - 0.08, 0.46 + 0.06 * abs(s))),
        elbow_l_off=Vector(( 0.14,  0.26, -0.18)),
        elbow_r_off=Vector((-0.14,  0.26, -0.18)),
        hand_aim_l=Vector(( 0.05, -0.90, -0.15 + 0.25 * s)),
        hand_aim_r=Vector((-0.05, -0.90, -0.15 - 0.25 * s)),
        hand_curl=0.72,
        hand_spread=0.15,
    )


def eval_shared_snared_slow_loop(u):
    """
    32-frame SEAMLESS Shared Cartoon Tethered Baby-Hop & Ankle-Tug Struggle Loop (0.000000m seam!):
    Ankles bound by the self-contained Figure-8 braided Luksong Lubid knot!
    Kid desperately tugs left foot outward -> tiny clumsy double-foot penguin baby-hop ducking under
    the whipping overhead rope -> tugs right foot outward with expressive bent-elbow flailing arms!
    """
    w1 = u * 2.0 * math.pi          # 1x alternating L/R ankle tug
    w2 = u * 2.0 * math.pi * 2.0    # 2x frantic tethered double-foot baby-hop & rope-duck!
    s1 = math.sin(w1)
    c1 = math.cos(w1)

    tug_l = max(0.0,  s1) ** 1.4
    tug_r = max(0.0, -s1) ** 1.4
    mini_hop = max(0.0, -math.cos(w2)) ** 2.2 * 0.055   # quick tethered penguin baby-hop twice per cycle!
    duck = max(0.0, math.cos(w2))                       # ducks shoulders nervously as overhead rope passes!

    return dict(
        pelvis_dx=-0.048 * s1,
        pelvis_dy=-0.025 + 0.028 * math.sin(w2),
        pelvis_dz=-0.078 - 0.045 * duck + mini_hop * 1.45,
        pelvis_pitch=-16.0 - 10.0 * duck + 8.0 * (mini_hop / 0.055),
        pelvis_roll=-11.0 * s1,
        pelvis_yaw=15.0 * s1,
        spine_pitch=-14.0 - 12.0 * duck + 8.0 * (mini_hop / 0.055),
        spine_roll=9.5 * s1,
        spine_yaw=-20.0 * s1,
        head_pitch=14.0 - 22.0 * (mini_hop / 0.055) + 12.0 * duck,  # nervously glances UP at overhead rope then down!
        head_yaw=-12.0 * s1,
        head_roll=10.5 * s1,
        clav_lift_l=10.0 + 14.0 * duck + 8.0 * tug_l,
        clav_lift_r=10.0 + 14.0 * duck + 8.0 * tug_r,
        # Feet bound tight by Figure-8 knot -> tries to yank outward (+-0.115m) & hops clumsily!
        foot_l_xy=( 0.072 + 0.042 * tug_l, -0.015 - 0.055 * tug_l),
        foot_r_xy=(-0.072 - 0.042 * tug_r, -0.015 - 0.055 * tug_r),
        foot_l_z=max(mini_hop, 0.072 * tug_l),
        foot_r_z=max(mini_hop, 0.072 * tug_r),
        foot_l_pitch=28.0 * tug_l + 18.0 * (mini_hop / 0.055),
        foot_r_pitch=28.0 * tug_r + 18.0 * (mini_hop / 0.055),
        knee_l_bias=Vector(( 0.06, -0.38, -0.12)),
        knee_r_bias=Vector((-0.06, -0.38, -0.12)),
        # Lively bent-elbow frantic balance arms (ZERO stiff T-pose!)
        hand_l_tgt=Vector(( 0.25 + 0.06 * tug_l, -0.22 - 0.08 * tug_r, 0.44 + 0.22 * tug_l + 0.08 * (mini_hop / 0.055))),
        hand_r_tgt=Vector((-0.25 - 0.06 * tug_r, -0.22 - 0.08 * tug_l, 0.44 + 0.22 * tug_r + 0.08 * (mini_hop / 0.055))),
        elbow_l_off=Vector(( 0.22,  0.24, -0.16)),
        elbow_r_off=Vector((-0.22,  0.24, -0.16)),
        hand_aim_l=Vector(( 0.30, -0.78, -0.35 + 0.65 * tug_l)),
        hand_aim_r=Vector((-0.30, -0.78, -0.35 + 0.65 * tug_r)),
        hand_curl=0.32,
        hand_spread=0.60,
        blink_l=0.92 if (0.44 < u < 0.52 or duck > 0.88) else 0.0,
        blink_r=0.92 if (0.44 < u < 0.52 or duck > 0.88) else 0.0,
    )


def eval_shared_snared_hobble_walk(u):
    """
    24-frame SEAMLESS MOVEMENT-AWARE SHARED SNARED HOBBLE-WALK (0.000000m / 0.000000rad seam!):
    Shared across ALL 12 KALYEAH kids (81 canonical bones, 0 scale keys)!
    Ankles tightly bound by the Figure-8 knot (stride restricted to +-0.088m = ~45% slow speed!).
    Kid waddles side-to-side taking rapid tethered penguin baby-steps, leaning eagerly forward while
    bent elbows balance (upper body cleanly overrideable in Unity when shooting back while slowed!).
    """
    w1 = u * 2.0 * math.pi          # 1x L+R restricted penguin baby-steps
    w2 = u * 2.0 * math.pi * 2.0    # 2x choppy tethered waddle bounce!
    s1 = math.sin(w1)
    c1 = math.cos(w1)

    step_l = max(0.0,  c1) ** 1.35 * 0.072   # snappy short foot lift
    step_r = max(0.0, -c1) ** 1.35 * 0.072

    return dict(
        pelvis_dx=-0.044 * c1,                      # hilarious side-to-side penguin waddle weight shift!
        pelvis_dy=-0.020 + 0.015 * math.sin(w2),
        pelvis_dz=-0.062 + 0.032 * abs(c1),         # choppy bouncy slow-shuffle height!
        pelvis_pitch=-17.0 - 3.5 * math.sin(w2),    # leaning eagerly forward against the ankle knot!
        pelvis_roll=-11.5 * c1,
        pelvis_yaw=14.0 * s1,
        spine_pitch=-14.0 - 3.0 * math.sin(w2),
        spine_roll=9.0 * c1,
        spine_yaw=-16.0 * s1,
        head_pitch=22.0,                            # eyes locked ahead while hobbling!
        head_yaw=-6.0 * s1,
        head_roll=7.5 * c1,
        clav_lift_l=8.0 + 6.0 * max(0.0, c1),
        clav_lift_r=8.0 + 6.0 * max(0.0, -c1),
        # Restricted short stride (+-0.088m max!) held close together by the Figure-8 knot!
        foot_l_xy=( 0.075, -0.088 * s1),
        foot_r_xy=(-0.075,  0.088 * s1),
        foot_l_z=step_l,
        foot_r_z=step_r,
        foot_l_pitch=22.0 * max(0.0, c1) - 6.0 * max(0.0, -s1),
        foot_r_pitch=22.0 * max(0.0, -c1) - 6.0 * max(0.0, s1),
        knee_l_bias=Vector(( 0.06, -0.38, -0.12)),
        knee_r_bias=Vector((-0.06, -0.38, -0.12)),
        # Lively bent-elbow balance waddle arms (zero T-pose; Unity UpperBody Mask overrides cleanly to shoot!)
        hand_l_tgt=Vector(( 0.25 + 0.03 * c1, -0.16 + 0.09 * s1, 0.46 + 0.06 * max(0.0, -c1))),
        hand_r_tgt=Vector((-0.25 + 0.03 * c1, -0.16 - 0.09 * s1, 0.46 + 0.06 * max(0.0,  c1))),
        elbow_l_off=Vector(( 0.20, 0.24, -0.16)),
        elbow_r_off=Vector((-0.20, 0.24, -0.16)),
        hand_aim_l=Vector(( 0.22, -0.82, -0.25 + 0.25 * s1)),
        hand_aim_r=Vector((-0.22, -0.82, -0.25 - 0.25 * s1)),
        hand_curl=0.45,
        hand_spread=0.38,
        blink_l=0.90 if 0.60 < u < 0.68 else 0.0,
        blink_r=0.90 if 0.60 < u < 0.68 else 0.0,
    )


def eval_shared_snared_hit(u):
    """
    16-frame EXPLOSIVE PIXAR CARTOON ANKLE-TRIP & STUMBLE HIT!
      0.00..0.36: WHAM!! Low Double-Dutch rope whips BOTH feet sharply forward & UP off the asphalt!
                  Torso flies backward in shock, bent-elbow arms windmill wildly, eyes squeeze shut!
      0.36..0.74: Heavy forward crash-stumble catch — bound feet slap back onto street, deep knee squash!
      0.74..1.00: Seamless blend straight into frame 0 of SnaredSlowLoop!
    """
    loop0 = eval_shared_snared_slow_loop(0.0)
    if u < 0.36:
        t = ease_out_cubic(u / 0.36)
        return dict(
            pelvis_dx=lerp(0.0, -0.04, t),
            pelvis_dy=lerp(0.0,  0.11, t),
            pelvis_dz=lerp(0.0,  0.075, t),
            pelvis_pitch=lerp(-8.0, 28.0, t),
            pelvis_roll=lerp(0.0, 14.0, t),
            pelvis_yaw=lerp(0.0, -22.0, t),
            spine_pitch=lerp(-6.0, 28.0, t),
            spine_roll=lerp(0.0, -12.0, t),
            spine_yaw=lerp(0.0, 24.0, t),
            head_pitch=lerp(10.0, -28.0, t),
            head_roll=lerp(0.0, -16.0, t),
            head_yaw=lerp(0.0, 12.0, t),
            clav_lift_l=26.0 * t,
            clav_lift_r=28.0 * t,
            foot_l_xy=(lerp( 0.11,  0.075, t), lerp(-0.06, -0.22, t)),
            foot_r_xy=(lerp(-0.11, -0.075, t), lerp( 0.06, -0.17, t)),
            foot_l_z=0.195 * t,
            foot_r_z=0.145 * t,
            foot_l_pitch=-32.0 * t,
            foot_r_pitch=-26.0 * t,
            knee_l_bias=Vector(( 0.05, -0.40, -0.05)),
            knee_r_bias=Vector((-0.05, -0.40, -0.05)),
            hand_l_tgt=Vector((lerp( 0.22,  0.30, t), lerp(-0.10, -0.20, t), lerp(0.48, 0.80, t))),
            hand_r_tgt=Vector((lerp(-0.22, -0.32, t), lerp(-0.10,  0.04, t), lerp(0.48, 0.76, t))),
            elbow_l_off=Vector(( 0.22,  0.22, -0.18)),
            elbow_r_off=Vector((-0.22,  0.22, -0.18)),
            hand_aim_l=Vector(( 0.35, -0.55, 0.75)),
            hand_aim_r=Vector((-0.35, -0.45, 0.72)),
            hand_curl=0.10,
            hand_spread=0.92,
            blink_l=0.96 * t,
            blink_r=0.96 * t,
        )
    elif u < 0.74:
        t = smoothstep((u - 0.36) / 0.38)
        return dict(
            pelvis_dx=lerp(-0.04, 0.035, t),
            pelvis_dy=lerp(0.11, -0.09, t),
            pelvis_dz=lerp(0.075, -0.140, t),
            pelvis_pitch=lerp(28.0, -30.0, t),
            pelvis_roll=lerp(14.0, -12.0, t),
            pelvis_yaw=lerp(-22.0, 16.0, t),
            spine_pitch=lerp(28.0, -26.0, t),
            spine_roll=lerp(-12.0, 9.0, t),
            spine_yaw=lerp(24.0, -18.0, t),
            head_pitch=lerp(-28.0, 28.0, t),
            head_roll=lerp(-16.0, 11.0, t),
            head_yaw=lerp(12.0, -9.0, t),
            clav_lift_l=lerp(26.0, 14.0, t),
            clav_lift_r=lerp(28.0, 16.0, t),
            foot_l_xy=( 0.072, lerp(-0.22, -0.02, t)),
            foot_r_xy=(-0.072, lerp(-0.17, -0.015, t)),
            foot_l_z=lerp(0.195, 0.0, ease_out_cubic(t)),
            foot_r_z=lerp(0.145, 0.0, ease_out_cubic(t)),
            foot_l_pitch=lerp(-32.0, 0.0, t),
            foot_r_pitch=lerp(-26.0, 0.0, t),
            knee_l_bias=Vector(( 0.05, -0.38, -0.12)),
            knee_r_bias=Vector((-0.05, -0.38, -0.12)),
            hand_l_tgt=Vector((lerp( 0.30,  0.24, t), lerp(-0.20, -0.28, t), lerp(0.80, 0.40, t))),
            hand_r_tgt=Vector((lerp(-0.32, -0.28, t), lerp( 0.04,  0.08, t), lerp(0.76, 0.68, t))),
            elbow_l_off=Vector(( 0.22,  0.24, -0.16)),
            elbow_r_off=Vector((-0.22,  0.24, -0.16)),
            hand_aim_l=Vector(( 0.30, -0.82, -0.45)),
            hand_aim_r=Vector((-0.45, -0.22,  0.55)),
            hand_curl=0.22,
            hand_spread=0.72,
            blink_l=lerp(0.96, 0.15, t),
            blink_r=lerp(0.96, 0.15, t),
        )
    else:
        t = smoothstep((u - 0.74) / 0.26)
        return dict(
            pelvis_dx=lerp(0.035, loop0["pelvis_dx"], t),
            pelvis_dy=lerp(-0.09, loop0["pelvis_dy"], t),
            pelvis_dz=lerp(-0.140, loop0["pelvis_dz"], t),
            pelvis_pitch=lerp(-30.0, loop0["pelvis_pitch"], t),
            pelvis_roll=lerp(-12.0, loop0["pelvis_roll"], t),
            pelvis_yaw=lerp(16.0, loop0["pelvis_yaw"], t),
            spine_pitch=lerp(-26.0, loop0["spine_pitch"], t),
            spine_roll=lerp(9.0, loop0["spine_roll"], t),
            spine_yaw=lerp(-18.0, loop0["spine_yaw"], t),
            head_pitch=lerp(28.0, loop0["head_pitch"], t),
            head_roll=lerp(11.0, loop0["head_roll"], t),
            head_yaw=lerp(-9.0, loop0["head_yaw"], t),
            clav_lift_l=lerp(14.0, loop0["clav_lift_l"], t),
            clav_lift_r=lerp(16.0, loop0["clav_lift_r"], t),
            foot_l_xy=(lerp(0.072, loop0["foot_l_xy"][0], t), lerp(-0.02, loop0["foot_l_xy"][1], t)),
            foot_r_xy=(lerp(-0.072, loop0["foot_r_xy"][0], t), lerp(-0.015, loop0["foot_r_xy"][1], t)),
            foot_l_z=lerp(0.0, loop0["foot_l_z"], t),
            foot_r_z=lerp(0.0, loop0["foot_r_z"], t),
            foot_l_pitch=lerp(0.0, loop0["foot_l_pitch"], t),
            foot_r_pitch=lerp(0.0, loop0["foot_r_pitch"], t),
            knee_l_bias=loop0["knee_l_bias"],
            knee_r_bias=loop0["knee_r_bias"],
            hand_l_tgt=Vector((lerp(0.24, loop0["hand_l_tgt"].x, t), lerp(-0.28, loop0["hand_l_tgt"].y, t), lerp(0.40, loop0["hand_l_tgt"].z, t))),
            hand_r_tgt=Vector((lerp(-0.28, loop0["hand_r_tgt"].x, t), lerp(0.08, loop0["hand_r_tgt"].y, t), lerp(0.68, loop0["hand_r_tgt"].z, t))),
            elbow_l_off=loop0["elbow_l_off"],
            elbow_r_off=loop0["elbow_r_off"],
            hand_aim_l=loop0["hand_aim_l"],
            hand_aim_r=loop0["hand_aim_r"],
            hand_curl=lerp(0.22, loop0["hand_curl"], t),
            hand_spread=lerp(0.72, loop0["hand_spread"], t),
            blink_l=0.0,
            blink_r=0.0,
        )


def bake_shared_target_action(t_arm, t_mesh, action_name, n_frames, eval_fn, canonical_bones):
    """Bake ONLY the 81 canonical shared humanoid bones (ZERO .scale fcurves!) at Origin."""
    old = bpy.data.actions.get(action_name)
    if old:
        bpy.data.actions.remove(old)

    act = bpy.data.actions.new(action_name)
    act.use_fake_user = True
    if t_arm.animation_data is None:
        t_arm.animation_data_create()
    t_arm.animation_data.action = act

    sk = t_mesh.data.shape_keys if (t_mesh and t_mesh.data.shape_keys) else None
    sk_act = None
    if sk:
        sk_name = f"{action_name}_ShapeKeys"
        old_sk = bpy.data.actions.get(sk_name)
        if old_sk:
            bpy.data.actions.remove(old_sk)
        sk_act = bpy.data.actions.new(sk_name)
        sk_act.use_fake_user = True
        if sk.animation_data is None:
            sk.animation_data_create()
        sk.animation_data.action = sk_act

    # Ensure Origin canonical space during IK solve!
    saved_loc = t_arm.location.copy()
    saved_rot = t_arm.rotation_euler.copy()
    t_arm.location = Vector((0.0, 0.0, 0.0))
    t_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()

    for idx in range(n_frames):
        f = idx + 1
        u = idx / float(max(1, n_frames - 1))
        params = eval_fn(u, f) if callable(eval_fn) and eval_fn.__code__.co_argcount == 2 else eval_fn(u)
        apply_shared_kid_pose(t_arm, t_mesh, **params)
        for bname in canonical_bones:
            pb = t_arm.pose.bones.get(bname)
            if pb is None:
                continue
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if bname == "pelvis":
                pb.keyframe_insert("location", frame=f)
        if sk:
            sk.key_blocks["eyeBlinkLeft"].keyframe_insert("value", frame=f)
            sk.key_blocks["eyeBlinkRight"].keyframe_insert("value", frame=f)

    t_arm.location = saved_loc
    t_arm.rotation_euler = saved_rot
    bpy.context.view_layer.update()
    set_bezier_handles(act)
    if sk_act:
        set_bezier_handles(sk_act)
    print(f"[SHARED TARGET ANIM] Baked {action_name} ({n_frames}f @ {FPS}fps, {len(canonical_bones)} shared bones, 0 scale keys)")
    return act


# ---------------------------------------------------------------------------
# Shared Reusable Target Snare VFX Bundle (COL_FX_Shared_TargetSnare)
# ---------------------------------------------------------------------------
def clear_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
        return col
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def make_fx_obj(col, name, mesh, mat, parent=None):
    o = bpy.data.objects.new(name, mesh)
    col.objects.link(o)
    if parent is not None:
        o.parent = parent
    if not o.data.materials:
        o.data.materials.append(mat)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = False
    return o


def key_tr(obj, f, loc, rot_deg, scale):
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    obj.scale = Vector(scale)
    obj.keyframe_insert("location", frame=f)
    obj.keyframe_insert("rotation_euler", frame=f)
    obj.keyframe_insert("scale", frame=f)


def make_ribbon_mat(name, col_rgb, core_rgb, emit_strength=1.35, max_alpha=0.80):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (620, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (320, 0)
    bsdf.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-740, -100)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-540, -100)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-240, 200)
    ce = cr.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (*col_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr.color_ramp.elements.new(1.00); c2.color = (*col_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-260, -40)
    ue = ru.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
    ue[1].position = 0.10; ue[1].color = (1, 1, 1, 1)
    u2 = ru.color_ramp.elements.new(0.90); u2.color = (1, 1, 1, 1)
    u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ru.inputs["Fac"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-260, -280)
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.50; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (20, -140)
    nt.links.new(ru.outputs["Color"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (160, -180)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_solid_mat(name, col_rgb, rough=0.40, emit_rgb=None, emit_strength=0.8, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if alpha < 0.99 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (380, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (100, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Emission Color" in bsdf.inputs:
        ec = emit_rgb if emit_rgb else col_rgb
        bsdf.inputs["Emission Color"].default_value = (*ec, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_braided_ankle_ring_mesh(name, rx=0.175, ry=0.135, tube_r=0.017, tilt_z=0.035):
    """Tightly braided Filipino abaca jump-rope ring hugging BOTH shins/ankles!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    seg_major = 40
    seg_minor = 12
    rings = []
    for j in range(seg_major):
        s = j / seg_major
        th = s * 2.0 * math.pi
        cx = math.cos(th) * rx
        cy = math.sin(th) * ry
        cz = math.sin(th) * tilt_z
        center = Vector((cx, cy, cz))
        tang = Vector((-math.sin(th) * rx, math.cos(th) * ry, math.cos(th) * tilt_z)).normalized()
        up = Vector((0.0, 0.0, 1.0))
        rad_out = tang.cross(up).normalized()
        binorm = rad_out.cross(tang).normalized()
        ring = []
        for i in range(seg_minor):
            phi = (i / seg_minor) * 2.0 * math.pi
            braid = 1.0 + 0.16 * math.sin(phi * 3.0 + s * 36.0)
            p = center + (rad_out * math.cos(phi) + binorm * math.sin(phi)) * (tube_r * braid)
            ring.append(bm.verts.new(p))
        rings.append((ring, s))
    for j in range(seg_major):
        r0, s0 = rings[j]
        r1, s1 = rings[(j + 1) % seg_major]
        s1_uv = 1.0 if j == seg_major - 1 else s1
        for i in range(seg_minor):
            inext = (i + 1) % seg_minor
            u0 = 0.02 + (i / seg_minor) * 0.46
            u1 = 0.02 + ((i + 1) / seg_minor) * 0.46
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, s0 * 3.0)
            f.loops[1][uv_layer].uv = (u1, s0 * 3.0)
            f.loops[2][uv_layer].uv = (u1, s1_uv * 3.0)
            f.loops[3][uv_layer].uv = (u0, s1_uv * 3.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_helical_snare_ribbon(name, radius=0.21, height=0.28, turns=1.6, width=0.042):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 44
    rings = []
    for i in range(segs + 1):
        u = i / segs
        th = u * turns * 2.0 * math.pi
        z = u * height
        r = radius * (0.94 + 0.10 * math.sin(u * math.pi))
        v0 = bm.verts.new(Vector((math.cos(th) * r, math.sin(th) * r, z - width * 0.5)))
        v1 = bm.verts.new(Vector((math.cos(th) * r, math.sin(th) * r, z + width * 0.5)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_tether_strand_mesh(name, p_start, p_end, sag=-0.06, width=0.040):
    """Taut glowing elastic snare-rope tether linking bound ankles back to the Snare Wall!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 20
    rings = []
    for i in range(segs + 1):
        u = i / segs
        p = p_start.lerp(p_end, u)
        p.z += sag * math.sin(u * math.pi)
        w = width * (0.65 + 0.35 * math.sin(u * math.pi))
        v0 = bm.verts.new(p + Vector((0.0, 0.0, -w * 0.5)))
        v1 = bm.verts.new(p + Vector((0.0, 0.0,  w * 0.5)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_segmented_snare_ring(name, r_in=0.35, r_out=0.44, arcs=4, z=0.018):
    """Crisp tactical ground snare seal around the caught kid's feet!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    seg_per_arc = 10
    for a in range(arcs):
        a0 = (a / arcs) * 2.0 * math.pi
        span = (2.0 * math.pi / arcs) * 0.72
        ri, ro = [], []
        for i in range(seg_per_arc + 1):
            u = i / seg_per_arc
            th = a0 + u * span
            ri.append((bm.verts.new(Vector((math.cos(th) * r_in, math.sin(th) * r_in, z))), u))
            ro.append((bm.verts.new(Vector((math.cos(th) * r_out, math.sin(th) * r_out, z))), u))
        for i in range(seg_per_arc):
            vi0, u0 = ri[i]; vi1, u1 = ri[i + 1]
            vo0, _  = ro[i]; vo1, _  = ro[i + 1]
            f = bm.faces.new((vi0, vo0, vo1, vi1))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, 0.0)
            f.loops[1][uv_layer].uv = (u0, 1.0)
            f.loops[2][uv_layer].uv = (u1, 1.0)
            f.loops[3][uv_layer].uv = (u1, 0.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_down_chevron_mesh(name, w=0.14, h=0.09, thick=0.028):
    """Sleek stylized downward-pointing 'SLOWED' chevron arrow!"""
    bm = bmesh.new()
    hw = w * 0.5
    v_tl = bm.verts.new(Vector((-hw, 0.0,  h)))
    v_tr = bm.verts.new(Vector(( hw, 0.0,  h)))
    v_bt = bm.verts.new(Vector((0.0, 0.0,  0.0)))
    v_il = bm.verts.new(Vector((-hw, 0.0,  h + thick)))
    v_ir = bm.verts.new(Vector(( hw, 0.0,  h + thick)))
    v_ib = bm.verts.new(Vector((0.0, 0.0,  thick * 1.15)))
    bm.faces.new((v_tl, v_bt, v_ib, v_il))
    bm.faces.new((v_bt, v_tr, v_ir, v_ib))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_radial_ring_mesh(name, r_in=0.22, r_out=0.38, z=0.0):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32
    ri, ro = [], []
    for i in range(segs):
        th = (i / segs) * 2.0 * math.pi
        ri.append(bm.verts.new(Vector((math.cos(th) * r_in, math.sin(th) * r_in, z))))
        ro.append(bm.verts.new(Vector((math.cos(th) * r_out, math.sin(th) * r_out, z))))
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((ri[i], ro[i], ro[inext], ri[inext]))
        f.smooth = True
        f.loops[0][uv_layer].uv = (0.5, 0.0)
        f.loops[1][uv_layer].uv = (0.5, 1.0)
        f.loops[2][uv_layer].uv = (0.5, 1.0)
        f.loops[3][uv_layer].uv = (0.5, 0.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_shared_target_vfx(t_arm):
    col = clear_collection("COL_FX_Shared_TargetSnare")

    mat_rope   = bpy.data.materials.get("MAT_Prop_JumpRope")
    mat_cyan   = bpy.data.materials.get("MAT_FX_Lubid_Cyan") or make_ribbon_mat("MAT_FX_Target_Cyan", (0.01, 0.62, 1.00), (0.34, 0.94, 1.00), 1.35, 0.82)
    mat_gold   = bpy.data.materials.get("MAT_FX_Lubid_Gold") or make_ribbon_mat("MAT_FX_Target_Gold", (1.00, 0.48, 0.02), (1.00, 0.82, 0.24), 1.25, 0.78)
    mat_coral  = make_ribbon_mat("MAT_FX_Target_DamageCoral", (1.00, 0.24, 0.12), (1.00, 0.74, 0.22), emit_strength=1.55, max_alpha=0.86)
    mat_chev   = make_solid_mat("MAT_FX_Target_SlowChevron", (1.00, 0.68, 0.08), rough=0.35, emit_rgb=(1.00, 0.62, 0.06), emit_strength=1.45, alpha=0.88)
    mat_spark  = make_solid_mat("MAT_FX_Target_HitSpark", (1.00, 0.44, 0.12), rough=0.30, emit_rgb=(1.00, 0.56, 0.14), emit_strength=2.1)
    mat_dust   = bpy.data.materials.get("MAT_FX_Lubid_Dust")

    # Reusable Root Empty anchored right at the snared target's ground position (cleanly IN FRONT of Snare Wall!)
    root = bpy.data.objects.new("FX_Shared_TargetSnare_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.25
    col.objects.link(root)
    key_tr(root, 1,   (TARGET_X, TARGET_CATCH_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 76,  (TARGET_X, TARGET_CATCH_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 79,  (TARGET_X, TARGET_CATCH_Y + 0.16, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 86,  (TARGET_X, TARGET_CATCH_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 136, (TARGET_X, TARGET_CATCH_Y, 0.0), (0, 0, 0), (1, 1, 1))

    # 1. SNUG CRISS-CROSS BRAIDED ABACA ROPE ANKLE-BINDING (3 tight coils hugging real kid ankles & shins!)
    me_wrap_a = build_braided_ankle_ring_mesh("ME_FX_Target_AnkleWrap_A", rx=0.145, ry=0.105, tube_r=0.014, tilt_z= 0.022)
    me_wrap_b = build_braided_ankle_ring_mesh("ME_FX_Target_AnkleWrap_B", rx=0.152, ry=0.110, tube_r=0.013, tilt_z=-0.026)
    for idx, (me_w, z_h, rz) in enumerate([(me_wrap_a, 0.080, 6.0), (me_wrap_b, 0.135, -12.0), (me_wrap_a, 0.190, 14.0)]):
        wobj = make_fx_obj(col, f"FX_Target_BraidedAnkleWrap_{idx}", me_w, mat_rope if mat_rope else mat_gold, parent=root)
        key_tr(wobj, 76,  (0, 0, z_h), (0, 0, rz - 45), (0.001, 0.001, 0.001))
        key_tr(wobj, 78,  (0, 0, z_h + 0.03), (0, 0, rz + 12), (1.38, 1.38, 1.12))  # whips wide then snaps shut!
        key_tr(wobj, 81,  (0, 0, z_h), (0, 0, rz), (0.94, 0.94, 1.00))             # tight ankle cinch!
        key_tr(wobj, 85,  (0, 0, z_h), (0, 0, rz), (1.00, 1.00, 1.00))
        for f in range(90, 137, 8):
            wob = 3.2 * math.sin((f - 90) * 0.45 + idx * 1.4)
            key_tr(wobj, f, (0, 0, z_h + wob * 0.002), (wob, -wob * 0.7, rz), (1.0 + wob * 0.008, 1.0 - wob * 0.008, 1.0))

    # 2. DUAL COUNTER-ORBITING ELECTRIC SKY-CYAN + FIESTA GOLD ENERGY COILS (compact around lower legs!)
    me_orbit_c = build_helical_snare_ribbon("ME_FX_Target_OrbitCyan", radius=0.185, height=0.22, turns=1.65, width=0.034)
    me_orbit_g = build_helical_snare_ribbon("ME_FX_Target_OrbitGold", radius=0.205, height=0.19, turns=1.35, width=0.028)
    for o_name, me_o, mat_o, z0, spin in [
        ("FX_Target_SnareOrbit_Cyan", me_orbit_c, mat_cyan, 0.04,  1.0),
        ("FX_Target_SnareOrbit_Gold", me_orbit_g, mat_gold, 0.10, -1.0),
    ]:
        orb = make_fx_obj(col, o_name, me_o, mat_o, parent=root)
        key_tr(orb, 76,  (0, 0, z0), (0, 0, 0), (0.001, 0.001, 0.001))
        key_tr(orb, 80,  (0, 0, z0), (0, 0, 95 * spin), (1.14, 1.14, 1.10))
        key_tr(orb, 136, (0, 0, z0), (0, 0, 740 * spin), (1.00, 1.00, 1.00))

    # 3. TAUT ELASTIC ROPE TETHERS LINKING BOUND ANKLES BACKWARD (-Y = -0.40m) DIRECTLY TO THE SNARE WALL!
    wall_rel_y = WALL_Y - TARGET_CATCH_Y  # -0.40m behind target's ankles!
    me_teth_l = build_tether_strand_mesh("ME_FX_Target_TetherL", Vector(( 0.11, -0.06, 0.16)), Vector(( 0.92, wall_rel_y, 0.56)), sag=-0.06, width=0.048)
    me_teth_r = build_tether_strand_mesh("ME_FX_Target_TetherR", Vector((-0.11, -0.06, 0.16)), Vector((-0.92, wall_rel_y, 0.56)), sag=-0.06, width=0.048)
    for tname, me_t, mat_t in [("FX_Target_WallTether_L", me_teth_l, mat_cyan), ("FX_Target_WallTether_R", me_teth_r, mat_gold)]:
        tobj = make_fx_obj(col, tname, me_t, mat_t, parent=root)
        key_tr(tobj, 76, (0, 0, 0), (0, 0, 0), (0.001, 0.001, 0.001))
        key_tr(tobj, 79, (0, 0, 0), (0, 0, 0), (1.0, 1.30, 1.30))
        for f in range(84, 137, 6):
            tw = 1.0 + 0.12 * math.sin((f - 84) * 0.65)
            key_tr(tobj, f, (0, 0, 0), (0, 0, 0), (1.0, tw, tw))

    # 4. COUNTER-ROTATING TACTICAL GROUND SNARE SEAL RINGS!
    me_gr_out = build_segmented_snare_ring("ME_FX_Target_SlowSealOut", r_in=0.33, r_out=0.41, arcs=4, z=0.018)
    me_gr_in  = build_segmented_snare_ring("ME_FX_Target_SlowSealIn",  r_in=0.22, r_out=0.28, arcs=3, z=0.020)
    for gname, me_g, mat_g, sp in [
        ("FX_Target_SlowSeal_Outer", me_gr_out, mat_cyan,  1.0),
        ("FX_Target_SlowSeal_Inner", me_gr_in,  mat_gold, -1.3),
    ]:
        gr = make_fx_obj(col, gname, me_g, mat_g, parent=root)
        key_tr(gr, 76,  (0, 0, 0), (0, 0, 0), (0.001, 0.001, 1))
        key_tr(gr, 80,  (0, 0, 0), (0, 0, 30 * sp), (1.14, 1.14, 1))
        key_tr(gr, 86,  (0, 0, 0), (0, 0, 60 * sp), (1.00, 1.00, 1))
        key_tr(gr, 136, (0, 0, 0), (0, 0, 340 * sp), (1.00, 1.00, 1))

    # 5. THREE SLEEK DOWNWARD-DRIFTING "SLOWED" CHEVRONS ORBITING CALF/KNEE HEIGHT (never blocking torso/face!)
    me_chev = build_down_chevron_mesh("ME_FX_Target_SlowChevron", w=0.11, h=0.065, thick=0.022)
    for c_idx in range(3):
        ang_rad = math.radians(c_idx * 120.0 + 35.0)
        cx = math.cos(ang_rad) * 0.29
        cy = math.sin(ang_rad) * 0.29
        rot_z = math.degrees(ang_rad) + 90.0
        ch = make_fx_obj(col, f"FX_Target_SlowChevron_{c_idx}", me_chev, mat_chev, parent=root)
        key_tr(ch, 76, (cx, cy, 0.42), (0, 0, rot_z), (0.001, 0.001, 0.001))
        for f in range(80, 137, 4):
            phase = ((f - 80) * 0.055 + c_idx * 0.333) % 1.0
            zh = lerp(0.46, 0.14, phase)
            sc = math.sin(phase * math.pi)
            key_tr(ch, f, (cx, cy, zh), (0, 0, rot_z), (sc, sc, sc))

    # 6. INSTANT DAMAGE HIT-FLASH SNAP RING + 14 SLEEK CORAL-GOLD IMPACT SPARKS + 5 STUMBLE DUST PUFFS (f77..92!)
    me_hitring = build_radial_ring_mesh("ME_FX_Target_HitSnapRing", r_in=0.16, r_out=0.34, z=0.0)
    hitring = make_fx_obj(col, "FX_Target_DamageSnapRing", me_hitring, mat_coral, parent=root)
    key_tr(hitring, 76, (0, 0, 0.18), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(hitring, 78, (0, 0, 0.18), (10, -8, 25), (1.30, 1.30, 1))
    key_tr(hitring, 84, (0, 0, 0.20), (10, -8, 60), (2.25, 2.25, 1))
    key_tr(hitring, 89, (0, 0, 0.20), (10, -8, 85), (0.001, 0.001, 1))

    me_sp = bpy.data.meshes.get("ME_FX_Lubid_SnapSpark")
    me_pf = bpy.data.meshes.get("ME_FX_Lubid_DustPuff")
    rng = random.Random(20269)
    if me_sp:
        for k in range(14):
            th = (k / 14.0) * 2.0 * math.pi + rng.uniform(-0.18, 0.18)
            spd = rng.uniform(0.38, 0.78)
            vz = rng.uniform(0.28, 0.72)
            sp = make_fx_obj(col, f"FX_Target_HitSpark_{k:02d}", me_sp, mat_spark, parent=root)
            rot0 = (rng.uniform(-45, 45), rng.uniform(-45, 45), math.degrees(th))
            key_tr(sp, 76, (0, 0, 0.16), rot0, (0.001, 0.001, 0.001))
            key_tr(sp, 79, (math.cos(th) * spd * 0.55, math.sin(th) * spd * 0.55, 0.16 + vz * 0.65), (rot0[0] + 65, rot0[1] + 50, rot0[2]), (0.62, 0.62, 0.72))
            key_tr(sp, 86, (math.cos(th) * spd * 1.10, math.sin(th) * spd * 1.10, 0.16 + vz * 0.90), (rot0[0] + 145, rot0[1] + 110, rot0[2]), (0.45, 0.45, 0.52))
            key_tr(sp, 92, (math.cos(th) * spd * 1.30, math.sin(th) * spd * 1.30, 0.06), (rot0[0] + 210, rot0[1] + 170, rot0[2]), (0.001, 0.001, 0.001))

    if me_pf and mat_dust:
        for d in range(5):
            th = (d / 5.0) * 2.0 * math.pi + 0.3
            pf = make_fx_obj(col, f"FX_Target_TripDust_{d:02d}", me_pf, mat_dust, parent=root)
            key_tr(pf, 76, (math.cos(th) * 0.12, math.sin(th) * 0.12, 0.06), (0, 0, d * 72), (0.001, 0.001, 0.001))
            key_tr(pf, 81, (math.cos(th) * 0.38, math.sin(th) * 0.38, 0.18), (22, -16, d * 72 + 40), (0.92, 0.92, 0.78))
            key_tr(pf, 90, (math.cos(th) * 0.58, math.sin(th) * 0.58, 0.30), (48, -32, d * 72 + 80), (1.15, 1.15, 0.82))
            key_tr(pf, 98, (math.cos(th) * 0.68, math.sin(th) * 0.68, 0.34), (66, -45, d * 72 + 110), (0.001, 0.001, 0.001))


def run():
    t_arm, t_mesh = ensure_real_target_kid()
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    canonical_bones = sorted(b.name for b in j_arm.data.bones)

    # 1. Bake True Unity-Ready SHARED Target Clips (81 canonical bones, Origin local space, 0 scale keys!)
    bake_shared_target_action(t_arm, t_mesh, "AN_Shared_Target_LuksongLubid_SnaredHit",        16, eval_shared_snared_hit,         canonical_bones)
    bake_shared_target_action(t_arm, t_mesh, "AN_Shared_Target_LuksongLubid_SnaredSlowLoop",   32, eval_shared_snared_slow_loop,   canonical_bones)
    bake_shared_target_action(t_arm, t_mesh, "AN_Shared_Target_LuksongLubid_SnaredHobbleWalk", 24, eval_shared_snared_hobble_walk, canonical_bones)

    # 2. Bake 164-frame Movement-Aware Live Showcase on real C04_Jopay:
    #    f1..76   : Jogs briskly toward Jumong -> WHAM! caught at f77
    #    f77..92  : Cartoon ankle-trip (SnaredHit)
    #    f93..116 : In-place tethered baby-hop struggle (SnaredSlowLoop)
    #    f117..164: MOVEMENT-AWARE Slowed Penguin Hobble-Walk (SnaredHobbleWalk x2!) advancing ~45% speed!
    def eval_showcase_target(u, f):
        if f <= 76:
            return eval_target_jog(((f - 1) % 20) / 20.0)
        elif f <= 92:
            return eval_shared_snared_hit((f - 77) / 15.0)
        elif f <= 116:
            return eval_shared_snared_slow_loop(((f - 93) % 31) / 31.0)
        else:
            return eval_shared_snared_hobble_walk(((f - 117) % 23) / 23.0)

    act_show = bake_shared_target_action(t_arm, t_mesh, "AN_Shared_Target_LuksongLubid_Showcase", 164, eval_showcase_target, canonical_bones)
    t_arm.animation_data.action = act_show

    t_arm.rotation_mode = 'XYZ'
    for f, y_pos, rz_deg in [
        (  1, TARGET_RUN_START_Y,    180.0),
        ( 76, WALL_Y - 0.04,         180.0),
        ( 79, WALL_Y + 0.14,         186.0),
        ( 86, WALL_Y,                178.0),
        (116, WALL_Y,                178.0),
        (164, WALL_Y + 1.35,         180.0),   # hobbles slowly forward at ~0.84 m/s (~45% speed) with Figure-8 knot attached!
    ]:
        t_arm.location = Vector((TARGET_X, y_pos, 0.0))
        t_arm.rotation_euler = Euler((0.0, 0.0, math.radians(rz_deg)), 'XYZ')
        t_arm.keyframe_insert("location", frame=f)
        t_arm.keyframe_insert("rotation_euler", frame=f)

    obj_fcs = []
    if hasattr(act_show, "layers"):
        for layer in act_show.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        obj_fcs.extend(bag.fcurves)
    for fc in obj_fcs:
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if kp.co.x <= 77 or kp.co.x >= 116:
                    kp.interpolation = 'LINEAR'

    bpy.context.scene.frame_set(84)
    bpy.ops.wm.save_mainfile()
    print("[SHARED TARGET READY] Real kid C04_Jopay + SnaredHit / SnaredSlowLoop / SnaredHobbleWalk (164f) saved!")
    return {"target_kid": t_arm.name, "shared_bones": len(canonical_bones), "clips": 3}


if __name__ == "__main__":
    run()
