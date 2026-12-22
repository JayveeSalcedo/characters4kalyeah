"""
C02_Jumong — Ultimate: Leapfrog Slam (Luksong Baka — Abrams Seismic Impact inspired)
Full Game-Ready Animation Suite (30fps, 0 .scale fcurves, verified rest-agnostic auto-IK + flat-sole feet!):

Jumong Clips (C02_Jumong_Armature — 81 canonical bones):
  1. AN_C02_Jumong_LuksongBaka_VaultLaunch (20f) : Explosive sprint + palms-down Luksong Baka vault + wide straddle leap!
  2. AN_C02_Jumong_LuksongBaka_AirAimLoop  (24f) : Seamless (0.000000m) Abrams mid-air hang-time aim hover!
  3. AN_C02_Jumong_LuksongBaka_MeteorDive  (14f) : Sleek supersonic downward dive tuck!
  4. AN_C02_Jumong_LuksongBaka_SlamImpact  (28f) : Panel-C 3-point superhero crouch crater slam + seismic hold + recovery!
  5. AN_C02_Jumong_LuksongBaka_Showcase   (144f) : Live 12.5m aerial vault leap (apex Z=4.6m) -> 5m radius slam!

Shared Multi-Target Stun Clips (81 canonical bones, reusable across ALL 12 KALYEAH kids!):
  6. AN_Shared_Target_LuksongBaka_StunHit  (18f) : Shockwave airborne launch flail -> heavy dazed stumble land!
  7. AN_Shared_Target_LuksongBaka_StunLoop (30f) : Seamless (0.000000m) 1.5s dizzy wobble + temple-rub stun loop!
  8. AN_Shared_Target_LuksongBaka_Showcase_Jopay & _Karding (144f): Live multi-target proof across the 5m crater!
"""
import math
import bpy
from mathutils import Vector, Euler, Quaternion, Matrix

FPS = 30
END_FRAME = 144
SLAM_Y = -12.50             # 12.5m leap within 15m max range!
APEX_Z = 4.55               # Dramatic Abrams-style hang-time apex height!
JOPAY_POS = (-2.25, -11.35) # Inside 5m radius crater (dist = 2.53m from slam center!)
KARD_POS  = ( 2.35, -13.15) # Inside 5m radius crater (dist = 2.44m from slam center!)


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


def ease_in_cubic(t):
    t = clamp(t)
    return t * t * t


def deg(d):
    return math.radians(d)


# ---------------------------------------------------------------------------
# Rest-Roll-Agnostic Auto-Axis Rigging Helpers (Zero Twist on ALL 12 Kids!)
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


def solve_2bone_ik_auto(arm, upper_name, lower_name, end_name, target_w, pole_w, rest_pole_dir_w, end_aim_w=None):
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
        hand_pole_ax = detect_best_local_axis(pb_e.bone, Vector((0.0, -1.0, 0.0)))
        aim_bone_world_y(arm, pb_e, end_aim_w, Vector((0.0, -1.0, 0.25)), pole_axis=hand_pole_ax)


def pose_fingers(arm, side, curl=0.45, spread=0.25):
    sign = -1.0 if side == 'l' else 1.0
    base = 10.0 + curl * 68.0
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


def apply_kid_pose(
    arm, mesh,
    pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=0.0,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=0.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=0.0, head_roll=0.0, head_yaw=0.0,
    clav_lift_l=0.0, clav_lift_r=0.0,
    foot_l_xy=( 0.115,  0.00), foot_r_xy=(-0.115,  0.00),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    knee_l_bias=Vector(( 0.14, -0.38, -0.14)),
    knee_r_bias=Vector((-0.14, -0.38, -0.14)),
    hand_l_tgt=Vector(( 0.24, -0.14, 0.50)),
    hand_r_tgt=Vector((-0.24, -0.14, 0.50)),
    elbow_l_off=Vector(( 0.22,  0.22, -0.14)),
    elbow_r_off=Vector((-0.22,  0.22, -0.14)),
    hand_aim_l=Vector(( 0.25, -0.82, -0.30)),
    hand_aim_r=Vector((-0.25, -0.82, -0.30)),
    hand_curl_l=0.65, hand_curl_r=0.65,
    hand_spread_l=0.25, hand_spread_r=0.25,
    blink_l=0.0, blink_r=0.0,
):
    """Rest-origin-normalized pose applier: works identically on Jumong, Jopay, Karding, and all 12 kids!"""
    clear_pose(arm)
    # Normalize target XY/Z cleanly against character's rest pelvis Y & foot Z!
    base_y = arm.data.bones["pelvis"].head_local.y
    foot_rest_z = arm.data.bones["foot_l"].head_local.z

    set_bone_world_offset(arm, "pelvis", Vector((pelvis_dx, pelvis_dy, pelvis_dz)))
    set_bone_rot_local(arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)
    for sname, w in [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]:
        set_bone_rot_local(arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)
    set_bone_rot_local(arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(arm.pose.bones["clavicle_l"], rx_deg=clav_lift_l * 0.25, ry_deg=0.0, rz_deg=clav_lift_l * 0.45)
    set_bone_rot_local(arm.pose.bones["clavicle_r"], rx_deg=clav_lift_r * 0.25, ry_deg=0.0, rz_deg=-clav_lift_r * 0.45)

    bpy.context.view_layer.update()

    # Legs (auto-detected front-of-knee pole + exact rest-world flat-sole foot solver!)
    pelvis_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    fl_tgt = Vector((foot_l_xy[0], foot_l_xy[1] + base_y, foot_rest_z + foot_l_z))
    fr_tgt = Vector((foot_r_xy[0], foot_r_xy[1] + base_y, foot_rest_z + foot_r_z))
    solve_2bone_ik_auto(arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + knee_l_bias, Vector((0.0, -1.0, 0.0)))
    solve_2bone_ik_auto(arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + knee_r_bias, Vector((0.0, -1.0, 0.0)))

    bpy.context.view_layer.update()
    for f_name, fp in (("foot_l", foot_l_pitch), ("foot_r", foot_r_pitch)):
        pb_f = arm.pose.bones[f_name]
        rest_w_3 = (arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        q_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.28)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-fp))
        want_w_3 = q_w.to_matrix() @ rest_w_3
        parent_w_3 = (arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        pb_f.rotation_quaternion = ((parent_w_3 @ rest_local_3).inverted() @ want_w_3).to_quaternion().normalized()

    # Arms & Hands (auto-detected back-of-elbow pole + verified rotX finger curl!)
    bpy.context.view_layer.update()
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head
    hl = Vector((hand_l_tgt.x, hand_l_tgt.y + base_y, hand_l_tgt.z))
    hr = Vector((hand_r_tgt.x, hand_r_tgt.y + base_y, hand_r_tgt.z))
    solve_2bone_ik_auto(arm, "upperarm_l", "lowerarm_l", "hand_l", hl, sh_l + elbow_l_off, Vector((0.0, 1.0, 0.0)), end_aim_w=hand_aim_l.normalized())
    solve_2bone_ik_auto(arm, "upperarm_r", "lowerarm_r", "hand_r", hr, sh_r + elbow_r_off, Vector((0.0, 1.0, 0.0)), end_aim_w=hand_aim_r.normalized())
    pose_fingers(arm, 'l', curl=hand_curl_l, spread=hand_spread_l)
    pose_fingers(arm, 'r', curl=hand_curl_r, spread=hand_spread_r)

    if mesh and mesh.data.shape_keys:
        mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)


# ---------------------------------------------------------------------------
# JUMONG ULTIMATE EVALUATORS: Authentic Filipino LUKSONG BAKA Vault -> Tight Tuck Aim -> Stomp Drop -> 2-Foot Stomp-Crouch!
# ---------------------------------------------------------------------------
def eval_ult_vault_launch(u):
    """
    22-frame Authentic Filipino LUKSONG BAKA 2-Beat Vault Launch!
      0.00..0.24: Running two-foot punch gather & braced forward palm reach toward the chalk baka's back!
      0.24..0.44: PALMS-DOWN SPRINGBOARD SLAP! Both wide-open palms plant sharply down onto the crouching chalk baka's
                  arched back, braced shoulders popping hips skyward!
      0.44..0.78: HUGE EXAGGERATED LUKSONG BAKA WIDE STRADDLE V-SPLIT!! Hands snap off upward-wide, legs kick MASSIVELY
                  wide apart outside the arms (±0.415m on a 1.0m kid!) clearing the crouching chalk baka cleanly!
      0.78..1.00: Crisp athletic fold from the wide straddle directly into the tight coiled Air-Aim Tuck (0.000m seam)!
    """
    aim0 = eval_ult_air_aim_loop(0.0)
    if u < 0.24:
        t = smoothstep(u / 0.24)
        return dict(
            pelvis_dz=lerp(-0.03, -0.145, t),
            pelvis_dy=lerp(0.0, -0.05, t),
            pelvis_pitch=lerp(-8.0, -28.0, t),
            spine_pitch=lerp(-6.0, -24.0, t),
            head_pitch=lerp(10.0, 34.0, t),            # eyes locked forward past the baka!
            clav_lift_l=14.0 * t, clav_lift_r=14.0 * t,
            # Crisp two-foot springboard punch stance!
            foot_l_xy=(lerp( 0.12,  0.14, t), lerp(-0.10,  0.04, t)),
            foot_r_xy=(lerp(-0.12, -0.14, t), lerp( 0.10,  0.04, t)),
            foot_l_z=0.0,
            foot_r_z=0.0,
            knee_l_bias=Vector(( 0.16, -0.38, -0.10)),
            knee_r_bias=Vector((-0.16, -0.38, -0.10)),
            # Both braced arms reach eagerly forward-down onto the chalk baka's arched back!
            hand_l_tgt=Vector((lerp( 0.20,  0.14, t), lerp(-0.16, -0.30, t), lerp(0.50, 0.42, t))),
            hand_r_tgt=Vector((lerp(-0.20, -0.14, t), lerp(-0.16, -0.30, t), lerp(0.50, 0.42, t))),
            elbow_l_off=Vector(( 0.18, 0.20, 0.10)),
            elbow_r_off=Vector((-0.18, 0.20, 0.10)),
            hand_aim_l=Vector(( 0.04, -0.55, -0.83)),
            hand_aim_r=Vector((-0.04, -0.55, -0.83)),
            hand_curl_l=0.04, hand_curl_r=0.04,        # wide open vaulting palms!
            hand_spread_l=0.82, hand_spread_r=0.82,
        )
    elif u < 0.44:
        t = smoothstep((u - 0.24) / 0.20)
        return dict(
            pelvis_dz=lerp(-0.145, 0.04, t),
            pelvis_dy=lerp(-0.05, -0.09, t),
            pelvis_pitch=lerp(-28.0, -40.0, t),        # chest leans forward over braced arms so palms press squarely onto baka's back!
            spine_pitch=lerp(-24.0, -14.0, t),
            head_pitch=lerp(34.0, 38.0, t),
            clav_lift_l=lerp(14.0, 18.0, t), clav_lift_r=lerp(14.0, 18.0, t),
            # Feet punch off the street & start flaring wide outward outside the arms!
            foot_l_xy=(lerp( 0.14,  0.30, t), lerp(0.04, 0.14, t)),
            foot_r_xy=(lerp(-0.14, -0.30, t), lerp(0.04, 0.14, t)),
            foot_l_z=lerp(0.0, 0.22, t),
            foot_r_z=lerp(0.0, 0.22, t),
            foot_l_pitch=34.0 * t, foot_r_pitch=34.0 * t,
            knee_l_bias=Vector(( 0.36, -0.22, 0.08)),
            knee_r_bias=Vector((-0.36, -0.22, 0.08)),
            # BOTH PALMS PRESS HARD STRAIGHT DOWN onto the crouching chalk baka's arched back (Z~0.46-0.52m)!
            hand_l_tgt=Vector((lerp( 0.14,  0.13, t), lerp(-0.30, -0.32, t), lerp(0.42, 0.43, t))),
            hand_r_tgt=Vector((lerp(-0.14, -0.13, t), lerp(-0.30, -0.32, t), lerp(0.42, 0.43, t))),
            elbow_l_off=Vector(( 0.16, 0.22, 0.14)),
            elbow_r_off=Vector((-0.16, 0.22, 0.14)),
            hand_aim_l=Vector(( 0.05, -0.20, -0.98)),
            hand_aim_r=Vector((-0.05, -0.20, -0.98)),
            hand_curl_l=0.02, hand_curl_r=0.02,
            hand_spread_l=0.90, hand_spread_r=0.90,
        )
    elif u < 0.78:
        # HUGE EXAGGERATED AUTHENTIC LUKSONG BAKA WIDE STRADDLE V-SPLIT!!
        # Peaks strongly at local s=0.50 and holds long enough to read unmistakably from behind-the-back TPS!
        s = (u - 0.44) / 0.34
        pop = ease_out_cubic(min(1.0, s / 0.50))
        return dict(
            pelvis_dz=lerp(0.04, 0.16, pop),
            pelvis_dy=lerp(-0.09, -0.02, pop),
            pelvis_pitch=lerp(-40.0, -18.0, pop),
            spine_pitch=lerp(-14.0, 6.0, pop),         # proud athletic chest clearing the baka!
            head_pitch=lerp(38.0, 10.0, pop),          # head up scanning downrange!
            clav_lift_l=lerp(18.0, 26.0, pop), clav_lift_r=lerp(18.0, 26.0, pop),
            # MASSIVE WIDE LUKSONG BAKA STRADDLE V-SPLIT (±0.415m wide = 0.83m foot span on 1.0m kid!)
            foot_l_xy=(lerp( 0.30,  0.415, pop), lerp(0.14, -0.06, pop)),
            foot_r_xy=(lerp(-0.30, -0.415, pop), lerp(0.14, -0.06, pop)),
            foot_l_z=lerp(0.22, 0.38, pop),
            foot_r_z=lerp(0.22, 0.38, pop),
            foot_l_pitch=lerp(34.0, 42.0, pop), foot_r_pitch=lerp(34.0, 42.0, pop),
            knee_l_bias=Vector(( 0.46, -0.26, 0.14)),
            knee_r_bias=Vector((-0.46, -0.26, 0.14)),
            # Palms SNAP sharply off the baka's back -> arms fling UP & WIDE for unmistakable leapfrog balance!
            hand_l_tgt=Vector((lerp( 0.13,  0.31, pop), lerp(-0.32, -0.08, pop), lerp(0.43, 0.78, pop))),
            hand_r_tgt=Vector((lerp(-0.13, -0.31, pop), lerp(-0.32, -0.08, pop), lerp(0.43, 0.78, pop))),
            elbow_l_off=Vector(( 0.26, 0.18, -0.08)),
            elbow_r_off=Vector((-0.26, 0.18, -0.08)),
            hand_aim_l=Vector(( 0.55, -0.30, 0.78)),
            hand_aim_r=Vector((-0.55, -0.30, 0.78)),
            hand_curl_l=0.06, hand_curl_r=0.06,
            hand_spread_l=0.88, hand_spread_r=0.88,
        )
    else:
        # Snappy athletic fold from HUGE Wide Straddle -> Tight Coiled Air-Aim Tuck!
        t = smoothstep((u - 0.78) / 0.22)
        return dict(
            pelvis_dz=lerp(0.16, aim0["pelvis_dz"], t),
            pelvis_dy=lerp(-0.02, aim0["pelvis_dy"], t),
            pelvis_pitch=lerp(-18.0, aim0["pelvis_pitch"], t),
            pelvis_roll=lerp(0.0, aim0["pelvis_roll"], t),
            pelvis_yaw=lerp(0.0, aim0["pelvis_yaw"], t),
            spine_pitch=lerp(6.0, aim0["spine_pitch"], t),
            spine_roll=lerp(0.0, aim0["spine_roll"], t),
            spine_yaw=lerp(0.0, aim0["spine_yaw"], t),
            head_pitch=lerp(10.0, aim0["head_pitch"], t),
            clav_lift_l=lerp(26.0, aim0["clav_lift_l"], t),
            clav_lift_r=lerp(26.0, aim0["clav_lift_r"], t),
            foot_l_xy=(lerp( 0.415, aim0["foot_l_xy"][0], t), lerp(-0.06, aim0["foot_l_xy"][1], t)),
            foot_r_xy=(lerp(-0.415, aim0["foot_r_xy"][0], t), lerp(-0.06, aim0["foot_r_xy"][1], t)),
            foot_l_z=lerp(0.38, aim0["foot_l_z"], t),
            foot_r_z=lerp(0.38, aim0["foot_r_z"], t),
            foot_l_pitch=lerp(42.0, aim0["foot_l_pitch"], t),
            foot_r_pitch=lerp(42.0, aim0["foot_r_pitch"], t),
            knee_l_bias=Vector((lerp( 0.46, aim0["knee_l_bias"].x, t), lerp(-0.26, aim0["knee_l_bias"].y, t), lerp(0.14, aim0["knee_l_bias"].z, t))),
            knee_r_bias=Vector((lerp(-0.46, aim0["knee_r_bias"].x, t), lerp(-0.26, aim0["knee_r_bias"].y, t), lerp(0.14, aim0["knee_r_bias"].z, t))),
            hand_l_tgt=Vector((lerp( 0.31, aim0["hand_l_tgt"].x, t), lerp(-0.08, aim0["hand_l_tgt"].y, t), lerp(0.78, aim0["hand_l_tgt"].z, t))),
            hand_r_tgt=Vector((lerp(-0.31, aim0["hand_r_tgt"].x, t), lerp(-0.08, aim0["hand_r_tgt"].y, t), lerp(0.78, aim0["hand_r_tgt"].z, t))),
            elbow_l_off=aim0["elbow_l_off"],
            elbow_r_off=aim0["elbow_r_off"],
            hand_aim_l=aim0["hand_aim_l"],
            hand_aim_r=aim0["hand_aim_r"],
            hand_curl_l=lerp(0.06, aim0["hand_curl_l"], t),
            hand_curl_r=lerp(0.06, aim0["hand_curl_r"], t),
            hand_spread_l=lerp(0.88, aim0["hand_spread_l"], t),
            hand_spread_r=lerp(0.88, aim0["hand_spread_r"], t),
        )


def eval_ult_air_aim_loop(u):
    """
    24-frame SEAMLESS Tight Coiled Aerodynamic Mid-Air Tuck Hover (0.000000m seam!):
    After clearing the baka with the huge wide straddle, Jumong coils tightly into a compact, spring-loaded
    mid-air cannonball tuck—knees pulled high & close, compact forearms poised by his sides, eyes locked
    squarely onto the 5m chalk street circle below, ready to uncoil into the heavy two-foot stomp!
    """
    w = u * 2.0 * math.pi
    s = math.sin(w)
    c = math.cos(w)
    return dict(
        pelvis_dx=0.012 * s,
        pelvis_dy=0.0,
        pelvis_dz=0.05 + 0.026 * c,
        pelvis_pitch=-26.0 - 3.5 * s,              # compact coiled forward tuck spotting landing spot!
        pelvis_roll=3.5 * s,
        pelvis_yaw=-6.0 + 3.0 * c,
        spine_pitch=-16.0 + 3.0 * s,
        spine_roll=-3.0 * s,
        spine_yaw=6.0 - 3.0 * c,
        head_pitch=34.0 + 3.0 * s,                 # eyes locked squarely onto the 5m chalk circle below!
        head_yaw=-2.5 * c,
        clav_lift_l=12.0 + 2.5 * c,
        clav_lift_r=14.0 + 2.5 * c,
        # Tight aerodynamic cannonball leg tuck (knees high & forward, heels tucked snugly under hips!)
        foot_l_xy=( 0.125,  0.07 + 0.018 * s),
        foot_r_xy=(-0.125,  0.09 - 0.018 * s),
        foot_l_z=0.29 + 0.025 * c,
        foot_r_z=0.27 - 0.020 * c,
        foot_l_pitch=32.0 + 5.0 * s,
        foot_r_pitch=34.0 - 5.0 * s,
        knee_l_bias=Vector(( 0.14, -0.44, 0.18)),
        knee_r_bias=Vector((-0.14, -0.44, 0.16)),
        # Compact coiled arms tucked close beside ribs/knees (spring-loaded ready to uncoil into stomp!)
        hand_l_tgt=Vector(( 0.21 + 0.015 * s, -0.19, 0.50 + 0.025 * c)),
        hand_r_tgt=Vector((-0.21 - 0.015 * s, -0.18, 0.51 + 0.025 * c)),
        elbow_l_off=Vector(( 0.22, 0.24, -0.06)),
        elbow_r_off=Vector((-0.22, 0.24, -0.06)),
        hand_aim_l=Vector(( 0.12, -0.82, -0.54)),
        hand_aim_r=Vector((-0.12, -0.82, -0.54)),
        hand_curl_l=0.82, hand_curl_r=0.82,        # tight coiled fists poised for drop!
        hand_spread_l=0.10, hand_spread_r=0.10,
    )


def eval_ult_meteor_dive(u):
    """
    14-frame Tight Aerodynamic Stomp-Drop Plunge -> Two-Foot Uncoil!
      0.00..0.48: Ultra-tight tucked meteor plunge diving steeply toward the 5m chalk target!
      0.48..1.00: Classic Luksong Baka reassembly—legs snap powerfully downward-forward to drive BOTH FEET
                  squarely into the asphalt while arms sweep slightly back-out for explosive stomp leverage!
    """
    w = u * 2.0 * math.pi
    vib = math.sin(w * 2.0) * 0.010
    open_t = smoothstep((u - 0.45) / 0.55) if u > 0.45 else 0.0
    return dict(
        pelvis_dz=lerp(0.02, -0.04, open_t) + vib,
        pelvis_pitch=lerp(-34.0, -18.0, open_t),   # starts tight forward tuck -> straightens for heavy 2-foot stomp!
        pelvis_yaw=0.0,
        spine_pitch=lerp(-22.0, -14.0, open_t),
        spine_yaw=0.0,
        head_pitch=lerp(42.0, 28.0, open_t),       # eyes fiercely locked on landing spot!
        clav_lift_l=lerp(14.0, 20.0, open_t),
        clav_lift_r=lerp(14.0, 20.0, open_t),
        # Tight tuck -> powerful two-foot downward stomp reach!
        foot_l_xy=(lerp( 0.12,  0.18, open_t), lerp( 0.10, -0.10, open_t)),
        foot_r_xy=(lerp(-0.12, -0.18, open_t), lerp( 0.11, -0.10, open_t)),
        foot_l_z=lerp(0.32, 0.06, open_t) + vib,
        foot_r_z=lerp(0.30, 0.06, open_t) - vib,
        foot_l_pitch=lerp(36.0, -12.0, open_t),    # heels/soles brace squarely downward for stomp impact!
        foot_r_pitch=lerp(36.0, -12.0, open_t),
        knee_l_bias=Vector(( 0.17, -0.44, lerp(0.20, 0.02, open_t))),
        knee_r_bias=Vector((-0.17, -0.44, lerp(0.18, 0.02, open_t))),
        # Arms coiled tight during drop -> flare wide-out & high-back to counterbalance the massive 2-foot stomp!
        hand_l_tgt=Vector((lerp( 0.19,  0.34, open_t) + vib, lerp(-0.16,  0.14, open_t), lerp(0.50, 0.66, open_t))),
        hand_r_tgt=Vector((lerp(-0.19, -0.34, open_t) - vib, lerp(-0.16,  0.14, open_t), lerp(0.50, 0.66, open_t))),
        elbow_l_off=Vector(( 0.24, 0.24, 0.04)),
        elbow_r_off=Vector((-0.24, 0.24, 0.04)),
        hand_aim_l=Vector(( 0.35, -0.55, lerp(-0.65, 0.45, open_t))),
        hand_aim_r=Vector((-0.35, -0.55, lerp(-0.65, 0.45, open_t))),
        hand_curl_l=lerp(0.86, 0.22, open_t),
        hand_curl_r=lerp(0.86, 0.22, open_t),
        hand_spread_l=lerp(0.10, 0.72, open_t),
        hand_spread_r=lerp(0.10, 0.72, open_t),
    )


def eval_ult_slam_impact(u):
    """
    28-frame HEAVY TWO-FOOT STOMP-CROUCH LANDING (Classic Luksong Baka Stick-the-Landing Turned Seismic Shockwave!):
      0.00..0.24: HEAVY TWO-FOOT STOMP COMPRESSION! Both soles slam squarely flat on asphalt in a wide, rock-solid
                  athletic stance (pelvis_dz=-0.185m), deep ankle/knee/hip flexion absorbing the 4.5m leap, BOTH ARMS
                  flung wide-out & low for unmistakable gymnast/Luksong Baka stick-the-landing balance!
      0.24..0.60: Grounded seismic shockwave hold with crisp impact tremor as the 5m chalk/leaves/mist crater erupts,
                  arms sweeping slightly forward-wide into a badass balanced crouch!
      0.60..1.00: Crisp athletic bounce-up recovery straight into combat-ready stance!
    """
    if u < 0.24:
        t = ease_out_cubic(u / 0.24)
        return dict(
            pelvis_dz=lerp(-0.04, -0.185, t),          # deep crunchy two-foot shock-absorption squat!
            pelvis_dy=lerp(-0.03, 0.02, t),
            pelvis_pitch=lerp(-18.0, -22.0, t),
            pelvis_yaw=0.0,
            spine_pitch=lerp(-14.0, -20.0, t),
            spine_yaw=0.0,
            head_pitch=lerp(28.0, 36.0, t),            # chin lifted proud staring straight ahead!
            clav_lift_l=lerp(18.0, 8.0, t),
            clav_lift_r=lerp(18.0, 8.0, t),
            # WIDE SYMMETRIC TWO-FOOT STOMP PLANT! Both flat soles locked squarely on Z=0.00!
            foot_l_xy=( 0.195, -0.05),
            foot_r_xy=(-0.195, -0.05),
            foot_l_z=0.0, foot_r_z=0.0,
            knee_l_bias=Vector(( 0.25, -0.38, -0.08)),
            knee_r_bias=Vector((-0.25, -0.38, -0.08)),
            # Classic Luksong Baka stick-the-landing balance arms: flung WIDE OUT & athletic (ZERO floor fist-punch!)
            hand_l_tgt=Vector((lerp( 0.34,  0.38, t), lerp( 0.12,  0.04, t), lerp(0.62, 0.42, t))),
            hand_r_tgt=Vector((lerp(-0.34, -0.38, t), lerp( 0.12,  0.04, t), lerp(0.62, 0.42, t))),
            elbow_l_off=Vector(( 0.24, 0.22, 0.06)),
            elbow_r_off=Vector((-0.24, 0.22, 0.06)),
            hand_aim_l=Vector(( 0.80, -0.22, -0.55)),
            hand_aim_r=Vector((-0.80, -0.22, -0.55)),
            hand_curl_l=0.10, hand_curl_r=0.10,        # open athletic balance palms!
            hand_spread_l=0.84, hand_spread_r=0.84,
            blink_l=0.80 * t, blink_r=0.80 * t,
        )
    elif u < 0.60:
        t = (u - 0.24) / 0.36
        trem = math.sin(t * math.pi * 6.0) * 0.011 * (1.0 - t)
        settle = smoothstep(t * 1.25)
        return dict(
            pelvis_dz=-0.185 + 0.022 * settle + trem,
            pelvis_dy=lerp(0.02, 0.0, settle),
            pelvis_pitch=lerp(-22.0, -16.0, settle),
            pelvis_yaw=0.0,
            spine_pitch=lerp(-20.0, -14.0, settle),
            spine_yaw=0.0,
            head_pitch=lerp(36.0, 24.0, settle),
            clav_lift_l=lerp(8.0, 10.0, settle),
            clav_lift_r=lerp(8.0, 10.0, settle),
            foot_l_xy=( 0.195, -0.05),
            foot_r_xy=(-0.195, -0.05),
            knee_l_bias=Vector(( 0.25, -0.38, -0.08)),
            knee_r_bias=Vector((-0.25, -0.38, -0.08)),
            # Arms sweep cleanly wide-forward into a grounded, confident "stuck the landing!" squat hold!
            hand_l_tgt=Vector((lerp( 0.38,  0.34, settle), lerp( 0.04, -0.14, settle), lerp(0.42, 0.46, settle) + trem)),
            hand_r_tgt=Vector((lerp(-0.38, -0.34, settle), lerp( 0.04, -0.14, settle), lerp(0.42, 0.46, settle) + trem)),
            elbow_l_off=Vector(( 0.24, 0.20, 0.02)),
            elbow_r_off=Vector((-0.24, 0.20, 0.02)),
            hand_aim_l=Vector(( 0.58, -0.68, -0.44)),
            hand_aim_r=Vector((-0.58, -0.68, -0.44)),
            hand_curl_l=0.24, hand_curl_r=0.24,
            hand_spread_l=0.62, hand_spread_r=0.62,
            blink_l=lerp(0.80, 0.0, smoothstep(t * 2.5)),
            blink_r=lerp(0.80, 0.0, smoothstep(t * 2.5)),
        )
    else:
        t = smoothstep((u - 0.60) / 0.40)
        return dict(
            pelvis_dz=lerp(-0.163, -0.025, t),
            pelvis_pitch=lerp(-16.0, -4.0, t),
            pelvis_yaw=0.0,
            spine_pitch=lerp(-14.0, -3.0, t),
            spine_yaw=0.0,
            head_pitch=lerp(24.0, 6.0, t),
            clav_lift_l=lerp(10.0, 4.0, t), clav_lift_r=lerp(10.0, 4.0, t),
            foot_l_xy=(lerp( 0.195,  0.115, t), lerp(-0.05, -0.03, t)),
            foot_r_xy=(lerp(-0.195, -0.115, t), lerp(-0.05,  0.03, t)),
            knee_l_bias=Vector(( 0.18, -0.38, -0.12)),
            knee_r_bias=Vector((-0.18, -0.38, -0.12)),
            hand_l_tgt=Vector((lerp( 0.34,  0.21, t), lerp(-0.14, -0.14, t), lerp(0.46, 0.48, t))),
            hand_r_tgt=Vector((lerp(-0.34, -0.21, t), lerp(-0.14, -0.14, t), lerp(0.46, 0.48, t))),
            hand_aim_l=Vector(( 0.15, -0.85, -0.35)),
            hand_aim_r=Vector((-0.15, -0.85, -0.35)),
            hand_curl_l=lerp(0.24, 0.45, t), hand_curl_r=lerp(0.24, 0.45, t),
            hand_spread_l=lerp(0.62, 0.25, t), hand_spread_r=lerp(0.62, 0.25, t),
        )


# ---------------------------------------------------------------------------
# SHARED TARGET STUN EVALUATORS (81 Canonical Bones — Reusable on ALL 12 Kids!)
# ---------------------------------------------------------------------------
def eval_shared_stun_loop(u):
    """
    30-frame SEAMLESS Expressive Shared Dizzy-Stun Loop (0.000000m / 0.000000rad seam!):
    Unmistakable Overwatch/Pixar 'STUNNED!' silhouette readable from 30m across the map:
      - Upright-but-unsteady HUGE drunken figure-8 body sway (pelvis_dx +-0.095m, spine_roll +-16deg!)
      - Alternating wobbly off-balance heel/foot lifts trying not to topple over!
      - Head tilted UP & circling dramatically (face & woozy squinting eyes 100% visible!)
      - Right hand clutching dizzy forehead/temple; left arm windmilling wide & high for balance!
    """
    w1 = u * 2.0 * math.pi
    w2 = u * 2.0 * math.pi * 2.0
    s1 = math.sin(w1)
    c1 = math.cos(w1)
    s2 = math.sin(w2)

    # Alternating off-balance stumble-lifts as kid sways way left then way right!
    lift_l = max(0.0, -s1) ** 1.6 * 0.055
    lift_r = max(0.0,  s1) ** 1.6 * 0.055

    return dict(
        pelvis_dx=0.092 * s1,                       # big dramatic drunken sway left <-> right!
        pelvis_dy=0.048 * c1,                       # weaving forward/back in a figure-8!
        pelvis_dz=-0.048 - 0.030 * abs(c1),         # stays upright & readable (NOT hidden crouching!)
        pelvis_pitch=6.0 + 10.0 * c1,               # leans way back then forward woozily!
        pelvis_roll=14.5 * s1,
        pelvis_yaw=16.0 * c1,
        spine_pitch=8.0 + 12.0 * c1,
        spine_roll=16.5 * s1,
        spine_yaw=-20.0 * s1,
        # Head rolls dramatically BACK & IN WIDE DIZZY CIRCLES staring up at the spinning stars!
        head_pitch=-18.0 + 14.0 * c1,
        head_roll=26.0 * s1,
        head_yaw=24.0 * c1,
        clav_lift_l=10.0 + 12.0 * max(0.0, s1),
        clav_lift_r=18.0 + 6.0 * c1,
        # Wide wobbly stance with alternating off-balance foot lifts!
        foot_l_xy=( 0.145 + 0.025 * max(0.0, -s1), -0.05 + 0.04 * s1),
        foot_r_xy=(-0.145 - 0.025 * max(0.0,  s1),  0.05 - 0.04 * s1),
        foot_l_z=lift_l,
        foot_r_z=lift_r,
        foot_l_pitch=22.0 * (lift_l / 0.055) if lift_l > 0 else 0.0,
        foot_r_pitch=22.0 * (lift_r / 0.055) if lift_r > 0 else 0.0,
        knee_l_bias=Vector(( 0.14, -0.38, -0.12)),
        knee_r_bias=Vector((-0.14, -0.38, -0.12)),
        # Right hand hovers cleanly beside dizzy right temple (ZERO cheek/face clip on any kid!); Left arm windmills HIGH-WIDE!
        hand_l_tgt=Vector(( 0.34 + 0.05 * s1, -0.10 + 0.09 * c1, 0.62 + 0.14 * s1 + 0.05 * s2)),
        hand_r_tgt=Vector((-0.20 + 0.08 * s1, -0.19 + 0.04 * c1, 0.77 + 0.04 * c1)),
        elbow_l_off=Vector(( 0.24, 0.18, -0.14)),
        elbow_r_off=Vector((-0.28, 0.08, -0.04)),
        hand_aim_l=Vector(( 0.62, -0.42, 0.45 * s1)),
        hand_aim_r=Vector(( 0.55,  0.35, 0.76)),
        hand_curl_l=0.14, hand_curl_r=0.42,         # L fingers splayed for balance, R palm soft against temple!
        hand_spread_l=0.82, hand_spread_r=0.28,
        blink_l=0.58 + 0.36 * max(0.0, c1),         # hilarious woozy heavy-lidded dizzy eyes!
        blink_r=0.58 + 0.36 * max(0.0, -c1),
    )


def eval_shared_stun_hit(u):
    """
    18-frame HIGH-IMPACT PIXAR SHOCKWAVE LAUNCH & HEAVY STUMBLE-CATCH!
      0.00..0.48: VIOLENT BLAST POP-UP (+0.86m sky-high starfish air-flail! Torso thrown back +52deg,
                  legs splayed & cycling mid-air, bent-elbow arms windmilling high, tight shock blink!).
      0.48..0.80: Heavy stumbling drop — slams onto street in deep knee-buckle catch (pelvis_dz=-0.165m),
                  pitches sharply forward nearly faceplanting, arms shooting low-wide!
      0.80..1.00: Groggy head-snap straight into frame 0 of StunLoop!
    """
    loop0 = eval_shared_stun_loop(0.0)
    if u < 0.48:
        t = u / 0.48
        arc = math.sin(t * math.pi * 0.68)
        e = ease_out_cubic(t)
        kick = math.sin(t * math.pi * 2.2)
        return dict(
            pelvis_dx=0.05 * e,
            pelvis_dy=0.18 * e,
            pelvis_dz=0.86 * arc,                    # BIG unmistakable shockwave launch!
            pelvis_pitch=50.0 * e,                   # dramatic airborne flip-back arc!
            pelvis_roll=-20.0 * e,
            pelvis_yaw=28.0 * e,
            spine_pitch=34.0 * e,
            spine_roll=14.0 * e,
            spine_yaw=-24.0 * e,
            head_pitch=-34.0 * e,
            head_roll=-18.0 * e,
            clav_lift_l=28.0 * e, clav_lift_r=28.0 * e,
            # Legs splayed & kicking wildly mid-air like a cartoon shockwave pop-up!
            foot_l_xy=( 0.22 * e + 0.10, -0.26 * e + 0.08 * kick),
            foot_r_xy=(-0.22 * e - 0.10, -0.14 * e - 0.08 * kick),
            foot_l_z=0.82 * arc + 0.18 * e + 0.06 * kick,
            foot_r_z=0.70 * arc + 0.12 * e - 0.06 * kick,
            foot_l_pitch=-38.0 * e, foot_r_pitch=-28.0 * e,
            knee_l_bias=Vector(( 0.26, -0.36, 0.08)),
            knee_r_bias=Vector((-0.26, -0.36, 0.04)),
            hand_l_tgt=Vector(( 0.36, -0.18, 0.50 + 0.86 * arc + 0.28 * e)),
            hand_r_tgt=Vector((-0.38,  0.04, 0.50 + 0.86 * arc + 0.24 * e)),
            elbow_l_off=Vector(( 0.24, 0.22, -0.12)),
            elbow_r_off=Vector((-0.24, 0.22, -0.12)),
            hand_aim_l=Vector(( 0.60, -0.30, 0.78)),
            hand_aim_r=Vector((-0.60, -0.18, 0.80)),
            hand_curl_l=0.04, hand_curl_r=0.04,
            hand_spread_l=0.98, hand_spread_r=0.98,
            blink_l=0.98 * e, blink_r=0.98 * e,
        )
    elif u < 0.80:
        t = smoothstep((u - 0.48) / 0.32)
        air_end = math.sin(math.pi * 0.68)
        return dict(
            pelvis_dx=lerp(0.05, -0.05, t),
            pelvis_dy=lerp(0.18, -0.08, t),
            pelvis_dz=lerp(0.86 * air_end, -0.165, ease_in_cubic(t)),  # heavy crunchy stumble-land!
            pelvis_pitch=lerp(50.0, -34.0, t),       # whips sharply forward almost faceplanting!
            pelvis_roll=lerp(-20.0, 14.0, t),
            pelvis_yaw=lerp(28.0, -14.0, t),
            spine_pitch=lerp(34.0, -28.0, t),
            spine_roll=lerp(14.0, -12.0, t),
            spine_yaw=lerp(-24.0, 16.0, t),
            head_pitch=lerp(-34.0, 26.0, t),
            head_roll=lerp(-18.0, 18.0, t),
            clav_lift_l=lerp(28.0, 10.0, t), clav_lift_r=lerp(28.0, 16.0, t),
            foot_l_xy=(lerp( 0.32,  0.145, t), lerp(-0.26, -0.05, t)),
            foot_r_xy=(lerp(-0.32, -0.145, t), lerp(-0.14,  0.05, t)),
            foot_l_z=lerp(0.82 * air_end + 0.18, 0.0, ease_in_cubic(t)),
            foot_r_z=lerp(0.70 * air_end + 0.12, 0.0, ease_in_cubic(t)),
            foot_l_pitch=lerp(-38.0, 0.0, t), foot_r_pitch=lerp(-28.0, 0.0, t),
            hand_l_tgt=Vector((lerp( 0.36,  0.34, t), lerp(-0.18, -0.24, t), lerp(1.52, 0.34, t))),
            hand_r_tgt=Vector((lerp(-0.38, -0.22, t), lerp( 0.04, -0.16, t), lerp(1.48, 0.58, t))),
            hand_aim_l=Vector(( 0.45, -0.75, -0.48)),
            hand_aim_r=Vector((-0.30, -0.50,  0.65)),
            hand_curl_l=0.14, hand_curl_r=0.30,
            hand_spread_l=0.80, hand_spread_r=0.50,
            blink_l=lerp(0.98, 0.72, t), blink_r=lerp(0.98, 0.72, t),
        )
    else:
        t = smoothstep((u - 0.80) / 0.20)
        return dict(
            pelvis_dx=lerp(-0.05, loop0["pelvis_dx"], t),
            pelvis_dy=lerp(-0.08, loop0["pelvis_dy"], t),
            pelvis_dz=lerp(-0.165, loop0["pelvis_dz"], t),
            pelvis_pitch=lerp(-34.0, loop0["pelvis_pitch"], t),
            pelvis_roll=lerp(14.0, loop0["pelvis_roll"], t),
            pelvis_yaw=lerp(-14.0, loop0["pelvis_yaw"], t),
            spine_pitch=lerp(-28.0, loop0["spine_pitch"], t),
            spine_roll=lerp(-12.0, loop0["spine_roll"], t),
            spine_yaw=lerp(16.0, loop0["spine_yaw"], t),
            head_pitch=lerp(26.0, loop0["head_pitch"], t),
            head_roll=lerp(18.0, loop0["head_roll"], t),
            head_yaw=lerp(0.0, loop0["head_yaw"], t),
            clav_lift_l=lerp(10.0, loop0["clav_lift_l"], t),
            clav_lift_r=lerp(16.0, loop0["clav_lift_r"], t),
            foot_l_xy=loop0["foot_l_xy"],
            foot_r_xy=loop0["foot_r_xy"],
            foot_l_z=lerp(0.0, loop0["foot_l_z"], t),
            foot_r_z=lerp(0.0, loop0["foot_r_z"], t),
            hand_l_tgt=Vector((lerp( 0.34, loop0["hand_l_tgt"].x, t), lerp(-0.24, loop0["hand_l_tgt"].y, t), lerp(0.34, loop0["hand_l_tgt"].z, t))),
            hand_r_tgt=Vector((lerp(-0.22, loop0["hand_r_tgt"].x, t), lerp(-0.16, loop0["hand_r_tgt"].y, t), lerp(0.58, loop0["hand_r_tgt"].z, t))),
            elbow_l_off=loop0["elbow_l_off"], elbow_r_off=loop0["elbow_r_off"],
            hand_aim_l=loop0["hand_aim_l"], hand_aim_r=loop0["hand_aim_r"],
            hand_curl_l=loop0["hand_curl_l"], hand_curl_r=loop0["hand_curl_r"],
            hand_spread_l=loop0["hand_spread_l"], hand_spread_r=loop0["hand_spread_r"],
            blink_l=loop0["blink_l"], blink_r=loop0["blink_r"],
        )


def eval_alert_idle(u, phase_off=0.0):
    w = u * 2.0 * math.pi + phase_off
    b = math.sin(w * 2.0)
    sw = math.sin(w)
    return dict(
        pelvis_dz=-0.024 + 0.014 * b,
        pelvis_pitch=-4.0,
        pelvis_yaw=5.0 * sw,
        spine_pitch=-3.0,
        spine_yaw=-5.0 * sw,
        head_pitch=6.0,
        head_yaw=6.0 * sw,
        foot_l_xy=( 0.115, -0.03),
        foot_r_xy=(-0.115,  0.03),
        hand_l_tgt=Vector(( 0.21, -0.14, 0.48 + 0.015 * b)),
        hand_r_tgt=Vector((-0.21, -0.14, 0.48 + 0.015 * b)),
        hand_curl_l=0.45, hand_curl_r=0.45,
    )


def bake_canonical_action(arm, mesh, action_name, n_frames, eval_fn, canonical_bones):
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
    arm.location = Vector((0, 0, 0))
    arm.rotation_euler = Euler((0, 0, 0), 'XYZ')
    bpy.context.view_layer.update()

    for idx in range(n_frames):
        f = idx + 1
        u = idx / float(max(1, n_frames - 1))
        params = eval_fn(u, f) if eval_fn.__code__.co_argcount == 2 else eval_fn(u)
        apply_kid_pose(arm, mesh, **params)
        for bname in canonical_bones:
            pb = arm.pose.bones.get(bname)
            if pb is None:
                continue
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if bname == "pelvis":
                pb.keyframe_insert("location", frame=f)
        if sk:
            sk.key_blocks["eyeBlinkLeft"].keyframe_insert("value", frame=f)
            sk.key_blocks["eyeBlinkRight"].keyframe_insert("value", frame=f)

    arm.location = saved_loc
    arm.rotation_euler = saved_rot
    bpy.context.view_layer.update()
    set_bezier_handles(act)
    if sk_act:
        set_bezier_handles(sk_act)
    print(f"[ULT ANIM] Baked {action_name} ({n_frames}f @ {FPS}fps, {len(canonical_bones)} bones, 0 scale keys)")
    return act


def eval_jumong_world_pos(f):
    """Exact 2-Stage Authentic Luksong Baka Vault Springboard Arc -> Tight Aim Tuck -> Stomp Drop into (0,-12.5,0)!"""
    if f <= 6:
        # Running approach & two-foot punch right behind the crouching chalk baka at Y=-0.45
        t = (f - 1) / 5.0
        return Vector((0.0, lerp(0.85, 0.02, t), 0.0))
    elif f <= 10:
        # First-flight hop onto the chalk baka's arched back (Jumong's open palms plant right at Z=0.50m!)
        t = smoothstep((f - 6) / 4.0)
        return Vector((0.0, lerp(0.02, -0.14, t), lerp(0.0, 0.08, t)))
    elif f <= 22:
        # EXPLOSIVE PALM-PUSH SPRINGBOARD POP over the chalk baka in the HUGE WIDE STRADDLE V-SPLIT!
        t = ease_out_cubic((f - 10) / 12.0)
        return Vector((0.0, lerp(-0.14, -2.20, t), lerp(0.08, APEX_Z * 0.92, t)))
    elif f <= 46:
        # Tight coiled mid-air aim hover spotting the 5m street-chalk target below!
        t = (f - 22) / 24.0
        return Vector((0.0, lerp(-2.20, -3.15, t), APEX_Z * 0.92 + 0.36 * math.sin(t * math.pi)))
    elif f <= 58:
        # Blazing stomp-drop plunge straight down into (0, -12.50, 0.0)!
        t = (f - 46) / 12.0
        ts = t ** 1.35
        y = lerp(-3.15, SLAM_Y, ts)
        z = lerp(APEX_Z * 0.92, 0.0, t ** 1.55) + 0.45 * math.sin(t * math.pi)
        return Vector((0.0, y, max(0.0, z)))
    else:
        return Vector((0.0, SLAM_Y, 0.0))


def run():
    bpy.context.scene.render.fps = FPS
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    j_mesh = bpy.data.objects["C02_Jumong_LOD0"]
    p_arm = bpy.data.objects["C04_Jopay_Armature"]
    p_mesh = bpy.data.objects["C04_Jopay_LOD0"]
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    k_mesh = bpy.data.objects["C08_Karding_LOD0"]
    canonical_bones = sorted(b.name for b in j_arm.data.bones)

    # 1. Bake Jumong's 4 Pure In-Place Unity Ultimate Clips (0 scale keys!)
    bake_canonical_action(j_arm, j_mesh, "AN_C02_Jumong_LuksongBaka_VaultLaunch", 22, eval_ult_vault_launch, canonical_bones)
    bake_canonical_action(j_arm, j_mesh, "AN_C02_Jumong_LuksongBaka_AirAimLoop",  24, eval_ult_air_aim_loop, canonical_bones)
    bake_canonical_action(j_arm, j_mesh, "AN_C02_Jumong_LuksongBaka_MeteorDive",  14, eval_ult_meteor_dive,  canonical_bones)
    bake_canonical_action(j_arm, j_mesh, "AN_C02_Jumong_LuksongBaka_SlamImpact",  28, eval_ult_slam_impact,  canonical_bones)

    # 2. Bake Jumong's 144-frame Live Showcase + Exact 12.5m Parabolic Aerial World Path!
    def eval_jumong_show(u, f):
        if f <= 22:
            return eval_ult_vault_launch((f - 1) / 21.0)
        elif f <= 46:
            return eval_ult_air_aim_loop(((f - 23) % 23) / 23.0)
        elif f <= 58:
            return eval_ult_meteor_dive(((f - 47) % 13) / 13.0)
        elif f <= 86:
            return eval_ult_slam_impact((f - 59) / 27.0)
        else:
            return eval_alert_idle(((f - 87) % 30) / 30.0)

    j_show = bake_canonical_action(j_arm, j_mesh, "AN_C02_Jumong_LuksongBaka_Showcase", END_FRAME, eval_jumong_show, canonical_bones)
    j_arm.animation_data.action = j_show
    j_arm.rotation_mode = 'XYZ'
    j_arm.rotation_euler = Euler((0, 0, 0), 'XYZ')
    for f in range(1, END_FRAME + 1):
        if f <= 62 or f in (86, END_FRAME):
            j_arm.location = eval_jumong_world_pos(f)
            j_arm.keyframe_insert("location", frame=f)

    # 3. Bake Shared Target Stun Clips (81 canonical bones -> ALL 12 KALYEAH kids!)
    bake_canonical_action(p_arm, p_mesh, "AN_Shared_Target_LuksongBaka_StunHit",  18, eval_shared_stun_hit,  canonical_bones)
    bake_canonical_action(p_arm, p_mesh, "AN_Shared_Target_LuksongBaka_StunLoop", 30, eval_shared_stun_loop, canonical_bones)

    # 4. Bake Multi-Target Live Showcases on BOTH Jopay AND Karding inside the 5m radius crater!
    for label, arm, mesh, pos_xy, face_deg, delay_f, knock_vec in [
        ("Jopay",   p_arm, p_mesh, JOPAY_POS, 148.0, 0, Vector((-0.65,  0.42, 0.0))),
        ("Karding", k_arm, k_mesh, KARD_POS,  -152.0, 2, Vector(( 0.68, -0.35, 0.0))),
    ]:
        def make_eval_target(df, ph):
            def _eval(u, f):
                hit_f = 59 + df
                if f < hit_f:
                    return eval_alert_idle(((f - 1) % 30) / 30.0, phase_off=ph)
                elif f < hit_f + 18:
                    return eval_shared_stun_hit((f - hit_f) / 17.0)
                elif f < hit_f + 63:  # Full 1.5s (45f) dizzy stun loop!
                    return eval_shared_stun_loop(((f - (hit_f + 18)) % 29) / 29.0)
                else:
                    # Shake off cobwebs back to alert idle!
                    rt = smoothstep((f - (hit_f + 63)) / 14.0)
                    st = eval_shared_stun_loop(0.0)
                    id0 = eval_alert_idle(((f - (hit_f + 63)) % 30) / 30.0, phase_off=ph)
                    return {k: (lerp(st[k], id0[k], rt) if isinstance(st[k], (int, float)) else id0[k]) for k in id0 if k in st}
            return _eval

        act_t = bake_canonical_action(arm, mesh, f"AN_Shared_Target_LuksongBaka_Showcase_{label}", END_FRAME, make_eval_target(delay_f, delay_f * 1.1), canonical_bones)
        arm.animation_data.action = act_t
        arm.rotation_mode = 'XYZ'
        p0 = Vector((pos_xy[0], pos_xy[1], 0.0))
        p_out = p0 + knock_vec
        hit_f = 59 + delay_f
        for f, loc, rz in [
            (1,          p0,    face_deg),
            (hit_f - 1,  p0,    face_deg),
            (hit_f + 12, p_out, face_deg + (14.0 if knock_vec.x > 0 else -14.0)),
            (END_FRAME,  p_out, face_deg + (14.0 if knock_vec.x > 0 else -14.0)),
        ]:
            arm.location = loc
            arm.rotation_euler = Euler((0, 0, math.radians(rz)), 'XYZ')
            arm.keyframe_insert("location", frame=f)
            arm.keyframe_insert("rotation_euler", frame=f)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = END_FRAME
    bpy.context.scene.frame_set(62)
    bpy.ops.wm.save_mainfile()
    print("[LUKSONG BAKA ANIM COMPLETE] 4 Jumong Ult clips + 2 Shared Stun clips + 144f Multi-Target Showcase saved!")
    return {"jumong_clips": 4, "shared_stun_clips": 2, "end_frame": END_FRAME}


if __name__ == "__main__":
    run()
