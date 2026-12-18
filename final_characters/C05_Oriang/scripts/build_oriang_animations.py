"""
Hero #3: C05_Oriang (Defender — Jackstone, Kadang-Kadang, Langit-Lupa) — Complete 11-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical Rig Engine | ZERO .scale fcurves | Rest-Roll-Agnostic Auto-IK + Skirt Physics

Clips baked onto C05_Oriang_Armature (109 bones: 81 canonical + 3 bag + 25 layered skirt; saved in C05_Oriang_Skills_Showcase.blend):
  Skill 1 — Jackstone (Deft Filipino yard-game scatter trap):
    1. AN_C05_Oriang_Jackstone_Equip         (1..18)  : Graceful scoop-up of colorful jacks & playful little ball toss
    2. AN_C05_Oriang_Jackstone_HoldLoop      (1..36)  : Seamless buoyant ready-to-scatter jackstone juggle poise (Layer 1 safe)
    3. AN_C05_Oriang_Jackstone_Cast          (1..26)  : Sweeping underhand yard-game scatter wrist-fan + graceful skirt swish
  Skill 2 — Kadang-Kadang (Rhythmic halved coconut-shell "TOK-TOK!" echo clap):
    4. AN_C05_Oriang_Kadang_Equip            (1..18)  : Lifts two halved coconut shells (bao) up eagerly in both hands
    5. AN_C05_Oriang_Kadang_HoldLoop         (1..36)  : Seamless mischievous rhythmic clop-clop anticipation bounce (Layer 1 safe)
    6. AN_C05_Oriang_Kadang_ClapCast         (1..26)  : Crisp playful double "TOK-TOK!" clap -> sweeping throw-point downrange
  Skill 3 / Ult — Langit-Lupa (Serene Earth-to-Heaven AoE uplift revive):
    7. AN_C05_Oriang_LangitLupa_Start        (1..18)  : Graceful low Lupa (earth) bend, palms hovering gently near ground
    8. AN_C05_Oriang_LangitLupa_ChannelLoop  (1..36)  : Seamless serene radiant Langit (heaven) uplift, softly billowing skirt
    9. AN_C05_Oriang_LangitLupa_Finish       (1..24)  : Warm clasped-hands blessing & graceful settle onto flat bare feet

Shared Target Clips (81 canonical bones, baked on C03_Inggo_Armature, proportion-adaptive across ALL 12 Youngstars!):
   10. AN_Shared_Target_Jackstone_OuchSlow    (1..28)  : Seamless playful careful tiptoeing "ouch-stepping-on-jacks!" hobble
   11. AN_Shared_Target_LangitLupa_LiftRevive (1..44)  : Fallen teammate levitates +0.50m (Lupa -> Langit) -> gentle touchdown

Exporter API:
  Exposes `bake_canonical_action`, `eval_shared_jackstone_slow`, `eval_shared_langitlupa_revive`,
  `ORIANG_CLIPS`, `TARGET_CLIPS`, `apply_kid_pose` so Unity exporters can bake natively onto ALL 12 Youngstars.

Blender 5.3 APIs used:
  - action.layers / strip.channelbags (slotted actions in Blender 5.x)
  - scene.render.engine = 'BLENDER_EEVEE'
  - bpy.data.meshes / bmesh / mathutils
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion, Matrix

MM = 0.001
FPS = 30

ORIANG_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C05_Oriang/C05_Oriang.blend"
INGGO_BLEND  = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C03_Inggo/C03_Inggo.blend"
JOPAY_BLEND  = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C04_Jopay/C04_Jopay.blend"
OUT_BLEND    = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C05_Oriang/C05_Oriang_Skills_Showcase.blend"

INGGO_STAGE_X = 2.40   # Witness target C03_Inggo X position in showcase blend

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clips across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# Calibrated showcase prop constants (1 Blender unit = 1 metre)
PALM_GRIP_OFFSET = 0.040
BAO_RADIUS       = 0.056   # Halved coconut shell radius (~11.2 cm diameter)
BAO_DEPTH        = 0.049   # Halved coconut shell cup depth
BAO_WALL_THICK   = 5.5 * MM
JACK_RADIUS      = 0.029   # Stylized vibrant playable jackstone star radius
JACK_BALL_RADIUS = 0.031   # Bouncy rubber jackstone ball radius

# Oriang's 8 radial skirt chains (chain_key, unit radial XY direction in character rest space)
SKIRT_CHAINS = [
    ("f",  Vector(( 0.000, -1.000, 0.0))),
    ("fl", Vector(( 0.707, -0.707, 0.0))),
    ("l",  Vector(( 1.000,  0.000, 0.0))),
    ("bl", Vector(( 0.707,  0.707, 0.0))),
    ("b",  Vector(( 0.000,  1.000, 0.0))),
    ("br", Vector((-0.707,  0.707, 0.0))),
    ("r",  Vector((-1.000,  0.000, 0.0))),
    ("fr", Vector((-0.707, -0.707, 0.0))),
]


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_vec(a, b, t):
    return Vector((lerp(a.x, b.x, t), lerp(a.y, b.y, t), lerp(a.z, b.z, t)))


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t):
    t = clamp(t)
    return t * t * t


def ease_out_back(t, s=1.30):
    t = clamp(t) - 1.0
    return 1.0 + t * t * ((s + 1.0) * t + s)


def deg(d):
    return math.radians(d)


# ---------------------------------------------------------------------------
# Rest-Roll-Agnostic Auto-Axis Rigging Engine (Zero Twist across ALL 12 Kids!)
# Reused directly from proven C03_Inggo & C04_Jopay engine + Oriang skirt wave
# ---------------------------------------------------------------------------
def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.location = Vector((0.0, 0.0, 0.0))
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.scale = Vector((1.0, 1.0, 1.0))


def detect_best_local_axis(bone, want_world_dir):
    m = bone.matrix_local.to_3x3().normalized()
    w = want_world_dir.normalized()
    candidates = [('X', m.col[0]), ('-X', -m.col[0]), ('Z', m.col[2]), ('-Z', -m.col[2])]
    return max(candidates, key=lambda kv: kv[1].dot(w))[0]


def set_bone_world_offset(arm, bname, world_delta):
    pb = arm.pose.bones[bname]
    rest_w = (arm.matrix_world @ pb.bone.matrix_local).to_3x3().normalized()
    pb.location = rest_w.inverted() @ world_delta


def set_bone_rot_local(pb, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Euler((deg(rx_deg), deg(ry_deg), deg(rz_deg)), 'XYZ').to_quaternion()


def apply_bone_world_delta_rot(arm, pb, q_world_delta):
    """Apply a world-space incremental quaternion rotation cleanly independent of bone rest roll."""
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()
    cur_w = (parent_w @ rest_local).normalized()
    want_w = q_world_delta.to_matrix() @ cur_w
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (cur_w.inverted() @ want_w).to_quaternion().normalized()


def set_clavicle_world_rot(arm, side, lift_deg=0.0, protract_deg=0.0):
    """Rest-roll-agnostic clavicle lift & forward protraction (handles flipped clavicle_r cleanly!)."""
    pb = arm.pose.bones[f"clavicle_{side}"]
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        parent_rest = (arm.matrix_world @ pb.parent.bone.matrix_local).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        parent_rest = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()

    cur_w = parent_w @ rest_local
    torso_delta = parent_w @ parent_rest.inverted()
    fwd_ax = (torso_delta @ Vector((0.0, -1.0, 0.0))).normalized()
    up_ax  = (torso_delta @ Vector((0.0,  0.0, 1.0))).normalized()

    sign = 1.0 if side == 'l' else -1.0
    q_lift = Quaternion(fwd_ax, deg(sign * lift_deg))
    q_fwd  = Quaternion(up_ax,  deg(-sign * protract_deg))
    want_w = (q_fwd @ q_lift).to_matrix() @ cur_w

    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (cur_w.inverted() @ want_w).to_quaternion().normalized()


def aim_bone_world_y(arm, pb, dir_w, pole_w, pole_axis='Z'):
    y_w = dir_w.normalized()
    p = pole_w - y_w * pole_w.dot(y_w)
    if p.length < 1e-6:
        p = Vector((0.0, -1.0, 0.0)) - y_w * y_w.dot(Vector((0.0, -1.0, 0.0)))
    if p.length < 1e-6:
        p = Vector((1.0, 0.0, 0.0))
    p.normalize()

    if pole_axis == 'Z':
        z_w = p; x_w = y_w.cross(z_w).normalized(); z_w = x_w.cross(y_w).normalized()
    elif pole_axis == '-Z':
        z_w = -p; x_w = y_w.cross(z_w).normalized(); z_w = x_w.cross(y_w).normalized()
    elif pole_axis == 'X':
        x_w = p; z_w = x_w.cross(y_w).normalized(); x_w = y_w.cross(z_w).normalized()
    else:
        x_w = -p; z_w = x_w.cross(y_w).normalized(); x_w = y_w.cross(z_w).normalized()

    want_w = Matrix((x_w, y_w, z_w)).transposed()
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = ((parent_w @ rest_local).inverted() @ want_w).to_quaternion().normalized()


def orient_hand_zero_twist(arm, pb_forearm, pb_hand, aim_w, palm_dir_w=None, side='l', max_twist_deg=60.0):
    """Zero-twist anatomical hand orientation with forearm twist sharing (strictly <= 60 deg wrist twist)."""
    parent_w = (arm.matrix_world @ pb_hand.parent.matrix).to_3x3().normalized()
    rest_local = pb_hand.parent.bone.matrix_local.to_3x3().inverted() @ pb_hand.bone.matrix_local.to_3x3()
    natural_w = (parent_w @ rest_local).normalized()

    nat_y = natural_w.col[1].normalized()
    tgt_y = aim_w.normalized()
    q_swing = nat_y.rotation_difference(tgt_y)
    swung_w = q_swing.to_matrix() @ natural_w

    twist_rad = 0.0
    if palm_dir_w is not None and palm_dir_w.length > 1e-5:
        rest_hand_w = pb_hand.bone.matrix_local.to_3x3().normalized()
        rest_palm_world = Vector((-1.0, 0.0, 0.0)) if side == 'l' else Vector((1.0, 0.0, 0.0))
        palm_local = (rest_hand_w.inverted() @ rest_palm_world)
        palm_local.y = 0.0
        if palm_local.length > 1e-5:
            palm_local.normalize()
            cur_palm_w = (swung_w @ palm_local)
            cur_palm_w = (cur_palm_w - tgt_y * cur_palm_w.dot(tgt_y))
            want_palm_w = (palm_dir_w.normalized() - tgt_y * palm_dir_w.normalized().dot(tgt_y))
            if cur_palm_w.length > 1e-5 and want_palm_w.length > 1e-5:
                cur_palm_w.normalize()
                want_palm_w.normalize()
                cos_t = clamp(cur_palm_w.dot(want_palm_w), -1.0, 1.0)
                sin_t = tgt_y.dot(cur_palm_w.cross(want_palm_w))
                twist_rad = math.atan2(sin_t, cos_t)
                lim = deg(max_twist_deg)
                twist_rad = max(-lim, min(lim, twist_rad))

    q_twist = Quaternion(tgt_y, twist_rad)
    want_w = q_twist.to_matrix() @ swung_w

    pb_hand.rotation_mode = 'QUATERNION'
    pb_hand.rotation_quaternion = (natural_w.inverted() @ want_w).to_quaternion().normalized()

    for tname, frac in [(f"lowerarm_twist_01_{side}", 0.22), (f"lowerarm_twist_02_{side}", 0.44)]:
        pb_tw = arm.pose.bones.get(tname)
        if pb_tw:
            pb_tw.rotation_mode = 'QUATERNION'
            pb_tw.rotation_quaternion = Quaternion(Vector((0.0, 1.0, 0.0)), twist_rad * frac)


def solve_2bone_ik_auto(
    arm, upper_name, lower_name, end_name, target_w, pole_w, rest_pole_dir_w,
    end_aim_w=None, palm_dir_w=None, side=None
):
    pb_u = arm.pose.bones[upper_name]
    pb_l = arm.pose.bones[lower_name]
    pb_e = arm.pose.bones[end_name]
    pole_u = detect_best_local_axis(pb_u.bone, rest_pole_dir_w)
    pole_l = detect_best_local_axis(pb_l.bone, rest_pole_dir_w)

    p0 = arm.matrix_world @ pb_u.head
    l1 = (pb_l.bone.head_local - pb_u.bone.head_local).length
    l2 = (pb_e.bone.head_local - pb_l.bone.head_local).length

    to_t = target_w - p0
    # 7mm cushion below full extension prevents knee/elbow hyperextension cleanly!
    d = max(abs(l1 - l2) + 0.008, min(l1 + l2 - 0.007, to_t.length))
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

    if end_aim_w is not None and side is not None:
        orient_hand_zero_twist(arm, pb_l, pb_e, end_aim_w, palm_dir_w=palm_dir_w, side=side)
    elif end_aim_w is not None:
        hand_pole_ax = detect_best_local_axis(pb_e.bone, Vector((0.0, -1.0, 0.0)))
        aim_bone_world_y(arm, pb_e, end_aim_w, Vector((0.0, -1.0, 0.25)), pole_axis=hand_pole_ax)


def pose_fingers(arm, side, curl=0.45, spread=0.25, grip_style='default'):
    sign = -1.0 if side == 'l' else 1.0
    if grip_style == 'pinch':
        # Playful jackstone pickup / ball toss pinch
        per_finger = [0.42, 0.48, 0.72, 0.78]
        splay_mult = 0.24
    elif grip_style == 'cup':
        # Cradling a halved coconut shell (bao) dome or handful of colorful jacks
        per_finger = [0.58, 0.64, 0.66, 0.62]
        splay_mult = 0.42
    elif grip_style == 'grace':
        # Lyrical Filipino dance / Langit-Lupa graceful floating fingers (softly cascaded!)
        per_finger = [0.12, 0.18, 0.26, 0.20]
        splay_mult = 0.58
    elif grip_style == 'bless':
        # Warm clasped-hands blessing (gentle straight fingers touching cleanly!)
        per_finger = [0.06, 0.07, 0.08, 0.10]
        splay_mult = 0.10
    elif grip_style == 'bar':
        per_finger = [0.88, 0.94, 0.94, 0.88]
        splay_mult = 0.08
    elif grip_style == 'open':
        per_finger = [0.04, 0.06, 0.08, 0.10]
        splay_mult = 0.94
    else:
        per_finger = [curl, curl * 1.04, curl * 1.08, curl * 1.02]
        splay_mult = spread

    for fidx, fname in enumerate(["index", "middle", "ring", "pinky"]):
        c = per_finger[fidx]
        base = 6.0 + c * 68.0
        splay = (fidx - 1.5) * 7.0 * splay_mult * (-sign)
        for seg, mult in [("01", 0.90), ("02", 1.10), ("03", 0.84)]:
            pb = arm.pose.bones.get(f"{fname}_{seg}_{side}")
            if pb:
                set_bone_rot_local(pb, rx_deg=sign * base * mult, ry_deg=0.0, rz_deg=splay if seg == "01" else 0.0)

    if grip_style == 'pinch':
        thumb_spec = [("01", sign * 30.0, -sign * 22.0), ("02", sign * 24.0, 0.0), ("03", sign * 16.0, 0.0)]
    elif grip_style == 'cup':
        thumb_spec = [("01", sign * 26.0, -sign * 26.0), ("02", sign * 28.0, 0.0), ("03", sign * 20.0, 0.0)]
    elif grip_style == 'grace':
        thumb_spec = [("01", sign * 10.0, -sign * 14.0), ("02", sign * 8.0, 0.0), ("03", sign * 6.0, 0.0)]
    elif grip_style == 'bless':
        thumb_spec = [("01", sign * 8.0, -sign * 10.0), ("02", sign * 6.0, 0.0), ("03", sign * 4.0, 0.0)]
    elif grip_style == 'bar':
        thumb_spec = [("01", sign * 42.0, -sign * 28.0), ("02", sign * 48.0, 0.0), ("03", sign * 38.0, 0.0)]
    else:
        c = curl if grip_style != 'open' else 0.05
        thumb_spec = [
            ("01", sign * (10.0 + 26.0 * c), -sign * 10.0),
            ("02", sign * (8.0 + 36.0 * c), 0.0),
            ("03", sign * (6.0 + 30.0 * c), 0.0),
        ]
    for seg, rx, rz in thumb_spec:
        pb = arm.pose.bones.get(f"thumb_{seg}_{side}")
        if pb:
            set_bone_rot_local(pb, rx_deg=rx, ry_deg=0.0, rz_deg=rz)


def pose_oriang_skirt_and_bag(
    arm,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    skirt_billow=4.0,
    skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0,
    skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
    bag_out_deg=4.0,
    bag_back_deg=2.0,
):
    """
    Graceful, stretch-free, leg-clearance-safe animation for Oriang's 25 skirt bones
    (`skirt_root`, `skirt_{f,fl,l,bl,b,br,r,fr}_01..03`) and 3 hip pouch bones (`bag_root/01/02`).
    Safely no-ops on rigs without skirt/bag bones (such as C03_Inggo).
    """
    # Gentle pouch sway (world-space delta so zero roll artifacts!)
    pb_b1 = arm.pose.bones.get("bag_01")
    pb_b2 = arm.pose.bones.get("bag_02")
    if pb_b1 is not None:
        q_b1 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(bag_out_deg, -14.0, 18.0))) @ \
               Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(bag_back_deg, -14.0, 14.0)))
        apply_bone_world_delta_rot(arm, pb_b1, q_b1)
    if pb_b2 is not None:
        bpy.context.view_layer.update()
        q_b2 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(bag_out_deg * 0.45, -8.0, 10.0))) @ \
               Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(bag_back_deg * 0.45, -8.0, 8.0)))
        apply_bone_world_delta_rot(arm, pb_b2, q_b2)

    pb_root = arm.pose.bones.get("skirt_root")
    if pb_root is None:
        return

    # True gravity compensation on skirt_root: pelvis_pitch < 0 leans torso forward & tilts skirt BACK (+Y),
    # so rotating around +X by +pelvis_pitch * 0.85 brings skirt_root cleanly back to vertical drape!
    q_grav = Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(pelvis_pitch * 0.85, -18.0, 18.0))) @ \
             Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(-pelvis_roll * 0.45, -12.0, 12.0)))
    apply_bone_world_delta_rot(arm, pb_root, q_grav)
    bpy.context.view_layer.update()

    # Exact puffy-pants capsule-clearance check so Oriang's maroon pants NEVER clip through her layered skirt!
    pel_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    crouch_drop = max(0.0, 0.514 - pel_w.z)
    crouch_front_extra = clamp(crouch_drop * 125.0, 0.0, 14.0)

    # Collect world-space thigh/knee surface spheres (R_PANTS accounts for puffy maroon pants volume!)
    thigh_spheres = []
    for side in ('l', 'r'):
        pb_th = arm.pose.bones.get(f"thigh_{side}")
        pb_cf = arm.pose.bones.get(f"calf_{side}")
        if pb_th and pb_cf:
            p_th = arm.matrix_world @ pb_th.head
            p_cf = arm.matrix_world @ pb_cf.head
            for frac, rad_p in ((0.28, 0.072), (0.55, 0.078), (0.80, 0.078), (0.98, 0.074)):
                thigh_spheres.append((lerp_vec(p_th, p_cf, frac), rad_p))

    yaw_q = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw))
    up_z = Vector((0.0, 0.0, 1.0))
    wind_v = Vector((skirt_wind_xy[0], skirt_wind_xy[1], 0.0))
    wind_mag = wind_v.length
    wind_ax = wind_v.cross(up_z).normalized() if wind_mag > 1e-4 else Vector((1.0, 0.0, 0.0))

    # Pre-compute smooth per-chain flare + true forward-drape push direction (so thighs drape skirt FORWARD, never peel sideways!)
    chain_flares = []
    chain_push_dirs = []
    for idx, (cname, rad_rest) in enumerate(SKIRT_CHAINS):
        rad_w = (yaw_q @ rad_rest).normalized()
        theta = idx * (2.0 * math.pi / 8.0)
        ripple = skirt_wave_amp * math.sin(skirt_wave_phase + theta)

        pb1 = arm.pose.bones.get(f"skirt_{cname}_01")
        pb3 = arm.pose.bones.get(f"skirt_{cname}_03") or arm.pose.bones.get(f"skirt_{cname}_02") or pb1
        if pb1 is None or pb3 is None:
            chain_flares.append(clamp(skirt_billow + ripple, 2.0, 56.0))
            chain_push_dirs.append(rad_w.copy())
            continue
        p1_head = arm.matrix_world @ pb1.head
        p3_nat = arm.matrix_world @ pb3.tail
        nat_v = p3_nat - p1_head

        # For front-side panels (fl/fr), forward-bending thighs drape fabric predominantly FORWARD (-Y) over knees!
        push_dir = rad_w.copy()
        if cname == "fl":
            fwd_bias_dir = (yaw_q @ Vector((0.30, -0.954, 0.0))).normalized()
        elif cname == "fr":
            fwd_bias_dir = (yaw_q @ Vector((-0.30, -0.954, 0.0))).normalized()
        else:
            fwd_bias_dir = rad_w

        nat_rad = max(0.0, nat_v.x * fwd_bias_dir.x + nat_v.y * fwd_bias_dir.y)
        nat_dz  = max(0.06, -nat_v.z)
        nat_ang = math.degrees(math.atan2(nat_rad, nat_dz))

        leg_extra = 0.0
        for sp_c, sp_r in thigh_spheres:
            rel = sp_c - p1_head
            dz = -rel.z
            if dz < 0.03 or dz > 0.30:
                continue
            along = rel.x * fwd_bias_dir.x + rel.y * fwd_bias_dir.y
            perp_v = Vector((rel.x - along * fwd_bias_dir.x, rel.y - along * fwd_bias_dir.y, 0.0))
            perp_d = perp_v.length
            if perp_d < sp_r + 0.095:
                sector_w = clamp(1.0 - max(0.0, perp_d - sp_r * 0.55) / 0.115, 0.0, 1.0)
                req_rad = along + sp_r * (1.06 + 0.08 * sector_w)
                if req_rad > 0.0:
                    req_ang = math.degrees(math.atan2(req_rad, dz))
                    need = max(0.0, (req_ang - nat_ang) * sector_w)
                    leg_extra = max(leg_extra, need)

        if leg_extra > 1.0 and cname in ("fl", "fr"):
            # Smoothly steer flare axis toward forward drape over the knee so cloth covers front of thigh cleanly!
            blend_w = clamp(leg_extra / 16.0, 0.0, 0.88)
            push_dir = lerp_vec(rad_w, fwd_bias_dir, blend_w).normalized()

        front_bias = crouch_front_extra if cname in ("f", "fl", "fr") else (crouch_front_extra * 0.35)
        total_flare = clamp(skirt_billow + ripple + max(leg_extra, front_bias), 2.0, 56.0)
        chain_flares.append(total_flare)
        chain_push_dirs.append(push_dir)

    # Gentle circular neighbor smoothing (keeps hem bell silky continuous while preserving peak leg clearance!)
    smooth_flares = []
    for i in range(8):
        f_prev = chain_flares[(i - 1) % 8]
        f_curr = chain_flares[i]
        f_next = chain_flares[(i + 1) % 8]
        blended = 0.22 * f_prev + 0.56 * f_curr + 0.22 * f_next
        smooth_flares.append(max(blended, f_curr * 0.96))

    for idx, (cname, rad_rest) in enumerate(SKIRT_CHAINS):
        flare_dir = chain_push_dirs[idx]
        flare_ax = flare_dir.cross(up_z).normalized()
        flare_tot = smooth_flares[idx]
        theta = idx * (2.0 * math.pi / 8.0)
        hem_ripple = skirt_wave_amp * 0.65 * math.sin(skirt_wave_phase + theta - 0.9)

        # Open smoothly from upper-hip 01 -> 02 -> 03 so puffy thighs sit cleanly INSIDE the skirt bell!
        seg_specs = [
            ("01", flare_tot * 0.72, skirt_swish_yaw * 0.25, wind_mag * 0.30),
            ("02", flare_tot * 0.18 + hem_ripple * 0.40, skirt_swish_yaw * 0.40, wind_mag * 0.40),
            ("03", flare_tot * 0.10 + hem_ripple * 0.60, skirt_swish_yaw * 0.35, wind_mag * 0.30),
        ]
        for seg, f_deg, sw_deg, w_deg in seg_specs:
            pb = arm.pose.bones.get(f"skirt_{cname}_{seg}")
            if pb is None:
                continue
            q_fl = Quaternion(flare_ax, deg(clamp(f_deg, -4.0, 38.0)))
            q_sw = Quaternion(up_z,     deg(clamp(sw_deg, -14.0, 14.0)))
            q_wd = Quaternion(wind_ax,  deg(clamp(w_deg, -10.0, 10.0))) if wind_mag > 1e-4 else Quaternion((1, 0, 0, 0))
            apply_bone_world_delta_rot(arm, pb, q_sw @ q_wd @ q_fl)
            bpy.context.view_layer.update()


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


def strip_scale_fcurves(action):
    if action is None:
        return 0
    removed = 0
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    for fc in list(bag.fcurves):
                        if fc.data_path.endswith(".scale"):
                            bag.fcurves.remove(fc)
                            removed += 1
    elif hasattr(action, "fcurves"):
        for fc in list(action.fcurves):
            if fc.data_path.endswith(".scale"):
                action.fcurves.remove(fc)
                removed += 1
    return removed


def apply_kid_pose(
    arm, mesh,
    pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=0.0,
    air_lift_z=0.0,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=0.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=0.0, head_roll=0.0, head_yaw=0.0,
    clav_lift_l=0.0, clav_lift_r=0.0,
    clav_fwd_l=0.0, clav_fwd_r=0.0,
    foot_l_xy=( 0.120,  0.00), foot_r_xy=(-0.120,  0.00),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.14, -0.38, -0.14)),
    knee_r_bias=Vector((-0.14, -0.38, -0.14)),
    hand_l_tgt=Vector(( 0.22, -0.12, 0.56)),
    hand_r_tgt=Vector((-0.22, -0.12, 0.56)),
    elbow_l_off=Vector(( 0.22,  0.22, -0.14)),
    elbow_r_off=Vector((-0.22,  0.22, -0.14)),
    hand_aim_l=Vector(( 0.18, -0.82, -0.35)),
    hand_aim_r=Vector((-0.18, -0.82, -0.35)),
    palm_l=None, palm_r=None,
    hand_curl_l=0.35, hand_curl_r=0.35,
    hand_spread_l=0.30, hand_spread_r=0.30,
    grip_l='default', grip_r='default',
    blink_l=0.0, blink_r=0.0,
    bag_out_deg=4.0, bag_back_deg=2.0,
    skirt_billow=4.0, skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0, skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
    proportional=False,
):
    """
    Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH kids!
    - `proportional=True` (shared target clips): scales ground-relative pelvis drop, foot lifts,
      stance stride, and shoulder-relative hand targets to fit EVERY kid (shortest C04_Jopay to tallest C05_Oriang!).
    - `air_lift_z`: unscaled uniform vertical levitation (+0.50 m Langit-Lupa lift) applied cleanly to
      pelvis, feet, AND hands so airborne characters levitate gracefully with zero leg overstretch!
    """
    clear_pose(arm)
    bones = arm.data.bones
    base_y = bones["pelvis"].head_local.y
    pel_rest_z = bones["pelvis"].head_local.z
    sh_rest_z  = bones["upperarm_l"].head_local.z
    foot_rest_z = bones["foot_l"].head_local.z

    eff_pelvis_dz = pelvis_dz
    eff_foot_l_z = foot_l_z
    eff_foot_r_z = foot_r_z
    eff_fl_xy = foot_l_xy
    eff_fr_xy = foot_r_xy
    hand_z_shift = 0.0
    hand_xy_scale = 1.0

    if proportional:
        usable_lg = max(0.25, pel_rest_z - foot_rest_z)
        leg_ratio = usable_lg / REF_USABLE_LG
        eff_pelvis_dz = pelvis_dz * leg_ratio
        eff_foot_l_z = foot_l_z * leg_ratio
        eff_foot_r_z = foot_r_z * leg_ratio
        stride_scale = lerp(1.0, leg_ratio, 0.72)
        eff_fl_xy = (foot_l_xy[0], foot_l_xy[1] * stride_scale)
        eff_fr_xy = (foot_r_xy[0], foot_r_xy[1] * stride_scale)
        hand_z_shift = (sh_rest_z - REF_SH_Z) + (eff_pelvis_dz - pelvis_dz)
        actual_arm = (bones["lowerarm_l"].head_local - bones["upperarm_l"].head_local).length + \
                     (bones["hand_l"].head_local - bones["lowerarm_l"].head_local).length
        hand_xy_scale = clamp(actual_arm / REF_ARM_LEN, 0.88, 1.12)

    # Apply unscaled uniform air levitation (Langit-Lupa +0.50m) cleanly across entire body
    tot_pelvis_dz = eff_pelvis_dz + air_lift_z
    tot_foot_l_z  = eff_foot_l_z  + air_lift_z
    tot_foot_r_z  = eff_foot_r_z  + air_lift_z
    tot_hand_z_sh = hand_z_shift  + air_lift_z

    set_bone_world_offset(arm, "pelvis", Vector((pelvis_dx, pelvis_dy, tot_pelvis_dz)))
    set_bone_rot_local(arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)
    for sname, w in [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]:
        set_bone_rot_local(arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)
    set_bone_rot_local(arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)

    bpy.context.view_layer.update()
    set_clavicle_world_rot(arm, 'l', lift_deg=clav_lift_l, protract_deg=clav_fwd_l)
    set_clavicle_world_rot(arm, 'r', lift_deg=clav_lift_r, protract_deg=clav_fwd_r)
    bpy.context.view_layer.update()

    # Legs (auto-detected front-of-knee pole + exact flat barefoot sole + optional kneeling flat toe-ball)
    pelvis_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    fl_tgt = Vector((eff_fl_xy[0], eff_fl_xy[1] + base_y, foot_rest_z + tot_foot_l_z))
    fr_tgt = Vector((eff_fr_xy[0], eff_fr_xy[1] + base_y, foot_rest_z + tot_foot_r_z))
    solve_2bone_ik_auto(arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + knee_l_bias, Vector((0.0, -1.0, 0.0)))
    solve_2bone_ik_auto(arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + knee_r_bias, Vector((0.0, -1.0, 0.0)))

    bpy.context.view_layer.update()
    for f_name, b_name, fp, fy, b_flat in (
        ("foot_l", "ball_l", foot_l_pitch, foot_l_yaw, ball_l_flat),
        ("foot_r", "ball_r", foot_r_pitch, foot_r_yaw, ball_r_flat),
    ):
        pb_f = arm.pose.bones[f_name]
        rest_w_3 = (arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        q_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.25 + fy)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-fp))
        want_w_3 = q_w.to_matrix() @ rest_w_3
        parent_w_3 = (arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        pb_f.rotation_quaternion = ((parent_w_3 @ rest_local_3).inverted() @ want_w_3).to_quaternion().normalized()

        if b_flat and b_name in arm.pose.bones:
            bpy.context.view_layer.update()
            pb_b = arm.pose.bones[b_name]
            b_rest_w = (arm.matrix_world @ pb_b.bone.matrix_local).to_3x3().normalized()
            q_flat = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.25 + fy))
            b_want_w = q_flat.to_matrix() @ b_rest_w
            bp_w = (arm.matrix_world @ pb_b.parent.matrix).to_3x3().normalized()
            b_rest_loc = pb_b.parent.bone.matrix_local.to_3x3().inverted() @ pb_b.bone.matrix_local.to_3x3()
            pb_b.rotation_quaternion = ((bp_w @ b_rest_loc).inverted() @ b_want_w).to_quaternion().normalized()

    # Arms & Hands
    bpy.context.view_layer.update()
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head

    hl = Vector((hand_l_tgt.x * hand_xy_scale, hand_l_tgt.y * hand_xy_scale + base_y, hand_l_tgt.z + tot_hand_z_sh))
    hr = Vector((hand_r_tgt.x * hand_xy_scale, hand_r_tgt.y * hand_xy_scale + base_y, hand_r_tgt.z + tot_hand_z_sh))

    solve_2bone_ik_auto(
        arm, "upperarm_l", "lowerarm_l", "hand_l", hl, sh_l + elbow_l_off, Vector((0.0, 1.0, 0.0)),
        end_aim_w=hand_aim_l.normalized(), palm_dir_w=palm_l, side='l'
    )
    solve_2bone_ik_auto(
        arm, "upperarm_r", "lowerarm_r", "hand_r", hr, sh_r + elbow_r_off, Vector((0.0, 1.0, 0.0)),
        end_aim_w=hand_aim_r.normalized(), palm_dir_w=palm_r, side='r'
    )
    pose_fingers(arm, 'l', curl=hand_curl_l, spread=hand_spread_l, grip_style=grip_l)
    pose_fingers(arm, 'r', curl=hand_curl_r, spread=hand_spread_r, grip_style=grip_r)

    # Graceful stretch-free, leg-clearance-safe layered skirt & pouch animation (active on Oriang, no-op on rigs w/o skirt)
    bpy.context.view_layer.update()
    pose_oriang_skirt_and_bag(
        arm,
        pelvis_pitch=pelvis_pitch, pelvis_roll=pelvis_roll, pelvis_yaw=pelvis_yaw,
        skirt_billow=skirt_billow, skirt_swish_yaw=skirt_swish_yaw,
        skirt_wave_phase=skirt_wave_phase, skirt_wave_amp=skirt_wave_amp,
        skirt_wind_xy=skirt_wind_xy,
        bag_out_deg=bag_out_deg, bag_back_deg=bag_back_deg,
    )

    if mesh and mesh.data.shape_keys:
        if "eyeBlinkLeft" in mesh.data.shape_keys.key_blocks:
            mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        if "eyeBlinkRight" in mesh.data.shape_keys.key_blocks:
            mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)


def blend_pose_dicts(a, b, t):
    out = {}
    keys = set(a.keys()) | set(b.keys())
    for k in keys:
        va = a.get(k)
        vb = b.get(k)
        if va is None:
            out[k] = vb
        elif vb is None:
            out[k] = va
        elif isinstance(va, bool) or isinstance(vb, bool):
            out[k] = vb if t >= 0.5 else va
        elif isinstance(va, Vector) and isinstance(vb, Vector):
            out[k] = lerp_vec(va, vb, t)
        elif isinstance(va, tuple) and isinstance(vb, tuple):
            out[k] = tuple(lerp(x, y, t) for x, y in zip(va, vb))
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = lerp(va, vb, t)
        else:
            out[k] = vb if t >= 0.5 else va
    return out


# ---------------------------------------------------------------------------
# BASE READY STANCES (Oriang Barefoot Yard-Game Poise & Shared Target)
# ---------------------------------------------------------------------------
def eval_oriang_ready(u=0.0):
    """Graceful barefoot probinsya yard-game guardian poise (Oriang proportions: pelZ=0.521, shZ=0.713)."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.024 + 0.008 * b,
        pelvis_pitch=-4.0, pelvis_roll=1.5, pelvis_yaw=6.0,
        spine_pitch=-3.0, spine_roll=-1.5, spine_yaw=-6.0,
        head_pitch=6.0, head_roll=-2.5, head_yaw=2.0,
        clav_lift_l=5.0, clav_lift_r=5.0,
        clav_fwd_l=2.0, clav_fwd_r=2.0,
        foot_l_xy=( 0.125, -0.055), foot_r_xy=(-0.125,  0.050),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-12.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
        knee_r_bias=Vector((-0.15, -0.38, -0.10)),
        hand_l_tgt=Vector(( 0.235, -0.125, 0.555 + 0.008 * b)),
        hand_r_tgt=Vector((-0.235, -0.125, 0.555 + 0.008 * b)),
        elbow_l_off=Vector(( 0.22, 0.20, -0.14)),
        elbow_r_off=Vector((-0.22, 0.20, -0.14)),
        hand_aim_l=Vector(( 0.14, -0.70, -0.68)),
        hand_aim_r=Vector((-0.14, -0.70, -0.68)),
        palm_l=Vector((-0.85, -0.25, -0.20)),
        palm_r=Vector(( 0.85, -0.25, -0.20)),
        hand_curl_l=0.28, hand_curl_r=0.28,
        hand_spread_l=0.38, hand_spread_r=0.38,
        grip_l='grace', grip_r='grace',
        bag_out_deg=4.0, bag_back_deg=2.0,
        skirt_billow=4.5 + 1.0 * b, skirt_swish_yaw=1.5 * b,
        skirt_wave_phase=w, skirt_wave_amp=1.5,
    )


def eval_shared_ready(u=0.0):
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.028 + 0.008 * b,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=6.0,
        spine_pitch=-4.0, spine_roll=0.0, spine_yaw=-6.0,
        head_pitch=8.0, head_roll=-2.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        foot_l_xy=( 0.125, -0.065), foot_r_xy=(-0.125,  0.055),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=8.0, foot_r_yaw=-12.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.15, -0.38, -0.10)),
        knee_r_bias=Vector((-0.15, -0.38, -0.10)),
        hand_l_tgt=Vector(( 0.21, -0.12, 0.50 + 0.008 * b)),
        hand_r_tgt=Vector((-0.21, -0.10, 0.50 + 0.008 * b)),
        elbow_l_off=Vector(( 0.20, 0.22, -0.14)),
        elbow_r_off=Vector((-0.20, 0.22, -0.14)),
        hand_aim_l=Vector(( 0.10, -0.65, -0.75)),
        hand_aim_r=Vector((-0.10, -0.65, -0.75)),
        palm_l=Vector((-0.85, -0.25, -0.20)),
        palm_r=Vector(( 0.85, -0.25, -0.20)),
        hand_curl_l=0.42, hand_curl_r=0.42,
    )


# ===========================================================================
# SKILL 1 — JACKSTONE (Equip, HoldLoop, Cast)
# Graceful probinsya jackstone scoop, playful juggle poise & wide scatter sweep!
# ===========================================================================
def eval_s1_hold_loop(u):
    """
    2. AN_C05_Oriang_Jackstone_HoldLoop (1..36, seamless 0.000000m loop!):
    Authentic Filipino dyakston rhythmic single-bounce juggle poise — UpperBody Layer 1 safe!
    Snappy upward wrist-pop -> buoyant apex hang -> cushioned palm catch (true dyakston rhythm!)
    while left hand cups shimmering metallic star jacks cleanly outside left silhouette!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    s4 = math.sin(4.0 * w)
    # Asymmetric C-infinity periodic dyakston beat: brisk upward pop -> buoyant apex hang -> cushioned catch!
    toss = clamp(0.5 - 0.5 * c2 + 0.14 * s4, 0.0, 1.0)
    catch_dip = clamp(0.5 + 0.5 * c2 - 0.10 * s4, 0.0, 1.0)

    return dict(
        pelvis_dx=-0.006 + 0.008 * s1,
        pelvis_dy=0.005 * c1,
        pelvis_dz=-0.036 + 0.014 * (1.0 - catch_dip),
        pelvis_pitch=-5.5 + 1.8 * (1.0 - catch_dip),
        pelvis_roll=2.5 * s1,
        pelvis_yaw=-7.5 + 2.5 * s1,
        spine_pitch=-4.0 + 2.5 * toss,
        spine_roll=3.0 + 2.5 * s1,
        spine_yaw=-12.5 + 4.0 * s1,
        head_pitch=7.0 + 4.2 * toss,     # playful eye-track lifting cleanly with every ball bounce!
        head_roll=-7.0 + 4.5 * s1,       # mischievous clever Filipino yard-game head tilt!
        head_yaw=16.5 - 4.5 * s1,
        clav_lift_l=8.0 + 2.5 * toss,
        clav_lift_r=15.0 + 6.5 * toss,
        clav_fwd_l=8.0,
        clav_fwd_r=8.0 + 3.5 * s2,
        foot_l_xy=( 0.132, -0.080),
        foot_r_xy=(-0.132,  0.070),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-15.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
        knee_r_bias=Vector((-0.16, -0.38, -0.08)),
        # Left hand cupped lightly outward-left holding metallic silver/gold jacks clearly outside silhouette!
        hand_l_tgt=Vector(( 0.258 + 0.010 * s1, -0.195 - 0.010 * c1, 0.620 + 0.018 * (1.0 - catch_dip))),
        elbow_l_off=Vector(( 0.26,  0.14, -0.12)),
        hand_aim_l=Vector(( 0.22, -0.88,  0.34)),
        palm_l=Vector((-0.24, -0.20,  0.94)),    # cupped palm UP holding jacks!
        hand_curl_l=0.48, hand_spread_l=0.40, grip_l='cup',
        # Right hand outside right silhouette popping the red rubber ball in crisp dyakston rhythm!
        hand_r_tgt=Vector((-0.262 - 0.012 * s1, -0.184 - 0.014 * s2, 0.672 + 0.068 * toss)),
        elbow_r_off=Vector((-0.28,  0.14, -0.12)),
        hand_aim_r=Vector((-0.26, -0.88,  0.20 + 0.34 * toss)),
        palm_r=Vector(( 0.26, -0.18,  0.94)),    # nimble upward toss/catch palm!
        hand_curl_r=0.48 - 0.14 * toss, hand_spread_r=0.30 + 0.20 * toss, grip_r='pinch',
        blink_l=0.0, blink_r=0.0,
        bag_out_deg=5.0 + 2.2 * s1, bag_back_deg=2.5 * c2,
        skirt_billow=6.5 + 2.8 * toss,
        skirt_swish_yaw=4.8 * s1,
        skirt_wave_phase=w, skirt_wave_amp=2.6,
    )


def eval_s1_equip(u):
    """
    1. AN_C05_Oriang_Jackstone_Equip (1..18):
    Graceful scoop-up of colorful jacks from hip pouch & playful little upward ball toss!
    """
    ready = eval_oriang_ready(0.0)
    hold0 = eval_s1_hold_loop(0.0)

    if u < 0.36:
        t = smoothstep(u / 0.36)
        scoop = dict(
            pelvis_dx=-0.015, pelvis_dy=0.010, pelvis_dz=-0.072,
            pelvis_pitch=-11.0, pelvis_roll=5.0, pelvis_yaw=-14.0,
            spine_pitch=-10.0, spine_roll=5.0, spine_yaw=-18.0,
            head_pitch=-4.0, head_roll=8.0, head_yaw=-12.0,
            clav_lift_l=6.0, clav_lift_r=-2.0, clav_fwd_l=6.0, clav_fwd_r=-4.0,
            foot_l_xy=( 0.130, -0.075), foot_r_xy=(-0.130,  0.065),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=11.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
            knee_r_bias=Vector((-0.16, -0.38, -0.08)),
            hand_l_tgt=Vector(( 0.240, -0.175, 0.560)),
            elbow_l_off=Vector(( 0.24,  0.16, -0.12)),
            hand_aim_l=Vector(( 0.16, -0.88, -0.32)),
            palm_l=Vector((-0.30, -0.25,  0.92)),
            hand_curl_l=0.40, hand_spread_l=0.45, grip_l='cup',
            # Right hand scoops smoothly near woven pouch/hip
            hand_r_tgt=Vector((-0.205, -0.085, 0.485)),
            elbow_r_off=Vector((-0.26,  0.20, -0.06)),
            hand_aim_r=Vector((-0.10, -0.68, -0.72)),
            palm_r=Vector(( 0.72, -0.25,  0.65)),
            hand_curl_r=0.58, hand_spread_r=0.25, grip_r='cup',
            bag_out_deg=10.0, bag_back_deg=4.0,
            skirt_billow=8.0, skirt_swish_yaw=-7.0,
            skirt_wave_phase=0.6, skirt_wave_amp=3.0,
        )
        return blend_pose_dicts(ready, scoop, t)

    elif u < 0.72:
        tc = clamp((u - 0.36) / 0.36)
        t_over = ease_out_back(tc, s=1.25)
        scoop = eval_s1_equip(0.359)
        toss_hi = dict(
            pelvis_dx=-0.008, pelvis_dy=-0.008, pelvis_dz=-0.016,
            pelvis_pitch=-3.0, pelvis_roll=-4.0, pelvis_yaw=-8.0,
            spine_pitch=2.0, spine_roll=-3.0, spine_yaw=-14.0,
            head_pitch=16.0, head_roll=-10.0, head_yaw=18.0,
            clav_lift_l=10.0, clav_lift_r=26.0, clav_fwd_l=8.0, clav_fwd_r=10.0,
            foot_l_xy=( 0.132, -0.080), foot_r_xy=(-0.132,  0.070),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-15.0,
            knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
            knee_r_bias=Vector((-0.16, -0.38, -0.08)),
            hand_l_tgt=Vector(( 0.265, -0.200, 0.655)),
            elbow_l_off=Vector(( 0.26,  0.14, -0.10)),
            hand_aim_l=Vector(( 0.26, -0.88,  0.38)),
            palm_l=Vector((-0.24, -0.18,  0.95)),
            hand_curl_l=0.45, hand_spread_l=0.42, grip_l='cup',
            # Playful little upward ball toss clear outside right shoulder!
            hand_r_tgt=Vector((-0.265, -0.195, 0.800)),
            elbow_r_off=Vector((-0.28,  0.12, -0.08)),
            hand_aim_r=Vector((-0.28, -0.78,  0.56)),
            palm_r=Vector(( 0.28, -0.22,  0.93)),
            hand_curl_r=0.14, hand_spread_r=0.78, grip_r='open',
            blink_l=0.0, blink_r=0.30 * math.sin(tc * math.pi),
            bag_out_deg=8.0, bag_back_deg=-4.0,
            skirt_billow=11.0, skirt_swish_yaw=7.5,
            skirt_wave_phase=1.8, skirt_wave_amp=3.5,
        )
        res = blend_pose_dicts(scoop, toss_hi, tc)
        res["hand_r_tgt"] = Vector((
            res["hand_r_tgt"].x,
            res["hand_r_tgt"].y,
            lerp(scoop["hand_r_tgt"].z, toss_hi["hand_r_tgt"].z, clamp(t_over, 0.0, 1.06)),
        ))
        return res

    else:
        t = smoothstep((u - 0.72) / 0.28)
        toss_hi = eval_s1_equip(0.719)
        return blend_pose_dicts(toss_hi, hold0, t)


def eval_s1_cast(u):
    """
    3. AN_C05_Oriang_Jackstone_Cast (1..26):
    Authentic Filipino dyakston toss-and-sweep scatter!
      f1..6   : Springy low yard-game squat coil — left hand pops lightly up (ball-toss beat!) while
                right hand coils low across front-left gathering the metallic star jacks!
      f6..16  : Crisp 1-motion Filipino pavement sweep-scatter arc: dips low across front-center ->
                snaps wide-open RIGHT-FRONT-HIGH wrist-fan releasing the jacks cleanly outside silhouette!
      f16..26 : Buoyant springy rebound & graceful settle onto flat bare feet!
    """
    hold0 = eval_s1_hold_loop(0.0)
    ready = eval_oriang_ready(0.0)

    if u < 0.24:
        t = smoothstep(u / 0.24)
        coil = dict(
            pelvis_dx=0.024, pelvis_dy=0.022, pelvis_dz=-0.106,
            pelvis_pitch=-17.5, pelvis_roll=-7.5, pelvis_yaw=26.0,
            spine_pitch=-15.5, spine_roll=-8.0, spine_yaw=34.0,
            head_pitch=19.0, head_roll=8.5, head_yaw=-40.0,
            clav_lift_l=18.0, clav_lift_r=6.0, clav_fwd_l=-8.0, clav_fwd_r=20.0,
            foot_l_xy=( 0.148, -0.108), foot_r_xy=(-0.148,  0.095),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=14.0, foot_r_yaw=-20.0,
            knee_l_bias=Vector(( 0.19, -0.41, -0.04)),
            knee_r_bias=Vector((-0.19, -0.39, -0.04)),
            # Left hand lifts lightly upward (dyakston ball-toss beat!) clearing room for low right sweep!
            hand_l_tgt=Vector(( 0.270, -0.040, 0.665)),
            elbow_l_off=Vector(( 0.29,  0.16, -0.10)),
            hand_aim_l=Vector(( 0.66, -0.32,  0.68)),
            palm_l=Vector((-0.30, -0.32,  0.90)),
            hand_curl_l=0.14, hand_spread_l=0.80, grip_l='grace',
            # Right arm coils LOW across front-left cupping star jacks for authentic pavement sweep!
            hand_r_tgt=Vector(( 0.040, -0.250, 0.460)),
            elbow_r_off=Vector((-0.24, -0.06, -0.12)),
            hand_aim_r=Vector(( 0.48, -0.82, -0.32)),
            palm_r=Vector(( 0.35, -0.25,  0.90)),
            hand_curl_r=0.64, hand_spread_r=0.32, grip_r='cup',
            bag_out_deg=11.5, bag_back_deg=7.5,
            skirt_billow=12.0, skirt_swish_yaw=-10.5,
            skirt_wave_phase=0.8, skirt_wave_amp=3.8,
            skirt_wind_xy=(-4.5, 4.0),
        )
        return blend_pose_dicts(hold0, coil, t)

    elif u < 0.66:
        # CRISP LOW-TO-HIGH FILIPINO DYAKSTON SWEEP-SCATTER WRIST-FAN -> FINISHES WIDE OUTSIDE RIGHT SHOULDER!
        s = (u - 0.24) / 0.42
        se = ease_out_cubic(s)
        coil = eval_s1_cast(0.239)

        # Sweeping underhand polar arc: front-left (+30 deg) -> low pavement center -> WIDE OPEN FRONT-RIGHT (-78 deg)!
        ang = lerp(deg(30.0), deg(-78.0), se)
        rad = 0.280 + 0.052 * math.sin(s * math.pi)
        hx = -0.02 + rad * math.sin(ang)
        hy = -0.04 - rad * math.cos(ang)
        # Authentic low dyakston pavement scoop dip through s=0.22 -> buoyant open wrist-fan release!
        hz = lerp(0.460, 0.735, smoothstep(clamp((s - 0.12) / 0.88))) - 0.058 * math.sin(clamp(s * 1.50) * math.pi)
        aim_fan = Vector((math.sin(ang) * 0.86, -math.cos(ang) * 0.86, -0.14 + 0.62 * se)).normalized()
        palm_fan = Vector((0.30, -0.25, 0.92)).normalized()

        sweep_end = dict(
            pelvis_dx=-0.026, pelvis_dy=-0.038, pelvis_dz=-0.054 + 0.024 * math.sin(s * math.pi),
            pelvis_pitch=-11.0, pelvis_roll=9.5, pelvis_yaw=-28.0,
            spine_pitch=-4.5, spine_roll=11.5, spine_yaw=-38.0,
            head_pitch=14.5, head_roll=-9.5, head_yaw=44.0,
            clav_lift_l=24.0, clav_lift_r=27.0, clav_fwd_l=12.0, clav_fwd_r=-16.0,
            foot_l_xy=( 0.160, -0.152), foot_r_xy=(-0.155,  0.112),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=16.0, foot_r_yaw=-24.0,
            knee_l_bias=Vector(( 0.20, -0.44, -0.04)),
            knee_r_bias=Vector((-0.18, -0.38, -0.06)),
            # LEFT ARM BALANCES GRACEFULLY WIDE-HIGH-LEFT (unmistakable twin-wing TPS silhouette!)
            hand_l_tgt=Vector(( 0.298, -0.095, 0.760)),
            elbow_l_off=Vector(( 0.30,  0.14, -0.14)),
            hand_aim_l=Vector(( 0.82, -0.28,  0.50)),
            palm_l=Vector((-0.30, -0.78, -0.54)),
            hand_curl_l=0.05, hand_spread_l=0.95, grip_l='open',
            # RIGHT ARM SWEPT WIDE OUT-RIGHT FANNING JACKS CLEARLY OUTSIDE SILHOUETTE!
            hand_r_tgt=Vector((hx, hy, hz)),
            elbow_r_off=Vector((-0.28,  0.12, -0.14)),
            hand_aim_r=aim_fan,
            palm_r=palm_fan,
            hand_curl_r=0.04 if s > 0.22 else 0.58,
            hand_spread_r=0.98 if s > 0.22 else 0.32,
            grip_r='open' if s > 0.22 else 'cup',
            bag_out_deg=14.0, bag_back_deg=-5.0,
            # Lush trailing skirt swish & outward flare!
            skirt_billow=18.5 + 4.5 * math.sin(s * math.pi),
            skirt_swish_yaw=14.5 * math.sin(clamp(s * 1.1) * math.pi),
            skirt_wave_phase=0.8 + s * 4.5, skirt_wave_amp=5.0,
            skirt_wind_xy=(6.0, 5.0),
        )
        res = blend_pose_dicts(coil, sweep_end, ease_out_cubic(min(1.0, s * 1.40)))
        res["hand_r_tgt"] = Vector((hx, hy, hz))
        res["hand_aim_r"] = aim_fan
        res["palm_r"] = palm_fan
        res["grip_r"] = 'open' if s > 0.22 else 'cup'
        res["hand_curl_r"] = 0.04 if s > 0.22 else 0.58
        res["hand_spread_r"] = 0.98 if s > 0.22 else 0.32
        return res

    else:
        t = smoothstep((u - 0.66) / 0.34)
        end_sw = eval_s1_cast(0.659)
        res = blend_pose_dicts(end_sw, ready, t)
        # Springy barefoot knee rebound (keeps soles flat at Z=0.000m!)
        res["pelvis_dz"] = min(-0.022, res["pelvis_dz"] + 0.015 * math.sin(t * math.pi))
        res["skirt_swish_yaw"] = lerp(8.5, 0.0, t) - 5.0 * math.sin(t * math.pi)
        return res


# ===========================================================================
# SKILL 2 — KADANG-KADANG (Equip, HoldLoop, ClapCast)
# Mischievous rhythmic halved coconut-shell (bao) "TOK-TOK!" claps!
# ===========================================================================
def eval_s2_hold_loop(u):
    """
    5. AN_C05_Oriang_Kadang_HoldLoop (1..36, seamless 0.000000m loop!):
    Authentic Filipino Kadang-Kadang sa Bao alternating stilt-step mimic sway ("TOK... TOK!" tease)!
    UpperBody Layer 1 movement-aware (modest pelvis angles, lively alternating dual-bao rhythm)!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    # Two lively rhythmic anticipation clop-tease beats per loop + alternating left-right bao stilt rock!
    tease = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=0.011 * s1,
        pelvis_dy=0.005 * c1,
        pelvis_dz=-0.036 + 0.015 * c2,
        pelvis_pitch=-6.0 + 2.0 * c2,
        pelvis_roll=3.8 * s1,
        pelvis_yaw=5.5 * s1,
        spine_pitch=-5.0 + 2.4 * c2,
        spine_roll=4.5 * s1,
        spine_yaw=7.5 * s1,
        head_pitch=9.0 - 2.2 * c2,
        head_roll=-8.5 * s1,          # cheeky alternating Kadang-Kadang stilt-cadence head bob!
        head_yaw=-9.5 * s1,
        clav_lift_l=14.0 + 3.5 * tease + 4.0 * s1,
        clav_lift_r=14.0 + 3.5 * tease - 4.0 * s1,
        clav_fwd_l=12.0 + 5.5 * tease,
        clav_fwd_r=12.0 + 5.5 * tease,
        foot_l_xy=( 0.138, -0.075),
        foot_r_xy=(-0.138,  0.070),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.17, -0.38, -0.08)),
        knee_r_bias=Vector((-0.17, -0.38, -0.08)),
        # BOTH hands holding halved coconut shells (bao) mimicking alternating left-right stilt steps!
        hand_l_tgt=Vector(( 0.235 - 0.052 * tease, -0.212 - 0.018 * tease, 0.700 + 0.032 * s1 + 0.012 * s2)),
        elbow_l_off=Vector(( 0.29,  0.12, -0.12)),
        hand_aim_l=Vector((-0.24 - 0.18 * tease, -0.86,  0.42 + 0.10 * s1)),
        palm_l=Vector((-0.94, -0.22, -0.18)),   # hollow coconut rim facing inward!
        hand_curl_l=0.60, hand_spread_l=0.40, grip_l='cup',
        hand_r_tgt=Vector((-0.235 + 0.052 * tease, -0.212 - 0.018 * tease, 0.700 - 0.032 * s1 + 0.012 * s2)),
        elbow_r_off=Vector((-0.29,  0.12, -0.12)),
        hand_aim_r=Vector(( 0.24 + 0.18 * tease, -0.86,  0.42 - 0.10 * s1)),
        palm_r=Vector(( 0.94, -0.22, -0.18)),   # hollow coconut rim facing inward!
        hand_curl_r=0.60, hand_spread_r=0.40, grip_r='cup',
        blink_l=0.0, blink_r=0.0,
        bag_out_deg=5.5 + 2.4 * s1, bag_back_deg=3.0 * c2,
        skirt_billow=7.0 + 3.2 * tease,
        skirt_swish_yaw=6.0 * s1,
        skirt_wave_phase=w, skirt_wave_amp=3.2,
    )


def eval_s2_equip(u):
    """4. AN_C05_Oriang_Kadang_Equip (1..18): Lifts two halved coconut shells (bao) up eagerly in both hands!"""
    ready = eval_oriang_ready(0.0)
    hold0 = eval_s2_hold_loop(0.0)

    if u < 0.34:
        t = smoothstep(u / 0.34)
        dip = dict(
            pelvis_dx=0.0, pelvis_dy=0.012, pelvis_dz=-0.072,
            pelvis_pitch=-11.0, pelvis_roll=0.0, pelvis_yaw=0.0,
            spine_pitch=-9.0, spine_roll=0.0, spine_yaw=0.0,
            head_pitch=8.0, head_roll=-4.0, head_yaw=0.0,
            clav_lift_l=2.0, clav_lift_r=2.0, clav_fwd_l=4.0, clav_fwd_r=4.0,
            foot_l_xy=( 0.135, -0.070), foot_r_xy=(-0.135,  0.065),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.17, -0.38, -0.08)),
            knee_r_bias=Vector((-0.17, -0.38, -0.08)),
            hand_l_tgt=Vector(( 0.255, -0.085, 0.510)),
            elbow_l_off=Vector(( 0.26,  0.18, -0.10)),
            hand_aim_l=Vector(( 0.10, -0.78, -0.60)),
            palm_l=Vector((-0.94, -0.15,  0.22)),
            hand_curl_l=0.60, hand_spread_l=0.40, grip_l='cup',
            hand_r_tgt=Vector((-0.255, -0.085, 0.510)),
            elbow_r_off=Vector((-0.26,  0.18, -0.10)),
            hand_aim_r=Vector((-0.10, -0.78, -0.60)),
            palm_r=Vector(( 0.94, -0.15,  0.22)),
            hand_curl_r=0.60, hand_spread_r=0.40, grip_r='cup',
            bag_out_deg=8.0, bag_back_deg=4.0,
            skirt_billow=9.0, skirt_swish_yaw=0.0,
            skirt_wave_phase=0.5, skirt_wave_amp=2.5,
        )
        return blend_pose_dicts(ready, dip, t)

    elif u < 0.72:
        tc = clamp((u - 0.34) / 0.38)
        t_over = ease_out_back(tc, s=1.25)
        dip = eval_s2_equip(0.339)
        hoist = dict(
            pelvis_dx=0.0, pelvis_dy=-0.010, pelvis_dz=-0.016,
            pelvis_pitch=-2.0, pelvis_roll=-3.0, pelvis_yaw=-4.0,
            spine_pitch=4.0, spine_roll=-3.0, spine_yaw=-4.0,
            head_pitch=14.0, head_roll=-9.0, head_yaw=6.0,
            clav_lift_l=24.0, clav_lift_r=24.0, clav_fwd_l=10.0, clav_fwd_r=10.0,
            foot_l_xy=( 0.138, -0.075), foot_r_xy=(-0.138,  0.070),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_yaw=12.0, foot_r_yaw=-14.0,
            knee_l_bias=Vector(( 0.17, -0.38, -0.08)),
            knee_r_bias=Vector((-0.17, -0.38, -0.08)),
            hand_l_tgt=Vector(( 0.255, -0.210, 0.785)),
            elbow_l_off=Vector(( 0.29,  0.10, -0.10)),
            hand_aim_l=Vector((-0.22, -0.82,  0.52)),
            palm_l=Vector((-0.94, -0.20, -0.18)),
            hand_curl_l=0.60, hand_spread_l=0.40, grip_l='cup',
            hand_r_tgt=Vector((-0.255, -0.210, 0.785)),
            elbow_r_off=Vector((-0.29,  0.10, -0.10)),
            hand_aim_r=Vector(( 0.22, -0.82,  0.52)),
            palm_r=Vector(( 0.94, -0.20, -0.18)),
            hand_curl_r=0.60, hand_spread_r=0.40, grip_r='cup',
            bag_out_deg=8.0, bag_back_deg=-4.0,
            skirt_billow=11.0, skirt_swish_yaw=-5.0,
            skirt_wave_phase=1.8, skirt_wave_amp=3.5,
        )
        res = blend_pose_dicts(dip, hoist, tc)
        z_pop = lerp(dip["hand_l_tgt"].z, hoist["hand_l_tgt"].z, clamp(t_over, 0.0, 1.06))
        res["hand_l_tgt"] = Vector((res["hand_l_tgt"].x, res["hand_l_tgt"].y, z_pop))
        res["hand_r_tgt"] = Vector((res["hand_r_tgt"].x, res["hand_r_tgt"].y, z_pop))
        return res

    else:
        t = smoothstep((u - 0.72) / 0.28)
        hoist = eval_s2_equip(0.719)
        return blend_pose_dicts(hoist, hold0, t)


def eval_s2_clap_cast(u):
    """
    6. AN_C05_Oriang_Kadang_ClapCast (1..26):
    Crisp playful double "TOK-TOK!" coconut-shell clap out in front -> sweeping throw-point sending clop echo downrange!
      f1..4   : Lively wide anticipation open
      f4..7   : FIRST "TOK!" CLAP (both bao rims kissing cleanly at X=0 in front of chest!)
      f7..10  : Quick bouncy open rebound
      f10..13 : SECOND BIGGER "TOK!!" CLAP (PEAK PANEL 2 FRONT-3/4 SHOT at f11..12!)
      f13..20 : Sweeping throw-point sending the resonant clop echo downrange (huge TPS silhouette!)
      f20..26 : Buoyant settle back onto flat bare feet!
    """
    hold0 = eval_s2_hold_loop(0.0)
    ready = eval_oriang_ready(0.0)

    open_pose = dict(
        pelvis_dx=0.0, pelvis_dy=0.015, pelvis_dz=-0.050,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=-4.0,
        spine_pitch=4.0, spine_roll=0.0, spine_yaw=-4.0,
        head_pitch=10.0, head_roll=-6.0, head_yaw=6.0,
        clav_lift_l=18.0, clav_lift_r=18.0, clav_fwd_l=-8.0, clav_fwd_r=-8.0,
        foot_l_xy=( 0.145, -0.095), foot_r_xy=(-0.145,  0.085),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
        knee_r_bias=Vector((-0.18, -0.38, -0.06)),
        hand_l_tgt=Vector(( 0.275, -0.175, 0.715)),
        elbow_l_off=Vector(( 0.30,  0.14, -0.10)),
        hand_aim_l=Vector((-0.18, -0.88,  0.42)),
        palm_l=Vector((-0.96, -0.18, -0.12)),
        hand_curl_l=0.60, hand_spread_l=0.40, grip_l='cup',
        hand_r_tgt=Vector((-0.275, -0.175, 0.715)),
        elbow_r_off=Vector((-0.30,  0.14, -0.10)),
        hand_aim_r=Vector(( 0.18, -0.88,  0.42)),
        palm_r=Vector(( 0.96, -0.18, -0.12)),
        hand_curl_r=0.60, hand_spread_r=0.40, grip_r='cup',
        bag_out_deg=10.0, bag_back_deg=4.0,
        skirt_billow=11.0, skirt_swish_yaw=6.0,
        skirt_wave_phase=0.6, skirt_wave_amp=3.5,
    )

    # Clap #1 ("TOK!"): crisp stilt-cadence left-leaning clap (f6..7)!
    clap1 = dict(
        pelvis_dx=0.012, pelvis_dy=-0.026, pelvis_dz=-0.072,
        pelvis_pitch=-11.5, pelvis_roll=-5.5, pelvis_yaw=8.0,
        spine_pitch=-10.5, spine_roll=-5.5, spine_yaw=10.0,
        head_pitch=14.0, head_roll=9.5, head_yaw=-12.0,
        clav_lift_l=15.0, clav_lift_r=17.0, clav_fwd_l=24.0, clav_fwd_r=24.0,
        foot_l_xy=( 0.145, -0.072), foot_r_xy=(-0.145,  0.068),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        knee_l_bias=Vector(( 0.18, -0.40, -0.06)),
        knee_r_bias=Vector((-0.18, -0.38, -0.06)),
        hand_l_tgt=Vector(( 0.080, -0.260, 0.672)),
        elbow_l_off=Vector(( 0.30,  0.04, -0.10)),
        hand_aim_l=Vector(( 0.00, -0.92,  0.38)),
        palm_l=Vector((-0.99, -0.06, -0.08)),
        hand_curl_l=0.62, hand_spread_l=0.38, grip_l='cup',
        hand_r_tgt=Vector((-0.056, -0.260, 0.672)),
        elbow_r_off=Vector((-0.30,  0.04, -0.10)),
        hand_aim_r=Vector(( 0.00, -0.92,  0.38)),
        palm_r=Vector(( 0.99, -0.06, -0.08)),
        hand_curl_r=0.62, hand_spread_r=0.38, grip_r='cup',
        bag_out_deg=9.0, bag_back_deg=-4.0,
        skirt_billow=13.5, skirt_swish_yaw=-8.0,
        skirt_wave_phase=1.6, skirt_wave_amp=4.2,
    )

    rebound_open = dict(open_pose)
    rebound_open["pelvis_dz"] = -0.032
    rebound_open["pelvis_yaw"] = -9.0
    rebound_open["spine_yaw"] = -11.0
    rebound_open["head_roll"] = -11.0
    rebound_open["hand_l_tgt"] = Vector(( 0.252, -0.205, 0.750))
    rebound_open["hand_r_tgt"] = Vector((-0.252, -0.205, 0.750))
    rebound_open["skirt_billow"] = 14.5
    rebound_open["skirt_swish_yaw"] = 9.0

    # Clap #2 ("TOK!!" PEAK): Contrasting punchy forward-right rhythmic clap cleanly BELOW Oriang's beaming face!
    clap2 = dict(clap1)
    clap2["pelvis_dx"] = -0.010
    clap2["pelvis_dy"] = -0.040
    clap2["pelvis_dz"] = -0.072
    clap2["pelvis_pitch"] = -10.5
    clap2["pelvis_roll"] = 6.0
    clap2["pelvis_yaw"] = -8.0
    clap2["spine_pitch"] = -8.5
    clap2["spine_roll"] = 6.0
    clap2["spine_yaw"] = -10.0
    clap2["head_pitch"] = 14.5
    clap2["head_roll"] = -11.0
    clap2["head_yaw"] = 12.0
    clap2["clav_lift_l"] = 17.0
    clap2["clav_lift_r"] = 15.0
    clap2["clav_fwd_l"] = 27.0
    clap2["clav_fwd_r"] = 27.0
    # Hands exactly 0.126m apart -> the two halved coconut rims kiss crisply below chin with rhythmic offset!
    clap2["hand_l_tgt"] = Vector(( 0.056, -0.292, 0.638))
    clap2["hand_r_tgt"] = Vector((-0.070, -0.292, 0.638))
    clap2["elbow_l_off"] = Vector(( 0.30,  0.03, -0.10))
    clap2["elbow_r_off"] = Vector((-0.30,  0.03, -0.10))
    clap2["skirt_billow"] = 17.5
    clap2["skirt_swish_yaw"] = -11.0
    clap2["skirt_wave_phase"] = 3.0
    clap2["skirt_wave_amp"] = 5.2

    # Sweeping throw-point sending the resonant clop echo downrange!
    echo_send = dict(
        pelvis_dx=0.018, pelvis_dy=-0.055, pelvis_dz=-0.064,
        pelvis_pitch=-12.0, pelvis_roll=-8.0, pelvis_yaw=22.0,
        spine_pitch=-8.0, spine_roll=-8.0, spine_yaw=34.0,
        head_pitch=16.0, head_roll=8.0, head_yaw=-38.0,
        clav_lift_l=24.0, clav_lift_r=26.0, clav_fwd_l=-16.0, clav_fwd_r=24.0,
        foot_l_xy=( 0.160, -0.155), foot_r_xy=(-0.150,  0.110),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=16.0, foot_r_yaw=-20.0,
        knee_l_bias=Vector(( 0.20, -0.44, -0.04)),
        knee_r_bias=Vector((-0.18, -0.38, -0.06)),
        # Left hand sweeps gracefully wide-outward holding left bao
        hand_l_tgt=Vector(( 0.300, -0.045, 0.735)),
        elbow_l_off=Vector(( 0.30,  0.16, -0.12)),
        hand_aim_l=Vector(( 0.80, -0.20,  0.56)),
        palm_l=Vector((-0.40, -0.84, -0.36)),
        hand_curl_l=0.60, hand_spread_l=0.40, grip_l='cup',
        # Right hand drives crisply forward-downrange directing the sonic clop echo!
        hand_r_tgt=Vector((-0.175, -0.340, 0.745)),
        elbow_r_off=Vector((-0.28, -0.02, -0.10)),
        hand_aim_r=Vector((-0.14, -0.96,  0.22)),
        palm_r=Vector(( 0.30, -0.88, -0.36)),
        hand_curl_r=0.58, hand_spread_r=0.42, grip_r='cup',
        bag_out_deg=13.0, bag_back_deg=-6.0,
        skirt_billow=16.5, skirt_swish_yaw=-13.0,
        skirt_wave_phase=4.4, skirt_wave_amp=5.0,
        skirt_wind_xy=(-5.0, 5.0),
    )

    if u < 0.13:
        return blend_pose_dicts(hold0, open_pose, smoothstep(u / 0.13))
    elif u < 0.22:
        return blend_pose_dicts(open_pose, clap1, ease_in_cubic((u - 0.13) / 0.09))
    elif u < 0.27:
        # Crisp 2-frame "TOK!" #1 contact hold (f6..7)!
        return clap1
    elif u < 0.36:
        return blend_pose_dicts(clap1, rebound_open, ease_out_cubic((u - 0.27) / 0.09))
    elif u < 0.43:
        return blend_pose_dicts(rebound_open, clap2, ease_in_cubic((u - 0.36) / 0.07))
    elif u < 0.50:
        # Crisp 2-frame "TOK!!" #2 peak contact hold (f12..13, Panel 2 hero frame)!
        return clap2
    elif u < 0.76:
        return blend_pose_dicts(clap2, echo_send, ease_out_cubic((u - 0.50) / 0.26))
    else:
        t = smoothstep((u - 0.76) / 0.24)
        res = blend_pose_dicts(echo_send, ready, t)
        res["pelvis_dz"] = min(-0.022, res["pelvis_dz"] + 0.012 * math.sin(t * math.pi))
        return res


# ===========================================================================
# SKILL 3 / ULT — LANGIT-LUPA (Start, ChannelLoop, Finish)
# Graceful Earth (Lupa) touch -> Serene radiant Heaven (Langit) uplift -> Blessing!
# ===========================================================================
def eval_s3_channel_loop(u):
    """
    8. AN_C05_Oriang_LangitLupa_ChannelLoop (1..36, seamless 0.000000m loop!):
    Serene radiant Langit (heaven) uplift — both arms rising gracefully skyward with floating
    wrist poise as her layered skirt billows softly in warm golden air!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s_ov = math.sin(w - 0.65)   # dreamy lyrical wrist overlap lag!
    c_ov = math.cos(w - 0.65)

    return dict(
        pelvis_dx=0.008 * s1,
        pelvis_dy=-0.006 * c1,
        pelvis_dz=-0.024 + 0.010 * s1,    # light serene breathing lift (keeps soles grounded & knees soft < 175 deg!)
        pelvis_pitch=3.5 + 1.8 * s1,
        pelvis_roll=2.0 * c1,
        pelvis_yaw=4.0 * s1,
        spine_pitch=10.5 + 3.0 * s1,      # luminous open heart lifted toward Langit!
        spine_roll=3.0 * c1,
        spine_yaw=-4.0 * s1,
        head_pitch=15.0 + 3.5 * s_ov,     # serene loving skyward gaze!
        head_roll=-5.0 + 3.5 * c1,
        head_yaw=4.0 * s1,
        clav_lift_l=28.0 + 4.5 * s1,
        clav_lift_r=28.0 + 4.5 * s1,
        clav_fwd_l=6.0 + 3.0 * c1,
        clav_fwd_r=6.0 - 3.0 * c1,
        foot_l_xy=( 0.132, -0.068),
        foot_r_xy=(-0.132,  0.060),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=12.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
        knee_r_bias=Vector((-0.16, -0.38, -0.08)),
        # BOTH arms raised wide & gracefully skyward with lyrical Filipino kumintang soft wrist-circle float!
        hand_l_tgt=Vector(( 0.308 + 0.024 * s1, -0.138 - 0.022 * c1, 0.878 + 0.038 * s_ov)),
        elbow_l_off=Vector(( 0.31,  0.08, -0.16)),
        hand_aim_l=Vector(( 0.44 + 0.14 * c_ov, -0.34 + 0.10 * s_ov,  0.83 + 0.08 * s_ov)),
        palm_l=Vector((-0.44 + 0.12 * s_ov, -0.22 + 0.10 * c_ov,  0.87)),     # soft upward-receiving kumintang palms!
        hand_curl_l=0.14, hand_spread_l=0.62, grip_l='grace',
        hand_r_tgt=Vector((-0.308 + 0.024 * s1, -0.138 + 0.022 * c1, 0.888 + 0.038 * math.sin(w - 0.35))),
        elbow_r_off=Vector((-0.31,  0.08, -0.16)),
        hand_aim_r=Vector((-0.44 + 0.14 * c_ov, -0.34 - 0.10 * s_ov,  0.83 + 0.08 * s_ov)),
        palm_r=Vector(( 0.44 - 0.12 * s_ov, -0.22 - 0.10 * c_ov,  0.87)),
        hand_curl_r=0.14, hand_spread_r=0.62, grip_r='grace',
        blink_l=0.0, blink_r=0.0,
        bag_out_deg=7.5 + 2.5 * s1, bag_back_deg=-3.0 * c1,
        # SIGNATURE LAYERED SKIRT BILLOW — continuous dreamy golden updraft!
        skirt_billow=18.0 + 4.5 * s1,
        skirt_swish_yaw=6.0 * c1,
        skirt_wave_phase=w, skirt_wave_amp=5.0,
    )


def eval_s3_start(u):
    """
    7. AN_C05_Oriang_LangitLupa_Start (1..18):
    Graceful low Lupa (earth) bend with palms hovering gently near the ground -> rises seamlessly into Langit!
    """
    ready = eval_oriang_ready(0.0)
    chan0 = eval_s3_channel_loop(0.0)

    lupa_low = dict(
        pelvis_dx=0.0, pelvis_dy=0.020, pelvis_dz=-0.194,
        pelvis_pitch=-23.5, pelvis_roll=0.0, pelvis_yaw=4.0,
        spine_pitch=-25.0, spine_roll=0.0, spine_yaw=-4.0,
        head_pitch=15.0, head_roll=-4.5, head_yaw=2.0,
        clav_lift_l=-4.0, clav_lift_r=-4.0, clav_fwd_l=16.0, clav_fwd_r=16.0,
        foot_l_xy=( 0.142, -0.095), foot_r_xy=(-0.142,  0.080),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.22, -0.42,  0.02)),
        knee_r_bias=Vector((-0.22, -0.40,  0.02)),
        # Palms hovering gently low near the earth (Lupa!) clear of bent knees & skirt!
        hand_l_tgt=Vector(( 0.225, -0.260, 0.265)),
        elbow_l_off=Vector(( 0.28,  0.08,  0.06)),
        hand_aim_l=Vector(( 0.16, -0.88, -0.44)),
        palm_l=Vector((-0.10, -0.18, -0.98)),     # palms facing softly DOWN toward earth!
        hand_curl_l=0.14, hand_spread_l=0.65, grip_l='grace',
        hand_r_tgt=Vector((-0.225, -0.260, 0.265)),
        elbow_r_off=Vector((-0.28,  0.08,  0.06)),
        hand_aim_r=Vector((-0.16, -0.88, -0.44)),
        palm_r=Vector(( 0.10, -0.18, -0.98)),
        hand_curl_r=0.14, hand_spread_r=0.65, grip_r='grace',
        blink_l=0.20, blink_r=0.20,
        bag_out_deg=11.0, bag_back_deg=6.0,
        skirt_billow=18.0, skirt_swish_yaw=0.0,
        skirt_wave_phase=0.5, skirt_wave_amp=3.5,
    )

    if u < 0.44:
        return blend_pose_dicts(ready, lupa_low, smoothstep(u / 0.44))
    elif u < 0.56:
        # Tender reverent pause touching earth energy ("Lupa...")
        return lupa_low
    else:
        # Serene upward unfurl ("...Langit!") smoothly matching ChannelLoop frame 1!
        s = (u - 0.56) / 0.44
        res = blend_pose_dicts(lupa_low, chan0, smoothstep(s))
        # Wide lyrical outward arc as arms rise from earth to heaven!
        arc = math.sin(s * math.pi)
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector(( 0.045 * arc, -0.025 * arc, 0.0))
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.045 * arc, -0.025 * arc, 0.0))
        return res


def eval_s3_finish(u):
    """
    9. AN_C05_Oriang_LangitLupa_Finish (1..24):
    Warm clasped-hands blessing & graceful settle back onto flat bare feet!
    (PEAK PANEL 4 BLESSING POSE at f11..13!)
    """
    chan0 = eval_s3_channel_loop(0.0)
    ready = eval_oriang_ready(0.0)

    blessing = dict(
        pelvis_dx=0.0, pelvis_dy=-0.008, pelvis_dz=-0.044,
        pelvis_pitch=-6.0, pelvis_roll=0.0, pelvis_yaw=4.0,
        spine_pitch=-8.0, spine_roll=-2.0, spine_yaw=-4.0,
        head_pitch=-11.0, head_roll=-6.5, head_yaw=2.0,  # warm tender blessing bow!
        clav_lift_l=8.0, clav_lift_r=8.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
        foot_l_xy=( 0.130, -0.042), foot_r_xy=(-0.130,  0.042),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=11.0, foot_r_yaw=-13.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.16, -0.38, -0.08)),
        knee_r_bias=Vector((-0.16, -0.38, -0.08)),
        # WARM CLASPED-HANDS BLESSING CLEANLY AT HEART LEVEL (unobstructed beaming face + clear elbows!)
        hand_l_tgt=Vector(( 0.028, -0.242, 0.610)),
        elbow_l_off=Vector(( 0.26,  0.06, -0.18)),
        hand_aim_l=Vector((-0.05, -0.50,  0.86)),
        palm_l=Vector((-0.98, -0.14, -0.10)),
        hand_curl_l=0.06, hand_spread_l=0.08, grip_l='bless',
        hand_r_tgt=Vector((-0.028, -0.242, 0.610)),
        elbow_r_off=Vector((-0.26,  0.06, -0.18)),
        hand_aim_r=Vector(( 0.05, -0.50,  0.86)),
        palm_r=Vector(( 0.98, -0.14, -0.10)),
        hand_curl_r=0.06, hand_spread_r=0.08, grip_r='bless',
        blink_l=0.35, blink_r=0.35,      # peaceful warm half-closed blessing smile!
        bag_out_deg=5.0, bag_back_deg=2.0,
        skirt_billow=13.0, skirt_swish_yaw=-3.0,
        skirt_wave_phase=2.0, skirt_wave_amp=3.0,
    )

    if u < 0.42:
        s = u / 0.42
        res = blend_pose_dicts(chan0, blessing, smoothstep(s))
        # Soft graceful wide-inward sweep as hands descend from Langit to heart!
        arc = math.sin(s * math.pi)
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector(( 0.075 * arc, -0.035 * arc, 0.030 * arc))
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.075 * arc, -0.035 * arc, 0.030 * arc))
        return res
    elif u < 0.64:
        # Serene readable blessing hold (peak f11..15!)
        s = (u - 0.42) / 0.22
        b_hold = dict(blessing)
        b_hold["pelvis_dz"] = -0.044 - 0.006 * math.sin(s * math.pi)
        b_hold["head_pitch"] = -11.0 - 3.0 * math.sin(s * math.pi)
        b_hold["skirt_billow"] = lerp(10.5, 7.5, s)
        return b_hold
    else:
        s = (u - 0.64) / 0.36
        res = blend_pose_dicts(blessing, ready, smoothstep(s))
        # Tender graceful unfold outward before relaxing to ready poise!
        arc = math.sin(s * math.pi)
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector(( 0.055 * arc, -0.030 * arc, 0.020 * arc))
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.055 * arc, -0.030 * arc, 0.020 * arc))
        return res


# ===========================================================================
# SHARED TARGET CLIPS (81 Canonical Bones — Proportion-Adaptive for ALL 12 Kids!)
# Exposed directly for Unity multi-character native exporter!
# ===========================================================================
def eval_shared_jackstone_slow(u):
    """
    10. AN_Shared_Target_Jackstone_OuchSlow (1..28, seamless 0.000000m loop!):
    Playful careful tiptoeing "ouch-stepping-on-jacks!" slow hobble walk on C03_Inggo
    (and ALL 12 Youngstars via proportional=True!):
      - Alternating quick tender foot lifts ("OUCH! sharp jack!") while supporting foot stays
        firmly grounded flat on the floor (Z=0.000m at EVERY single frame!)
      - Wide teetering balance arms with bent elbows & splayed fingers!
      - Hunched cautious peek down at the spiky jacks beneath his feet!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)

    # Smooth half-wave tender foot lifts (left lifts on u in [0..0.5], right lifts on u in [0.5..1.0])
    # Exact 0 at u=0, 0.5, 1.0 with C1 smoothness -> 0.000000m loop seam!
    lift_l = max(0.0, s1) ** 1.35
    lift_r = max(0.0, -s1) ** 1.35
    either_lift = lift_l + lift_r

    # Weight shifts cleanly over the planted supporting foot (right when left lifts, left when right lifts!)
    shift_x = -0.042 * s1
    # Supporting foot stays cleanly beneath the knee (upright shin -> 0mm sole dip!); lifted foot probes gingerly forward!
    fl_y = -0.060 - 0.042 * lift_l + 0.018 * lift_r
    fr_y = -0.060 - 0.042 * lift_r + 0.018 * lift_l

    return dict(
        proportional=True,
        pelvis_dx=shift_x,
        pelvis_dy=0.018,
        pelvis_dz=-0.048 - 0.012 * (1.0 - either_lift) + 0.014 * either_lift,
        pelvis_pitch=-14.0 - 4.0 * either_lift,
        pelvis_roll=-9.5 * s1,
        pelvis_yaw=10.0 * s1,
        spine_pitch=-16.0 - 5.0 * either_lift,
        spine_roll=-11.0 * s1,
        spine_yaw=-14.0 * s1,
        head_pitch=-18.0 - 6.0 * either_lift,  # peering anxiously DOWN at the sharp jacks!
        head_roll=14.0 * s1,
        head_yaw=16.0 * s1,
        clav_lift_l=22.0 + 8.0 * s1,
        clav_lift_r=22.0 - 8.0 * s1,
        clav_fwd_l=-4.0,
        clav_fwd_r=-4.0,
        # Supporting foot ALWAYS flat at Z=0.000m; lifted foot yanks HIGH & tenderly UP away from sharp jacks!
        foot_l_xy=( 0.130 + 0.025 * lift_l, fl_y),
        foot_r_xy=(-0.130 - 0.025 * lift_r, fr_y),
        foot_l_z=0.178 * (lift_l ** 0.68),
        foot_r_z=0.178 * (lift_r ** 0.68),
        foot_l_pitch=8.0 * (lift_l ** 1.35),
        foot_r_pitch=8.0 * (lift_r ** 1.35),
        foot_l_yaw=10.0 + 10.0 * lift_l,
        foot_r_yaw=-10.0 - 10.0 * lift_r,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.44, -0.02 + 0.26 * lift_l)),
        knee_r_bias=Vector((-0.18, -0.44, -0.02 + 0.26 * lift_r)),
        # WIDE TEETERING TIGHTROPE BALANCE ARMS (clean horizontal palms down-outward, lively bent elbows!)
        hand_l_tgt=Vector(( 0.285 + 0.020 * lift_l, -0.120 - 0.030 * s1, 0.640 + 0.070 * s1 + 0.018 * c2)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.22)),
        hand_aim_l=Vector(( 0.80, -0.38,  0.18 + 0.18 * s1)),
        palm_l=Vector((-0.14, -0.25, -0.95)),
        hand_curl_l=0.06, hand_spread_l=0.96, grip_l='open',
        hand_r_tgt=Vector((-0.285 - 0.020 * lift_r, -0.120 + 0.030 * s1, 0.640 - 0.070 * s1 + 0.018 * c2)),
        elbow_r_off=Vector((-0.28,  0.14, -0.22)),
        hand_aim_r=Vector((-0.80, -0.38,  0.18 - 0.18 * s1)),
        palm_r=Vector(( 0.14, -0.25, -0.95)),
        hand_curl_r=0.06, hand_spread_r=0.96, grip_r='open',
        # Playful wincing squint right as each foot jerks off a sharp jack!
        blink_l=0.40 * either_lift,
        blink_r=0.40 * either_lift,
        skirt_billow=10.0 + 4.0 * either_lift,
        skirt_swish_yaw=8.0 * s1,
        skirt_wave_phase=w, skirt_wave_amp=3.5,
    )


def eval_shared_langitlupa_revive(u):
    """
    11. AN_Shared_Target_LangitLupa_LiftRevive (1..44):
    Fallen teammate on C03_Inggo (and ALL 12 Youngstars via proportional=True + air_lift_z!)
    levitates gracefully +0.50 m off the earth (Lupa -> Langit) with arms opening serenely
    in radiant golden air, then gently touches down onto flat grounded soles at 100% HP!
      f1..6   : Fallen exhausted Lupa kneel on ground (Z=0.000m)
      f6..19  : Serene luminous levitation rising 0.00m -> +0.50m into Langit air!
      f19..29 : Radiant mid-air +0.50m hover (PEAK PANEL 6 SHOT at f23..25: open arms, weightless bent legs!)
      f29..39 : Gentle golden descent touching down cleanly onto flat grounded soles (Z=0.000m)!
      f39..44 : Rejuvenated buoyant settle to 100% HP ready stance!
    """
    ready = eval_shared_ready(0.0)

    downed = dict(
        proportional=True,
        air_lift_z=0.0,
        pelvis_dx=0.0, pelvis_dy=0.015, pelvis_dz=-0.180,
        pelvis_pitch=-16.0, pelvis_roll=4.0, pelvis_yaw=6.0,
        spine_pitch=-24.0, spine_roll=4.0, spine_yaw=-4.0,
        head_pitch=-26.0, head_roll=-12.0, head_yaw=4.0,
        clav_lift_l=-6.0, clav_lift_r=-6.0, clav_fwd_l=14.0, clav_fwd_r=14.0,
        foot_l_xy=( 0.145, -0.165), foot_r_xy=(-0.105,  0.190),
        foot_l_z=0.0, foot_r_z=0.050,
        foot_l_pitch=0.0, foot_r_pitch=-44.0,
        foot_l_yaw=10.0, foot_r_yaw=-6.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.18, -0.42,  0.05)),
        knee_r_bias=Vector((-0.08, -0.34, -0.50)),
        hand_l_tgt=Vector(( 0.160, -0.220, 0.375)),
        elbow_l_off=Vector(( 0.24,  0.06, -0.06)),
        hand_aim_l=Vector((-0.15, -0.78, -0.60)),
        palm_l=Vector((-0.45, -0.30, -0.84)),
        hand_curl_l=0.45, hand_spread_l=0.25, grip_l='default',
        hand_r_tgt=Vector((-0.170, -0.180, 0.355)),
        elbow_r_off=Vector((-0.24,  0.10, -0.06)),
        hand_aim_r=Vector(( 0.10, -0.75, -0.65)),
        palm_r=Vector(( 0.45, -0.30, -0.84)),
        hand_curl_r=0.45, hand_spread_r=0.25, grip_r='default',
        blink_l=0.90, blink_r=0.90,
        skirt_billow=12.0, skirt_swish_yaw=0.0,
    )

    # Serene radiant +0.50m mid-air Langit hover pose (arms open gracefully, weightless bent floating legs!)
    def make_hover(drift_t):
        d = math.sin(drift_t * math.pi)
        return dict(
            proportional=True,
            air_lift_z=0.515 + 0.022 * d,
            pelvis_dx=0.0, pelvis_dy=0.015, pelvis_dz=-0.056,
            pelvis_pitch=10.0 + 2.0 * d, pelvis_roll=-3.0, pelvis_yaw=-4.0,
            spine_pitch=18.0 + 3.0 * d, spine_roll=-3.0, spine_yaw=4.0,
            head_pitch=20.0 + 3.0 * d, head_roll=-7.0, head_yaw=-4.0,
            clav_lift_l=20.0 + 3.0 * d, clav_lift_r=20.0 + 3.0 * d,
            clav_fwd_l=-10.0, clav_fwd_r=-10.0,
            # Weightless asymmetric floating legs (soft knees ~122..145 deg, toes pointed gracefully downward!)
            foot_l_xy=( 0.110,  0.070),
            foot_r_xy=(-0.100,  0.115),
            foot_l_z=0.020,
            foot_r_z=0.088,
            foot_l_pitch=-30.0,
            foot_r_pitch=-40.0,
            foot_l_yaw=8.0,
            foot_r_yaw=-10.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.14, -0.40, -0.06)),
            knee_r_bias=Vector((-0.14, -0.44,  0.04)),
            # Arms opening serenely wide & upward in radiant golden air (curved elbows, open upward palms!)
            hand_l_tgt=Vector(( 0.275, -0.065, 0.725 + 0.020 * d)),
            elbow_l_off=Vector(( 0.28,  0.14, -0.18)),
            hand_aim_l=Vector(( 0.72, -0.22,  0.66)),
            palm_l=Vector((-0.34, -0.45,  0.82)),
            hand_curl_l=0.08, hand_spread_l=0.88, grip_l='grace',
            hand_r_tgt=Vector((-0.275, -0.065, 0.735 + 0.020 * d)),
            elbow_r_off=Vector((-0.28,  0.14, -0.18)),
            hand_aim_r=Vector((-0.72, -0.22,  0.66)),
            palm_r=Vector(( 0.34, -0.45,  0.82)),
            hand_curl_r=0.08, hand_spread_r=0.88, grip_r='grace',
            blink_l=0.0, blink_r=0.0,
            skirt_billow=20.0 + 3.0 * d,
            skirt_swish_yaw=4.0 * d,
            skirt_wave_phase=drift_t * 3.14, skirt_wave_amp=4.5,
        )

    if u < 0.12:
        return downed

    elif u < 0.42:
        # Serene ascent: Lupa -> Langit (+0.50m!)
        s = (u - 0.12) / 0.30
        ts = smoothstep(s)
        hover0 = make_hover(0.0)
        res = blend_pose_dicts(downed, hover0, ts)
        # Keep right toes uncurling smoothly once feet clear the ground!
        res["ball_r_flat"] = s < 0.18
        # Gentle vertical ease so ascent feels buoyant & weightless!
        res["air_lift_z"] = 0.500 * ease_out_cubic(s)
        return res

    elif u < 0.66:
        # Radiant mid-air +0.50m hover (Peak Panel 6 at u~0.54 => f24!)
        s = (u - 0.42) / 0.24
        return make_hover(s)

    elif u < 0.88:
        # Gentle luminous descent touching down softly onto flat grounded soles (Z=0.000m!)
        s = (u - 0.66) / 0.22
        hover1 = make_hover(1.0)
        touchdown = dict(ready)
        touchdown["air_lift_z"] = 0.0
        touchdown["pelvis_dz"] = -0.078
        touchdown["pelvis_pitch"] = -10.0
        touchdown["spine_pitch"] = -6.0
        touchdown["head_pitch"] = 12.0
        touchdown["hand_l_tgt"] = Vector(( 0.245, -0.135, 0.525))
        touchdown["hand_r_tgt"] = Vector((-0.245, -0.135, 0.525))
        touchdown["hand_aim_l"] = Vector(( 0.28, -0.82, -0.50))
        touchdown["hand_aim_r"] = Vector((-0.28, -0.82, -0.50))
        touchdown["grip_l"] = 'grace'
        touchdown["grip_r"] = 'grace'
        res = blend_pose_dicts(hover1, touchdown, smoothstep(s))
        # Ensure feet level flat BEFORE sole touches ground (by s=0.80)!
        if s > 0.78:
            ft_t = smoothstep((s - 0.78) / 0.22)
            res["foot_l_pitch"] = lerp(res["foot_l_pitch"], 0.0, ft_t)
            res["foot_r_pitch"] = lerp(res["foot_r_pitch"], 0.0, ft_t)
            res["foot_l_z"] = lerp(res["foot_l_z"], 0.0, ft_t)
            res["foot_r_z"] = lerp(res["foot_r_z"], 0.0, ft_t)
        return res

    else:
        # Rejuvenated 100% HP spring back to grounded ready stance!
        s = (u - 0.88) / 0.12
        td = eval_shared_langitlupa_revive(0.879)
        return blend_pose_dicts(td, ready, smoothstep(s))


# ---------------------------------------------------------------------------
# Clip Registry (Exact 11 Clips: 9 Oriang Hero + 2 Shared Target)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
ORIANG_CLIPS = [
    ("AN_C05_Oriang_Jackstone_Equip",        18, eval_s1_equip,        False, True),
    ("AN_C05_Oriang_Jackstone_HoldLoop",     36, eval_s1_hold_loop,    True,  True),
    ("AN_C05_Oriang_Jackstone_Cast",         26, eval_s1_cast,         False, True),
    ("AN_C05_Oriang_Kadang_Equip",           18, eval_s2_equip,        False, True),
    ("AN_C05_Oriang_Kadang_HoldLoop",        36, eval_s2_hold_loop,    True,  True),
    ("AN_C05_Oriang_Kadang_ClapCast",        26, eval_s2_clap_cast,    False, True),
    ("AN_C05_Oriang_LangitLupa_Start",       18, eval_s3_start,        False, True),
    ("AN_C05_Oriang_LangitLupa_ChannelLoop", 36, eval_s3_channel_loop, True,  True),
    ("AN_C05_Oriang_LangitLupa_Finish",      24, eval_s3_finish,       False, True),
]

TARGET_CLIPS = [
    ("AN_Shared_Target_Jackstone_OuchSlow",    28, eval_shared_jackstone_slow,    True,  True),
    ("AN_Shared_Target_LangitLupa_LiftRevive", 44, eval_shared_langitlupa_revive, False, False),
]


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine
# ---------------------------------------------------------------------------
def bake_canonical_action(arm, mesh, action_name, n_frames, eval_fn, canonical_bones):
    """Bake animation onto armature with quaternion sign-continuity & ZERO .scale fcurves."""
    old = bpy.data.actions.get(action_name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(action_name)
    act.use_fake_user = True
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act

    sk = mesh.data.shape_keys if (mesh and mesh.data.shape_keys) else None
    sk_act = None
    if sk:
        sk_name = f"SK_{action_name}"
        old_sk = bpy.data.actions.get(sk_name)
        if old_sk:
            bpy.data.actions.remove(old_sk)
        sk_act = bpy.data.actions.new(sk_name)
        sk_act.use_fake_user = True
        if sk.animation_data is None:
            sk.animation_data_create()
        sk.animation_data.action = sk_act

    saved_loc, saved_rot = arm.location.copy(), arm.rotation_euler.copy()
    arm.location = Vector((0.0, 0.0, 0.0))
    arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()

    prev_quats = {}
    for idx in range(n_frames):
        f = idx + 1
        u = idx / float(max(1, n_frames - 1))
        params = eval_fn(u)
        apply_kid_pose(arm, mesh, **params)
        for bname in canonical_bones:
            pb = arm.pose.bones.get(bname)
            if pb is None:
                continue
            q = pb.rotation_quaternion.normalized()
            if bname in prev_quats and prev_quats[bname].dot(q) < 0.0:
                q = -q
            pb.rotation_quaternion = q
            prev_quats[bname] = q.copy()
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if bname == "pelvis":
                pb.keyframe_insert("location", frame=f)
        if sk:
            if "eyeBlinkLeft" in sk.key_blocks:
                sk.key_blocks["eyeBlinkLeft"].keyframe_insert("value", frame=f)
            if "eyeBlinkRight" in sk.key_blocks:
                sk.key_blocks["eyeBlinkRight"].keyframe_insert("value", frame=f)

    strip_scale_fcurves(act)
    set_bezier_handles(act)
    if sk_act:
        set_bezier_handles(sk_act)

    arm.location = saved_loc
    arm.rotation_euler = saved_rot
    bpy.context.view_layer.update()
    return act


def audit_action(arm, mesh, action_name, n_frames, is_loop, check_all_grounded, canonical_bones, eval_fn):
    act = bpy.data.actions[action_name]
    scale_fc = 0
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                for fc in bag.fcurves:
                    if fc.data_path.endswith(".scale"):
                        scale_fc += 1

    saved_loc = arm.location.copy()
    arm.location = Vector((0.0, 0.0, 0.0))
    arm.animation_data.action = act

    def snapshot_heads(frame):
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        return {bn: (arm.matrix_world @ arm.pose.bones[bn].head).copy() for bn in canonical_bones if bn in arm.pose.bones}

    seam_max = 0.0
    if is_loop:
        h1 = snapshot_heads(1)
        hN = snapshot_heads(n_frames)
        seam_max = max((h1[b] - hN[b]).length for b in h1)

    max_wrist_twist_deg = 0.0
    min_knee_bend_deg = 180.0
    max_knee_angle_deg = 0.0
    standing_min_z_err = 0.0
    worst_floor_pen = 0.0
    max_air_min_z = 0.0
    max_skirt_seg_deg = 0.0

    # Sample every 2nd frame + endpoints for thoroughness
    sample_frames = sorted(set([1, n_frames] + list(range(1, n_frames + 1, 2))))
    for f in sample_frames:
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()

        for hname in ("hand_l", "hand_r"):
            pb = arm.pose.bones[hname]
            q = pb.rotation_quaternion.normalized()
            tw_len = math.hypot(q.w, q.y)
            if tw_len > 1e-6:
                tw_ang = 2.0 * math.degrees(math.atan2(abs(q.y), abs(q.w)))
                max_wrist_twist_deg = max(max_wrist_twist_deg, tw_ang)

        for side in ('l', 'r'):
            p_th = arm.matrix_world @ arm.pose.bones[f"thigh_{side}"].head
            p_cf = arm.matrix_world @ arm.pose.bones[f"calf_{side}"].head
            p_ft = arm.matrix_world @ arm.pose.bones[f"foot_{side}"].head
            v1 = (p_th - p_cf).normalized()
            v2 = (p_ft - p_cf).normalized()
            ang = math.degrees(math.acos(clamp(v1.dot(v2), -1.0, 1.0)))
            min_knee_bend_deg = min(min_knee_bend_deg, ang)
            max_knee_angle_deg = max(max_knee_angle_deg, ang)

        # Check skirt segment rotations stay gentle & stretch-free
        for pb in arm.pose.bones:
            if pb.name.startswith("skirt_") and pb.name != "skirt_root":
                max_skirt_seg_deg = max(max_skirt_seg_deg, math.degrees(pb.rotation_quaternion.normalized().angle))

        u = (f - 1) / float(max(1, n_frames - 1))
        params = eval_fn(u)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        em = ev.to_mesh()
        min_z = min((mesh.matrix_world @ v.co).z for v in em.vertices)
        ev.to_mesh_clear()

        if min_z < worst_floor_pen:
            worst_floor_pen = min_z
        if min_z > max_air_min_z:
            max_air_min_z = min_z

        air_z = params.get("air_lift_z", 0.0)
        is_flat_stand = (
            air_z < 1e-4
            and (
                (params.get("foot_l_z", 0.0) == 0.0 and abs(params.get("foot_l_pitch", 0.0)) < 1.0)
                or (params.get("foot_r_z", 0.0) == 0.0 and abs(params.get("foot_r_pitch", 0.0)) < 1.0)
            )
        )
        if check_all_grounded or is_flat_stand:
            standing_min_z_err = max(standing_min_z_err, abs(min_z))

    arm.location = saved_loc
    bpy.context.view_layer.update()

    skirt_str = f" | skSeg={max_skirt_seg_deg:4.1f}d" if max_skirt_seg_deg > 0.0 else ""
    air_str   = f" | maxAirZ={max_air_min_z:+.3f}m" if max_air_min_z > 0.15 else ""
    print(
        f"  [QA] {action_name:42s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.5f}m | "
        f"wrTw={max_wrist_twist_deg:4.1f}d | knee=[{min_knee_bend_deg:5.1f},{max_knee_angle_deg:5.1f}]d | "
        f"sole={standing_min_z_err:.4f}m | minZ={worst_floor_pen:+.4f}m{skirt_str}{air_str}"
    )
    assert scale_fc == 0, f"FAIL: {action_name} has {scale_fc} .scale fcurves!"
    if is_loop:
        assert seam_max < 0.001, f"FAIL: {action_name} loop seam {seam_max:.6f}m >= 0.001m!"
    assert max_wrist_twist_deg <= 68.0, f"FAIL: {action_name} wrist twist {max_wrist_twist_deg:.1f}d > 68d!"
    assert standing_min_z_err <= 0.006, f"FAIL: {action_name} standing sole err {standing_min_z_err:.4f}m > 0.006m!"
    assert max_knee_angle_deg < 179.0, f"FAIL: {action_name} knee hyperextension {max_knee_angle_deg:.1f}d!"
    if max_skirt_seg_deg > 0.0:
        assert max_skirt_seg_deg <= 42.0, f"FAIL: {action_name} skirt segment angle {max_skirt_seg_deg:.1f}d > 42d!"
    return dict(
        action=action_name, frames=n_frames, scale_fcurves=scale_fc,
        seam_m=round(seam_max, 6), max_wrist_twist_deg=round(max_wrist_twist_deg, 1),
        min_knee_angle_deg=round(min_knee_bend_deg, 1), max_knee_angle_deg=round(max_knee_angle_deg, 1),
        standing_min_z_err=round(standing_min_z_err, 4), worst_floor_pen=round(worst_floor_pen, 4),
        max_skirt_seg_deg=round(max_skirt_seg_deg, 1), max_air_min_z=round(max_air_min_z, 3),
    )


# ---------------------------------------------------------------------------
# Stylized Showcase Props (Jackstones + Bouncy Ball, Halved Coconut Shells Bao, Langit Ring)
# Clean manifold bmesh props mounted in COL_Props_Oriang (zero rig edits!)
# ---------------------------------------------------------------------------
def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_exclusively(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_principled_mat(name, base_color, roughness=0.3, metallic=0.0, coat=0.0, emission_color=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission_color is not None and emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_single_jackstone_mesh(name, mat, radius=JACK_RADIUS):
    """Build a crisp stylized 6-pointed Filipino jackstone star (3 orthogonal tapered pins w/ ball tips)."""
    bm = bmesh.new()
    # Central smooth hub
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius * 0.30)
    # 6 radiating pins along +/-X, +/-Y, +/-Z with bulbous star tips
    dirs = [
        ( 1,  0,  0), (-1,  0,  0),
        ( 0,  1,  0), ( 0, -1,  0),
        ( 0,  0,  1), ( 0,  0, -1),
    ]
    for dx, dy, dz in dirs:
        d = Vector((dx, dy, dz))
        rot_q = Vector((0, 0, 1)).rotation_difference(d)
        mat_stem = Matrix.Translation(d * (radius * 0.50)) @ rot_q.to_matrix().to_4x4()
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=10,
            radius1=radius * 0.16, radius2=radius * 0.11, depth=radius * 0.78,
            matrix=mat_stem,
        )
        mat_tip = Matrix.Translation(d * (radius * 0.92))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius * 0.22, matrix=mat_tip)

    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def build_jackstone_showcase_props(col_props):
    """
    Build colorful Filipino Jackstone set:
      - 6 vibrant glossy jackstones + bouncy rubber ball for Oriang's cast arc (PROP_JackArc_Root)
      - 6 scattered floor jackstones for C03_Inggo's OuchSlow hobble (PROP_JackFloor_Root)
    """
    palette = [
        ("MAT_Jack_Red",     (0.96, 0.12, 0.18), (0.96, 0.16, 0.22)),
        ("MAT_Jack_Gold",    (1.00, 0.78, 0.08), (1.00, 0.80, 0.14)),
        ("MAT_Jack_Cyan",    (0.06, 0.78, 0.96), (0.10, 0.82, 0.98)),
        ("MAT_Jack_Magenta", (0.94, 0.14, 0.74), (0.94, 0.20, 0.78)),
        ("MAT_Jack_Lime",    (0.24, 0.88, 0.16), (0.28, 0.92, 0.20)),
        ("MAT_Jack_Violet",  (0.54, 0.22, 0.96), (0.58, 0.28, 0.98)),
    ]
    mats = [
        make_principled_mat(nm, col, roughness=0.14, metallic=0.15, coat=0.80, emission_color=em, emission_strength=0.38)
        for nm, col, em in palette
    ]
    mat_ball = make_principled_mat(
        "MAT_Jack_RubberBall", (0.98, 0.14, 0.42), roughness=0.18, coat=0.85,
        emission_color=(0.98, 0.20, 0.46), emission_strength=0.40,
    )

    # 1. Cast-arc cluster root (positioned cleanly flying out of Oriang's wide-right sweeping hand in Panel 1!)
    arc_root = bpy.data.objects.new("PROP_JackArc_Root", None)
    arc_root.empty_display_type = 'PLAIN_AXES'
    arc_root.empty_display_size = 0.05
    link_exclusively(arc_root, col_props)

    # Fanning scatter arc offsets bursting outward-right & forward from Oriang's wide open scatter hand!
    arc_offsets = [
        (-0.08, -0.09, -0.02, (25, 40, 15)),
        (-0.20, -0.17, -0.06, (60, 15, 45)),
        (-0.10, -0.24, -0.12, (15, 75, 30)),
        (-0.32, -0.26, -0.14, (45, 55, 80)),
        (-0.22, -0.35, -0.24, (80, 20, 10)),
        (-0.05, -0.34, -0.22, (35, 65, 50)),
    ]
    for i, (ox, oy, oz, rot_d) in enumerate(arc_offsets):
        me = build_single_jackstone_mesh(f"SM_Prop_JackArc_{i:02d}", mats[i % len(mats)], radius=JACK_RADIUS * 1.15)
        ob = bpy.data.objects.new(f"SM_Prop_JackArc_{i:02d}", me)
        ob.location = Vector((ox, oy, oz))
        ob.rotation_euler = Euler(tuple(deg(a) for a in rot_d), 'XYZ')
        link_exclusively(ob, col_props)
        ob.parent = arc_root

    # Bouncy rubber ball popping high beside the scatter arc!
    bm_b = bmesh.new()
    bmesh.ops.create_uvsphere(bm_b, u_segments=20, v_segments=14, radius=JACK_BALL_RADIUS * 1.15)
    for f in bm_b.faces:
        f.smooth = True
    me_b = bpy.data.meshes.new("SM_Prop_JackBall_Showcase")
    bm_b.to_mesh(me_b)
    bm_b.free()
    me_b.materials.append(mat_ball)
    ball_ob = bpy.data.objects.new("SM_Prop_JackBall_Showcase", me_b)
    ball_ob.location = Vector((-0.11, -0.15, 0.14))
    link_exclusively(ball_ob, col_props)
    ball_ob.parent = arc_root

    # 2. Floor scatter cluster under C03_Inggo for Panel 5 ("OuchSlow" stepping on jacks!)
    floor_root = bpy.data.objects.new("PROP_JackFloor_Root", None)
    floor_root.empty_display_type = 'PLAIN_AXES'
    floor_root.empty_display_size = 0.05
    floor_root.location = Vector((INGGO_STAGE_X, 0.0, 0.0))
    link_exclusively(floor_root, col_props)

    floor_offsets = [
        ( 0.14, -0.10, JACK_RADIUS * 0.92, (12, 18, 25)),   # Right underneath Inggo's yanked-up left foot!
        (-0.08, -0.22, JACK_RADIUS * 0.92, (42, 10, 60)),
        ( 0.27, -0.02, JACK_RADIUS * 0.92, (20, 35, 15)),
        (-0.24, -0.06, JACK_RADIUS * 0.92, (15, 50, 70)),
        ( 0.02, -0.17, JACK_RADIUS * 0.92, (55, 22, 30)),
        (-0.14,  0.10, JACK_RADIUS * 0.92, (30, 12, 48)),
        ( 0.21, -0.24, JACK_RADIUS * 0.92, (18, 44, 82)),
    ]
    for i, (ox, oy, oz, rot_d) in enumerate(floor_offsets):
        me = build_single_jackstone_mesh(f"SM_Prop_JackFloor_{i:02d}", mats[i % len(mats)], radius=JACK_RADIUS * 1.15)
        ob = bpy.data.objects.new(f"SM_Prop_JackFloor_{i:02d}", me)
        ob.location = Vector((ox, oy, oz))
        ob.rotation_euler = Euler(tuple(deg(a) for a in rot_d), 'XYZ')
        link_exclusively(ob, col_props)
        ob.parent = floor_root

    return arc_root, floor_root


def build_bao_coconut_shell(col_props, side='l'):
    """
    Build stylized Filipino halved coconut shell (bao) for Kadang-Kadang!
    Local origin (0,0,0) = outer back-dome center seated in Oriang's palm;
    Hollow open rim extends along +Z (pointing along palm normal toward the opposite shell!).
    """
    mat_outer = make_principled_mat("MAT_Bao_OuterShell", (0.28, 0.14, 0.06), roughness=0.68, coat=0.12)
    mat_inner = make_principled_mat("MAT_Bao_InnerRim",   (0.76, 0.56, 0.34), roughness=0.52, coat=0.08)

    bm = bmesh.new()
    seg = 24
    r = BAO_RADIUS
    d = BAO_DEPTH
    wt = BAO_WALL_THICK

    # Lathe hemispherical coconut shell (0 = dome back in palm, +d = crisp open rim facing opposite shell!)
    profile = []
    n_arc = 8
    # Outer dome from pole (z=0) to rim (z=d)
    for k in range(n_arc + 1):
        th = (k / float(n_arc)) * (math.pi * 0.5)
        rad = max(0.002, r * math.sin(th))
        z = d * (1.0 - math.cos(th))
        profile.append((rad, z, 0))
    # Crisp lighter-brown cut coconut rim bevel
    profile.append((r - wt * 0.35, d + 0.002, 1))
    profile.append((r - wt,        d - 0.001, 1))
    # Inner hollow cavity back down to inner pole
    for k in range(n_arc - 1, -1, -1):
        th = (k / float(n_arc)) * (math.pi * 0.5)
        rad = max(0.002, (r - wt) * math.sin(th))
        z = wt + (d - wt) * (1.0 - math.cos(th))
        profile.append((rad, z, 1))

    rings = []
    for rad, z, _ in profile:
        ring = []
        for i in range(seg):
            a = 2.0 * math.pi * i / seg
            # Tiny organic coconut asymmetry
            org = 1.0 + 0.03 * math.cos(2.0 * a) + 0.02 * math.sin(3.0 * a)
            ring.append(bm.verts.new((rad * org * math.cos(a), rad * org * math.sin(a), z)))
        rings.append(ring)

    for r_i in range(len(rings) - 1):
        mi = profile[r_i + 1][2]
        for i in range(seg):
            ni = (i + 1) % seg
            f = bm.faces.new((rings[r_i][i], rings[r_i][ni], rings[r_i + 1][ni], rings[r_i + 1][i]))
            f.material_index = mi
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tag = "L" if side == 'l' else "R"
    me = bpy.data.meshes.new(f"SM_Prop_Bao_{tag}_Showcase")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_outer)
    me.materials.append(mat_inner)

    bao_ob = bpy.data.objects.new(f"SM_Prop_Bao_{tag}_Showcase", me)
    pivot = bpy.data.objects.new(f"PROP_Bao_{tag}_Pivot", None)
    pivot.empty_display_type = 'PLAIN_AXES'
    pivot.empty_display_size = 0.05
    link_exclusively(pivot, col_props)
    link_exclusively(bao_ob, col_props)
    bao_ob.parent = pivot
    return pivot, bao_ob


def build_langit_glow_ring(col_props):
    """Subtle golden radiant ground halo ring for Langit-Lupa uplift showcase panels."""
    mat_gold = make_principled_mat(
        "MAT_Langit_HaloGold", (1.00, 0.84, 0.30), roughness=0.25,
        emission_color=(1.00, 0.82, 0.28), emission_strength=2.2,
    )
    bm = bmesh.new()
    seg = 48
    r_in, r_out, z = 0.36, 0.42, 0.005
    v_in, v_out = [], []
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        v_in.append(bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), z)))
        v_out.append(bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), z)))
    for i in range(seg):
        ni = (i + 1) % seg
        f = bm.faces.new((v_in[i], v_out[i], v_out[ni], v_in[ni]))
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Showcase_LangitRing")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_gold)
    ob = bpy.data.objects.new("SM_Showcase_LangitRing", me)
    ob.location = Vector((INGGO_STAGE_X, 0.0, 0.0))
    link_exclusively(ob, col_props)
    return ob


def place_bao_in_hand(pivot, arm, side='l'):
    """Seat halved coconut shell dome cleanly in Oriang's palm with open hollow rim pointing along palm normal!"""
    pb = arm.pose.bones[f"hand_{side}"]
    hm = arm.matrix_world @ pb.matrix
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()

    rest_h = pb.bone.matrix_local.to_3x3().normalized()
    rest_palm_w = Vector((-1.0, 0.0, 0.0)) if side == 'l' else Vector((1.0, 0.0, 0.0))
    palm_loc = rest_h.inverted() @ rest_palm_w
    palm_loc.y = 0.0
    palm_loc.normalize()
    palm_w = (hm.to_3x3() @ palm_loc).normalized()

    # Shell +Z (open rim direction) points along palm_w; +Y along hand_y
    b_z = palm_w
    b_x = hand_y.cross(b_z)
    if b_x.length < 1e-4:
        b_x = Vector((0.0, 0.0, 1.0))
    b_x.normalize()
    b_y = b_z.cross(b_x).normalized()

    grip_pos = hand_origin + hand_y * PALM_GRIP_OFFSET + palm_w * 0.014
    pivot.matrix_world = Matrix.Translation(grip_pos) @ Matrix((b_x, b_y, b_z)).transposed().to_4x4()


def place_jackarc_at_hand(arc_root, arm):
    """Anchor scattered colorful jackstone fan emerging cleanly from Oriang's right hand!"""
    pb = arm.pose.bones["hand_r"]
    hm = arm.matrix_world @ pb.matrix
    hand_origin = hm.translation
    hand_y = hm.to_3x3().col[1].normalized()
    arc_root.location = hand_origin + hand_y * (PALM_GRIP_OFFSET + 0.02)
    arc_root.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')


def set_hierarchy_visible(root_obj, visible):
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


def append_inggo(col_inggo):
    want = {
        "C03_Inggo_Armature", "C03_Inggo_LOD0",
        "SM_WaistRope_C03_Inggo_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0",
    }
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(INGGO_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_inggo)
        o.hide_viewport = False
        o.hide_render = False
    i_arm = bpy.data.objects["C03_Inggo_Armature"]
    i_mesh = bpy.data.objects["C03_Inggo_LOD0"]
    i_arm.location = Vector((INGGO_STAGE_X, 0.0, 0.0))
    i_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    print(f"[STAGE] Appended witness target {i_arm.name} ({len(i_arm.data.bones)} bones) at X={INGGO_STAGE_X:.2f}m")
    return i_arm, i_mesh


def setup_studio_stage_and_lighting():
    col_stage = get_or_create_collection("COL_Stage_Lighting")

    old_floor = bpy.data.objects.get("SM_Showcase_Floor")
    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)
    me = bpy.data.meshes.new("SM_Showcase_Floor")
    s = 8.0
    me.from_pydata([(-s, -s, 0.0), (s, -s, 0.0), (s, s, 0.0), (-s, s, 0.0)], [], [(0, 1, 2, 3)])
    me.update()
    floor = bpy.data.objects.new("SM_Showcase_Floor", me)
    link_exclusively(floor, col_stage)

    mat_f = bpy.data.materials.new("MAT_Showcase_Concrete")
    nt = mat_f.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 32.0
    checker.inputs["Color1"].default_value = (0.37, 0.39, 0.42, 1.0)
    checker.inputs["Color2"].default_value = (0.31, 0.33, 0.36, 1.0)
    nt.links.new(tex_coord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    floor.data.materials.append(mat_f)

    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("WLD_KALYEAH_Barangay")
        bpy.context.scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.46, 0.70, 0.94, 1.0)
    wbg.inputs["Strength"].default_value = 0.88
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    def add_light(name, ltype, energy, color, loc, rot_deg, size=2.0):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == 'AREA':
            ld.size = size
        elif ltype == 'SUN':
            ld.angle = deg(3.5)
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = Euler(tuple(deg(a) for a in rot_deg), 'XYZ')
        link_exclusively(lo, col_stage)
        return lo

    add_light("LGT_Sun_Key",  'SUN',  3.4, (1.00, 0.95, 0.86), ( 2.0, -3.0, 5.0), ( 48.0,  18.0, -28.0))
    add_light("LGT_Fill_Sky", 'AREA', 95.0, (0.78, 0.90, 1.00), (-3.0, -2.5, 2.2), ( 68.0,   0.0, -52.0), size=3.5)
    add_light("LGT_Rim_Back", 'AREA', 85.0, (1.00, 0.92, 0.78), ( 0.8,  3.2, 2.4), (-62.0,   0.0,   8.0), size=2.8)

    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.view_settings.exposure = 0.08


def cross_check_shortest_rig():
    """Verify BOTH shared target clips natively on shortest rig (C04_Jopay, useLg=0.357m) for 12-kid portability!"""
    print("\n--- Cross-Checking Shared Target Portability on Shortest Rig (C04_Jopay) ---")
    bpy.ops.wm.open_mainfile(filepath=JOPAY_BLEND)
    j_arm = bpy.data.objects["C04_Jopay_Armature"]
    j_mesh = bpy.data.objects["C04_Jopay_LOD0"]
    j_bones = sorted(b.name for b in j_arm.data.bones)
    reports = []
    for t_name, t_frames, t_fn, t_loop, t_grounded in TARGET_CLIPS:
        tmp_name = f"_QA_SHORT_{t_name}"
        bake_canonical_action(j_arm, j_mesh, tmp_name, t_frames, t_fn, j_bones)
        reports.append(audit_action(j_arm, j_mesh, tmp_name, t_frames, t_loop, t_grounded, j_bones, t_fn))
    return reports


def run():
    print("\n=========================================================================")
    print("  C05_ORIANG (DEFENDER — JACKSTONE / KADANG / LANGIT-LUPA) 11-CLIP SUITE")
    print("=========================================================================")

    # Cross-check shortest rig first so main open stays cleanly on Oriang showcase!
    cross_check_shortest_rig()

    bpy.ops.wm.open_mainfile(filepath=ORIANG_BLEND)
    bpy.context.scene.render.fps = FPS

    oriang_arm = bpy.data.objects["C05_Oriang_Armature"]
    oriang_mesh = bpy.data.objects["C05_Oriang_LOD0"]
    oriang_bones = sorted(b.name for b in oriang_arm.data.bones)
    print(f"\n[RIG] C05_Oriang_Armature loaded: {len(oriang_bones)} bones (81 canonical + 3 bag + 25 skirt)")
    assert len(oriang_bones) == 109, f"Expected 109 bones on C05_Oriang_Armature, got {len(oriang_bones)}"

    # Remove slingshot objects cleanly from Oriang skill showcase (leaving canonical armature untouched!)
    for rm_name in ("SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2", "ARM_Prop_Slingshot", "SOCKET_Slingshot_L"):
        ob = bpy.data.objects.get(rm_name)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Hide LOD1/LOD2 character copies from showcase viewport clutter
    for lod_name in ("C05_Oriang_LOD1", "C05_Oriang_LOD2", "SM_WaistRope_C05_Oriang_LOD1", "SM_WaistRope_C05_Oriang_LOD2", "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2"):
        ob = bpy.data.objects.get(lod_name)
        if ob:
            ob.hide_viewport = True
            ob.hide_render = True

    col_props = get_or_create_collection("COL_Props_Oriang")
    col_inggo = get_or_create_collection("COL_Target_C03_Inggo")

    jack_arc, jack_floor = build_jackstone_showcase_props(col_props)
    bao_l_piv, _ = build_bao_coconut_shell(col_props, side='l')
    bao_r_piv, _ = build_bao_coconut_shell(col_props, side='r')
    langit_ring = build_langit_glow_ring(col_props)

    inggo_arm, inggo_mesh = append_inggo(col_inggo)
    inggo_bones = sorted(b.name for b in inggo_arm.data.bones)
    assert len(inggo_bones) == 81, f"Expected 81 canonical bones on C03_Inggo, got {len(inggo_bones)}"
    setup_studio_stage_and_lighting()

    print("\n--- Baking & Auditing 9 C05_Oriang Skill Clips (109 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in ORIANG_CLIPS:
        bake_canonical_action(oriang_arm, oriang_mesh, name, n_frames, fn, oriang_bones)
        qa_reports.append(audit_action(oriang_arm, oriang_mesh, name, n_frames, is_loop, grounded, oriang_bones, fn))

    print("\n--- Baking & Auditing 2 Shared Target Clips on C03_Inggo_Armature (81 canonical bones) ---")
    for t_name, t_frames, t_fn, t_loop, t_grounded in TARGET_CLIPS:
        bake_canonical_action(inggo_arm, inggo_mesh, t_name, t_frames, t_fn, inggo_bones)
        qa_reports.append(audit_action(inggo_arm, inggo_mesh, t_name, t_frames, t_loop, t_grounded, inggo_bones, t_fn))

    # Also cross-check BOTH shared target clips directly on Oriang's tallest legs (useLg=0.465m)!
    print("\n--- Cross-Checking Shared Target Portability on Tallest-Leg Rig (C05_Oriang) ---")
    for t_name, t_frames, t_fn, t_loop, t_grounded in TARGET_CLIPS:
        tmp_name = f"_QA_TALL_{t_name}"
        bake_canonical_action(oriang_arm, oriang_mesh, tmp_name, t_frames, t_fn, oriang_bones)
        audit_action(oriang_arm, oriang_mesh, tmp_name, t_frames, t_loop, t_grounded, oriang_bones, t_fn)
        bpy.data.actions.remove(bpy.data.actions[tmp_name])
        sk_tmp = bpy.data.actions.get(f"SK_{tmp_name}")
        if sk_tmp:
            bpy.data.actions.remove(sk_tmp)

    # Leave showcase blend posed cleanly at Jackstone_HoldLoop frame 1 & Target Jackstone_OuchSlow frame 7!
    oriang_arm.animation_data.action = bpy.data.actions["AN_C05_Oriang_Jackstone_HoldLoop"]
    inggo_arm.animation_data.action = bpy.data.actions["AN_Shared_Target_Jackstone_OuchSlow"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 36
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()

    place_jackarc_at_hand(jack_arc, oriang_arm)
    place_bao_in_hand(bao_l_piv, oriang_arm, side='l')
    place_bao_in_hand(bao_r_piv, oriang_arm, side='r')
    set_hierarchy_visible(jack_arc, True)
    set_hierarchy_visible(jack_floor, True)
    set_hierarchy_visible(bao_l_piv, False)
    set_hierarchy_visible(bao_r_piv, False)
    set_hierarchy_visible(langit_ring, False)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 11 clips (0 .scale fcurves, ALL QA PASSED)!")
    return {"blend": OUT_BLEND, "clips": len(qa_reports), "qa": qa_reports}


if __name__ == "__main__":
    run()
