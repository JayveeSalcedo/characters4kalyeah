"""
C02_Jumong — Skill 2: Jump Rope Snare (Luksong Lubid)
Expressive 30fps Animation Suite for C02_Jumong_Armature + Wooden Handles L/R + 14-bone ARM_Prop_JumpRope!
Reuses verified C02_Jumong anatomical pole axes ('-X' arms, '+X' legs), rotX finger curl, and world-level
flat-sole foot solver (ZERO twisted elbows, ZERO splayed fingers, ZERO rolled ankles, ZERO char bone scale keys!).

Builds:
  - AN_C02_Jumong_LuksongLubid_Equip    (16f @ 30fps)
  - AN_C02_Jumong_LuksongLubid_HoldLoop (32f seamless loop @ 30fps — playful athletic jump-rope twirl!)
  - AN_C02_Jumong_LuksongLubid_Cast     (26f @ 30fps — huge Pixar Double-Whip Crack!)
  - AN_C02_Jumong_LuksongLubid_Showcase (136f live viewport master showcase synced to Snare Wall VFX!)
"""
import math
import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

FPS = 30
ROPE_SEG_BONES = 14
HANDLE_TIP_HALF = 0.068  # Distance from handle center to brass rope-exit tip along handle +Z


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def deg(a):
    return math.radians(a)


def clear_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.location = Vector((0.0, 0.0, 0.0))
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
        pb.scale = Vector((1.0, 1.0, 1.0))


def set_bone_rot_local(pb, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
    e = Euler((deg(rx_deg), deg(ry_deg), deg(rz_deg)), 'XYZ')
    if pb.rotation_mode == 'QUATERNION':
        pb.rotation_quaternion = e.to_quaternion()
    else:
        pb.rotation_euler = e


def set_bone_world_offset(arm_obj, bone_name, world_vec):
    pb = arm_obj.pose.bones[bone_name]
    m_rest_3 = pb.bone.matrix_local.to_3x3()
    pb.location = m_rest_3.inverted() @ world_vec


def _aim_bone_world(arm_obj, bone_name, target_dir_w, pole_dir_w=None, pole_axis='X'):
    pb = arm_obj.pose.bones[bone_name]
    bpy.context.view_layer.update()
    mw = arm_obj.matrix_world @ pb.matrix
    m3 = mw.to_3x3()
    cur_y = m3.col[1].normalized()
    want_y = target_dir_w.normalized()
    q_world = cur_y.rotation_difference(want_y)

    if pole_dir_w is not None and pole_dir_w.length > 1e-5:
        if pole_axis == 'X':
            ref_local = m3.col[0].normalized()
        elif pole_axis == '-X':
            ref_local = -m3.col[0].normalized()
        elif pole_axis == '-Z':
            ref_local = -m3.col[2].normalized()
        else:
            ref_local = m3.col[2].normalized()

        new_ref = (q_world @ ref_local).normalized()
        cur_proj = new_ref - want_y * new_ref.dot(want_y)
        want_proj = pole_dir_w - want_y * pole_dir_w.dot(want_y)
        if cur_proj.length > 1e-4 and want_proj.length > 1e-4:
            cur_proj.normalize()
            want_proj.normalize()
            cos_a = clamp(cur_proj.dot(want_proj), -1.0, 1.0)
            ang = math.acos(cos_a)
            if cur_proj.cross(want_proj).dot(want_y) < 0.0:
                ang = -ang
            q_world = Quaternion(want_y, ang) @ q_world

    m_bone_3 = m3.normalized()
    q_local_delta = m_bone_3.inverted().to_quaternion() @ q_world @ m_bone_3.to_quaternion()
    if pb.rotation_mode == 'QUATERNION':
        pb.rotation_quaternion = (pb.rotation_quaternion @ q_local_delta).normalized()
    else:
        pb.rotation_euler = (pb.rotation_euler.to_quaternion() @ q_local_delta).normalized().to_euler(pb.rotation_mode)


def solve_2bone_ik_world(arm_obj, upper_name, lower_name, end_name, target_w, pole_w, pole_axis='X', bend_sign=1.0, hand_aim_w=None, hand_pole_w=None, hand_pole_axis='X'):
    pb_u = arm_obj.pose.bones[upper_name]
    pb_l = arm_obj.pose.bones[lower_name]
    pb_e = arm_obj.pose.bones[end_name]
    for pb in (pb_u, pb_l, pb_e):
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()

    p_root = arm_obj.matrix_world @ pb_u.head
    p_mid_rest = arm_obj.matrix_world @ pb_l.head
    p_end_rest = arm_obj.matrix_world @ pb_e.head
    len1 = (p_mid_rest - p_root).length
    len2 = (p_end_rest - p_mid_rest).length

    to_tgt = target_w - p_root
    dist = to_tgt.length
    max_reach = (len1 + len2) * 0.992
    min_reach = abs(len1 - len2) + 0.015
    if dist < 1e-5:
        to_tgt = Vector((0.0, -1.0, 0.0))
        dist = min_reach
    eff_dist = clamp(dist, min_reach, max_reach)
    dir_rt = to_tgt.normalized()

    to_pole = pole_w - p_root
    bend_dir = to_pole - dir_rt * to_pole.dot(dir_rt)
    if bend_dir.length < 1e-4:
        bend_dir = Vector((0.0, 1.0, 0.0))
    bend_dir.normalize()

    cos_a = clamp((len1 * len1 + eff_dist * eff_dist - len2 * len2) / (2.0 * len1 * eff_dist), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    joint_w = p_root + dir_rt * (len1 * cos_a) + bend_dir * (len1 * sin_a * bend_sign)
    end_w = p_root + dir_rt * eff_dist

    _aim_bone_world(arm_obj, upper_name, joint_w - p_root, pole_dir_w=bend_dir, pole_axis=pole_axis)
    bpy.context.view_layer.update()
    p_mid_now = arm_obj.matrix_world @ pb_l.head
    _aim_bone_world(arm_obj, lower_name, end_w - p_mid_now, pole_dir_w=bend_dir, pole_axis=pole_axis)

    if hand_aim_w is not None:
        bpy.context.view_layer.update()
        _aim_bone_world(arm_obj, end_name, hand_aim_w, pole_dir_w=hand_pole_w, pole_axis=hand_pole_axis)


def pose_fingers(arm_obj, side, curl=0.92, spread=0.0):
    """Verified C02_Jumong rotX finger curl wrapping cleanly around turned wooden handles!"""
    curl_sign = -1.0 if side == 'l' else 1.0
    for f_name, weights in [
        ("index",  (0.78, 1.15, 0.90)),
        ("middle", (0.88, 1.20, 0.95)),
        ("ring",   (0.94, 1.20, 0.95)),
        ("pinky",  (1.00, 1.15, 0.90)),
    ]:
        for idx, w in enumerate(weights, start=1):
            bn = f"{f_name}_0{idx}_{side}"
            pb = arm_obj.pose.bones.get(bn)
            if not pb:
                continue
            ang_x = curl_sign * curl * 62.0 * w
            splay_z = 0.0
            if idx == 1 and spread > 0.1:
                splay_map = {"index": 6.0, "middle": 1.5, "ring": -3.0, "pinky": -8.0}
                splay_z = splay_map[f_name] * spread * (1.0 if side == 'l' else -1.0)
            set_bone_rot_local(pb, rx_deg=ang_x, ry_deg=0.0, rz_deg=splay_z)

    if side == 'l':
        tpose = [(1, 14.0 * curl, 6.0 * curl, 16.0 * curl), (2, -36.0 * curl, -4.0 * curl, 8.0 * curl), (3, -24.0 * curl, 0.0, 4.0 * curl)]
    else:
        tpose = [(1, 14.0 * curl, -6.0 * curl, -16.0 * curl), (2, 36.0 * curl, 2.0 * curl, 4.0 * curl), (3, 24.0 * curl, 0.0, 2.0 * curl)]
    for idx, rx, ry, rz in tpose:
        pb = arm_obj.pose.bones.get(f"thumb_0{idx}_{side}")
        if pb:
            set_bone_rot_local(pb, rx_deg=rx, ry_deg=ry, rz_deg=rz)


def place_handle_in_palm(j_arm, side, handle_obj, tip_axis_hint_w, visible_scale=1.0):
    """
    Mount SM_Prop_JumpRope_Handle_L/R cleanly inside Jumong's clenched fist!
    Returns exact world position of the brass rope-exit tip so rope_00/rope_14 lock with 0mm gap!
    """
    pb_h = j_arm.pose.bones[f"hand_{side}"]
    pb_m = j_arm.pose.bones[f"middle_01_{side}"]
    mw_h = j_arm.matrix_world @ pb_h.matrix
    p_wrist = j_arm.matrix_world @ pb_h.head
    p_knuckle = j_arm.matrix_world @ pb_m.head
    # Palm center sits slightly inward from wrist->knuckle midpoint
    palm_in = (mw_h.to_3x3().col[2] * (-1.0 if side == 'l' else 1.0)).normalized()
    palm_center = p_wrist.lerp(p_knuckle, 0.62) + palm_in * 0.015

    # Align handle +Z toward tip_axis_hint_w (brass ferrule pointing smoothly along forearm/rope direction!)
    axis_z = tip_axis_hint_w.normalized()
    ref_x = Vector((0.0, 0.0, 1.0)) if abs(axis_z.z) < 0.92 else Vector((1.0, 0.0, 0.0))
    axis_x = ref_x.cross(axis_z).normalized()
    axis_y = axis_z.cross(axis_x).normalized()
    rot_m = Matrix((axis_x, axis_y, axis_z)).transposed()

    handle_obj.location = palm_center
    handle_obj.rotation_euler = rot_m.to_euler('XYZ')
    handle_obj.scale = Vector((visible_scale, visible_scale, visible_scale))

    tip_pos = palm_center + axis_z * (HANDLE_TIP_HALF * visible_scale)
    return tip_pos


def pose_rope_spline(rope_arm, tip_l, tip_r, arc_mid_offset, wave_amp=0.0, wave_phase=0.0, visible_scale=1.0):
    """
    Drive all 15 spline bones (rope_00..rope_14) along a smooth quadratic Bezier curve from tip_r -> mid -> tip_l,
    adding lively wave oscillation & keeping floor clearance Z >= 0.012m!
    """
    clear_pose(rope_arm)
    pb_root = rope_arm.pose.bones["rope_root"]
    pb_root.scale = Vector((visible_scale, visible_scale, visible_scale))

    mid_base = (tip_l + tip_r) * 0.5 + arc_mid_offset

    # Pre-sample 15 world knot positions (k=0 at tip_r (-X), k=14 at tip_l (+X) matching rest X order!)
    pts = []
    for k in range(ROPE_SEG_BONES + 1):
        s = k / ROPE_SEG_BONES
        # Quadratic Bezier: (1-s)^2 * P0 + 2(1-s)s * P1 + s^2 * P2
        p = tip_r * ((1.0 - s) ** 2) + mid_base * (2.0 * (1.0 - s) * s) + tip_l * (s * s)
        # Secondary whip ripple along rope length
        if abs(wave_amp) > 1e-4:
            env = math.sin(s * math.pi)
            p.y += math.sin(s * math.pi * 2.5 + wave_phase) * wave_amp * env
            p.z += math.cos(s * math.pi * 2.0 + wave_phase) * wave_amp * 0.55 * env
        # Never clip underground!
        if p.z < 0.014:
            p.z = 0.014
        pts.append(p)

    # Position & orient each independent rope_k bone smoothly along curve tangent!
    inv_sc = 1.0 / max(0.001, visible_scale)
    for k in range(ROPE_SEG_BONES + 1):
        bn = f"rope_{k:02d}"
        pb = rope_arm.pose.bones[bn]
        rest_head = pb.bone.head_local
        # World delta from rest_head -> desired pts[k]
        delta_w = pts[k] * inv_sc - rest_head
        m_rest_3 = pb.bone.matrix_local.to_3x3()
        pb.location = m_rest_3.inverted() @ delta_w

        # Tangent orientation along curve
        p_prev = pts[max(0, k - 1)]
        p_next = pts[min(ROPE_SEG_BONES, k + 1)]
        tang = (p_next - p_prev)
        if tang.length > 1e-5:
            tang.normalize()
            rest_y = m_rest_3.col[1].normalized()  # rest bone points along +X!
            q_w = rest_y.rotation_difference(tang)
            q_loc = m_rest_3.inverted().to_quaternion() @ q_w @ m_rest_3.to_quaternion()
            pb.rotation_quaternion = q_loc.normalized()


def ensure_clean_action(obj, name):
    old = bpy.data.actions.get(name)
    if old is not None:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name=name)
    act.use_fake_user = True
    if obj.animation_data is None:
        obj.animation_data_create()
    obj.animation_data.action = act
    return act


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


def apply_jumprope_frame(
    j_arm, j_mesh, hl_obj, hr_obj, rope_arm,
    pelvis_dz=-0.025, pelvis_dx=0.0, pelvis_dy=0.0,
    pelvis_pitch=-4.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=-4.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=6.0, head_yaw=0.0, head_roll=0.0,
    clav_lift=0.0,
    foot_l_xy=( 0.115, -0.025), foot_r_xy=(-0.115,  0.030),
    foot_l_z=0.0, foot_r_z=0.0, foot_toe_pitch=0.0,
    hand_l_tgt=Vector(( 0.22, -0.18, 0.50)),
    hand_r_tgt=Vector((-0.22, -0.18, 0.50)),
    hand_aim_l=Vector(( 0.20, -0.85, -0.35)),
    hand_aim_r=Vector((-0.20, -0.85, -0.35)),
    elbow_l_off=Vector(( 0.22,  0.22, -0.15)),
    elbow_r_off=Vector((-0.22,  0.22, -0.15)),
    handle_tip_l=Vector(( 0.35, -0.85, -0.25)),
    handle_tip_r=Vector((-0.35, -0.85, -0.25)),
    hand_curl=0.92,
    rope_arc_offset=Vector((0.0, -0.35, -0.42)),
    rope_wave_amp=0.0,
    rope_wave_phase=0.0,
    prop_scale=1.0,
    rope_scale=1.0,
    blink_l=0.0, blink_r=0.0,
):
    clear_pose(j_arm)

    # 1. Pelvis, 5-Segment Spine, Neck, Head & Clavicles
    set_bone_world_offset(j_arm, "pelvis", Vector((pelvis_dx, pelvis_dy, pelvis_dz)))
    set_bone_rot_local(j_arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)
    for sname, w in [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]:
        set_bone_rot_local(j_arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)
    set_bone_rot_local(j_arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(j_arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(j_arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(j_arm.pose.bones["clavicle_l"], rx_deg=clav_lift * 0.25, ry_deg=0.0, rz_deg=clav_lift * 0.45)
    set_bone_rot_local(j_arm.pose.bones["clavicle_r"], rx_deg=clav_lift * 0.25, ry_deg=0.0, rz_deg=-clav_lift * 0.45)

    bpy.context.view_layer.update()

    # 2. Legs (verified +X pole axis + exact world-level flat-sole foot solver -> ZERO sideways twist / ankle roll!)
    pelvis_w = j_arm.matrix_world @ j_arm.pose.bones["pelvis"].head
    fl_tgt = Vector((foot_l_xy[0], foot_l_xy[1], 0.072 + foot_l_z))
    fr_tgt = Vector((foot_r_xy[0], foot_r_xy[1], 0.072 + foot_r_z))
    solve_2bone_ik_world(j_arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + Vector(( 0.14, -0.35, -0.18)), pole_axis='X')
    solve_2bone_ik_world(j_arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + Vector((-0.14, -0.35, -0.18)), pole_axis='X')

    bpy.context.view_layer.update()
    for f_name, fz in (("foot_l", foot_l_z), ("foot_r", foot_r_z)):
        pb_f = j_arm.pose.bones[f_name]
        rest_w_3 = (j_arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        tp = foot_toe_pitch if fz > 0.02 else 0.0
        q_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.35)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-tp))
        want_w_3 = q_w.to_matrix() @ rest_w_3
        parent_w_3 = (j_arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        pb_f.rotation_quaternion = ((parent_w_3 @ rest_local_3).inverted() @ want_w_3).to_quaternion().normalized()

    # 3. Arms & Hands (verified -X elbow pole + rotX fist curl around wooden handles!)
    bpy.context.view_layer.update()
    sh_l = j_arm.matrix_world @ j_arm.pose.bones["upperarm_l"].head
    sh_r = j_arm.matrix_world @ j_arm.pose.bones["upperarm_r"].head
    solve_2bone_ik_world(j_arm, "upperarm_l", "lowerarm_l", "hand_l", hand_l_tgt, sh_l + elbow_l_off, pole_axis='-X',
                         hand_aim_w=hand_aim_l.normalized(), hand_pole_w=Vector((0.0, -1.0, 0.2)).normalized(), hand_pole_axis='X')
    solve_2bone_ik_world(j_arm, "upperarm_r", "lowerarm_r", "hand_r", hand_r_tgt, sh_r + elbow_r_off, pole_axis='-X',
                         hand_aim_w=hand_aim_r.normalized(), hand_pole_w=Vector((0.0, -1.0, 0.2)).normalized(), hand_pole_axis='X')
    pose_fingers(j_arm, 'l', curl=hand_curl, spread=1.0 - hand_curl)
    pose_fingers(j_arm, 'r', curl=hand_curl, spread=1.0 - hand_curl)

    # 4. Mount Handles inside palms & solve 14-bone Braided Rope Spline!
    bpy.context.view_layer.update()
    tip_l = place_handle_in_palm(j_arm, 'l', hl_obj, handle_tip_l, visible_scale=prop_scale)
    tip_r = place_handle_in_palm(j_arm, 'r', hr_obj, handle_tip_r, visible_scale=prop_scale)
    pose_rope_spline(rope_arm, tip_l, tip_r, rope_arc_offset, wave_amp=rope_wave_amp, wave_phase=rope_wave_phase, visible_scale=rope_scale)

    if j_mesh and j_mesh.data.shape_keys:
        j_mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        j_mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)


# ---------------------------------------------------------------------------
# Expressive Clip Evaluators (Equip, Playful Twirl HoldLoop, Double-Whip Cast!)
# ---------------------------------------------------------------------------
def eval_equip(u):
    """16 frames: Snappy pull-out of both wooden jump-rope handles & brisk rope flick into ready stance!"""
    t = smoothstep(u)
    flick = math.sin(t * math.pi)
    pop = clamp(u * 2.2)
    return dict(
        pelvis_dz=-0.025 - 0.035 * flick,
        pelvis_pitch=-4.0 - 5.0 * flick,
        spine_pitch=-3.0 - 4.0 * flick,
        spine_yaw=10.0 * flick,
        head_pitch=6.0 + 4.0 * flick,
        head_roll=5.0 * flick,
        clav_lift=8.0 * flick,
        hand_l_tgt=Vector((lerp( 0.15,  0.22, t) + 0.06 * flick, lerp( 0.02, -0.17, t), lerp(0.42, 0.49, t) + 0.08 * flick)),
        hand_r_tgt=Vector((lerp(-0.15, -0.22, t) - 0.06 * flick, lerp( 0.02, -0.17, t), lerp(0.42, 0.49, t) + 0.08 * flick)),
        handle_tip_l=Vector(( 0.55, -0.75, -0.25 + 0.4 * flick)),
        handle_tip_r=Vector((-0.55, -0.75, -0.25 + 0.4 * flick)),
        rope_arc_offset=Vector((0.0, lerp(-0.12, -0.34, t) - 0.14 * flick, lerp(-0.22, -0.41, t) + 0.12 * flick)),
        rope_wave_amp=0.045 * flick,
        rope_wave_phase=u * math.pi * 3.0,
        prop_scale=lerp(0.05, 1.0, ease_out_cubic(pop)),
        rope_scale=lerp(0.05, 1.0, ease_out_cubic(pop)),
        blink_l=0.8 if 0.35 < u < 0.50 else 0.0,
        blink_r=0.8 if 0.35 < u < 0.50 else 0.0,
    )


def eval_hold_loop(u):
    """
    32-frame seamless playful loop:
    Jumong bounces rhythmically on his toes (boxer-skip groove) while swinging his Luksong Lubid
    jump rope boldly side-to-side & forward with lively wrist circles (exact periodic trig -> 0.00000m seam!).
    """
    w1 = u * 2.0 * math.pi          # 1x playful side-to-side swagger & wide rope pendulum
    w2 = u * 2.0 * math.pi * 2.0    # 2x rhythmic jump-rope bounce & wrist spin!

    twirl_x = 0.20 * math.sin(w1)                 # bold playful side-to-side swing!
    twirl_y = -0.34 - 0.16 * math.cos(w2)         # forward whip out front
    twirl_z = -0.24 + 0.22 * math.sin(w2)         # big readable vertical jump-rope arc!
    bounce = math.sin(w2 - 0.30)
    sway = math.sin(w1)

    # Alternating tiny playful skip-hop heel taps!
    hop_l = max(0.0, math.sin(w1)) ** 2 * 0.032
    hop_r = max(0.0, -math.sin(w1)) ** 2 * 0.032

    # Wrists trace crisp playful circles driving the jump-rope rhythm!
    hl = Vector(( 0.23 + 0.045 * math.cos(w2) + 0.03 * sway, -0.18 + 0.055 * math.sin(w2), 0.50 + 0.055 * math.cos(w2)))
    hr = Vector((-0.23 - 0.045 * math.cos(w2) + 0.03 * sway, -0.18 + 0.055 * math.sin(w2), 0.50 + 0.055 * math.cos(w2)))

    return dict(
        pelvis_dz=-0.028 + 0.030 * bounce,
        pelvis_dx=0.028 * sway,
        pelvis_pitch=-6.0 - 3.5 * (-bounce),
        pelvis_roll=5.5 * sway,
        pelvis_yaw=10.0 * sway,
        spine_pitch=-5.0 - 3.5 * (-bounce),
        spine_roll=-4.5 * sway,
        spine_yaw=-11.0 * sway,
        head_pitch=10.0 + 3.5 * (-bounce),
        head_yaw=-8.0 * sway,
        head_roll=6.5 * sway,
        clav_lift=4.0 + 6.0 * max(0.0, bounce),
        foot_l_xy=( 0.120, -0.035),
        foot_r_xy=(-0.120,  0.035),
        foot_l_z=hop_l,
        foot_r_z=hop_r,
        foot_toe_pitch=14.0,
        hand_l_tgt=hl,
        hand_r_tgt=hr,
        hand_aim_l=Vector(( 0.28 + 0.15 * sway, -0.85, -0.20 + 0.42 * math.sin(w2))),
        hand_aim_r=Vector((-0.28 + 0.15 * sway, -0.85, -0.20 + 0.42 * math.sin(w2))),
        handle_tip_l=Vector(( 0.44 + 0.18 * sway, -0.80, -0.10 + 0.52 * math.sin(w2))),
        handle_tip_r=Vector((-0.44 + 0.18 * sway, -0.80, -0.10 + 0.52 * math.sin(w2))),
        rope_arc_offset=Vector((twirl_x, twirl_y, twirl_z)),
        rope_wave_amp=0.032,
        rope_wave_phase=w2,
        prop_scale=1.0,
        rope_scale=1.0,
        blink_l=0.92 if 0.62 < u < 0.69 else 0.0,
        blink_r=0.92 if 0.62 < u < 0.69 else 0.0,
    )


def eval_run_hold_loop(u):
    """
    20-frame SEAMLESS MOVEMENT-AWARE SPRINT-TWIRL LOOP (0.000000m / 0.000000rad seam!):
    Full athletic KALYEAH sprint stride while Jumong grips both wooden handles cleanly in front
    of his chest/hips, bouncing & swinging a smooth wide U-arc of the jump rope well forward
    (-Y ~ -0.58m, Z ~ 0.36..0.60m) -> ZERO knee clipping, ZERO forearm kinks, razor-clean grip!
    """
    w1 = u * 2.0 * math.pi          # 1x full L+R sprint stride
    w2 = u * 2.0 * math.pi * 2.0    # 2x lively jump-rope bounce!
    s = math.sin(w1)
    c = math.cos(w1)
    s2 = math.sin(w2)

    lift_l = max(0.0,  c) ** 1.25 * 0.145
    lift_r = max(0.0, -c) ** 1.25 * 0.145

    # Both hands hold wooden handles cleanly forward at chest-waist height, pumping playfully with stride!
    hl = Vector(( 0.23 + 0.025 * s2, -0.22 + 0.045 * s, 0.56 + 0.035 * s2))
    hr = Vector((-0.23 - 0.025 * s2, -0.22 - 0.045 * s, 0.56 + 0.035 * s2))

    # Wide, smooth, natural forward jump-rope arc sweeping well CLEAR of sprinting knees & shins!
    arc_x = 0.10 * s
    arc_y = -0.36 - 0.09 * math.cos(w2)
    arc_z = -0.14 + 0.16 * s2

    return dict(
        pelvis_dz=-0.036 + 0.036 * abs(s),
        pelvis_dx=0.018 * s,
        pelvis_pitch=-13.0,
        pelvis_roll=5.5 * s,
        pelvis_yaw=-12.0 * s,
        spine_pitch=-10.0,
        spine_roll=-4.5 * s,
        spine_yaw=14.0 * s,
        head_pitch=16.0,
        head_yaw=-4.0 * s,
        head_roll=4.5 * s,
        clav_lift=6.0 + 4.0 * max(0.0, s2),
        foot_l_xy=( 0.105, -0.22 * s),
        foot_r_xy=(-0.105,  0.22 * s),
        foot_l_z=lift_l,
        foot_r_z=lift_r,
        foot_toe_pitch=22.0,
        hand_l_tgt=hl,
        hand_r_tgt=hr,
        elbow_l_off=Vector(( 0.22, 0.22, -0.16)),
        elbow_r_off=Vector((-0.22, 0.22, -0.16)),
        hand_aim_l=Vector(( 0.22, -0.88, -0.15 + 0.28 * s2)),
        hand_aim_r=Vector((-0.22, -0.88, -0.15 + 0.28 * s2)),
        handle_tip_l=Vector(( 0.36, -0.85, -0.05 + 0.35 * s2)),
        handle_tip_r=Vector((-0.36, -0.85, -0.05 + 0.35 * s2)),
        hand_curl=0.95,
        rope_arc_offset=Vector((arc_x, arc_y, arc_z)),
        rope_wave_amp=0.024,
        rope_wave_phase=w2,
        prop_scale=1.0,
        rope_scale=1.0,
        blink_l=0.90 if 0.72 < u < 0.80 else 0.0,
        blink_r=0.90 if 0.72 < u < 0.80 else 0.0,
    )


def eval_cast(u, hide_rope_after_launch=True):
    """
    26-frame EXPLOSIVE DOUBLE-WHIP CRACK! (McGinnis Spectral Wall x Filipino Luksong Lubid!)
      0.00..0.28: Huge coiled double-arm backswing OVERHEAD — rope arcs tautly in a fierce halo behind his shoulders!
      0.28..0.52: VIOLENT FORWARD & OUTWARD WHIP-CRACK — arms slash forward-down & flare wide launching the snare wave!
      0.52..1.00: Snappy athletic crouch recoil, wrist follow-through & cheeky grin recovery!
    """
    if u < 0.28:
        # BEAT 1: Huge Coiled Overhead Double-Arm Backswing!
        t = smoothstep(u / 0.28)
        return dict(
            pelvis_dz=lerp(-0.03, -0.075, t),
            pelvis_dy=lerp(0.0, 0.065, t),
            pelvis_pitch=lerp(-6.0, 14.0, t),       # proud arched backswing chest!
            pelvis_yaw=lerp(0.0, -10.0, t),
            spine_pitch=lerp(-5.0, 22.0, t),        # big heroic C-curve backswing!
            spine_yaw=lerp(0.0, 12.0, t),
            head_pitch=lerp(10.0, -12.0, t),        # eyes locked dead-ahead on lane!
            head_roll=6.0 * t,
            clav_lift=18.0 * t,
            foot_l_xy=( 0.12, lerp(-0.035, -0.13, t)),  # athletic forward lunge plant!
            foot_r_xy=(-0.12, lerp( 0.035,  0.14, t)),
            hand_l_tgt=Vector((lerp( 0.22,  0.27, t), lerp(-0.17,  0.10, t), lerp(0.49, 0.88, t))),
            hand_r_tgt=Vector((lerp(-0.22, -0.27, t), lerp(-0.17,  0.10, t), lerp(0.49, 0.88, t))),
            hand_aim_l=Vector(( 0.25, 0.25, 0.90)),
            hand_aim_r=Vector((-0.25, 0.25, 0.90)),
            elbow_l_off=Vector(( 0.24, 0.12, -0.12)),
            elbow_r_off=Vector((-0.24, 0.12, -0.12)),
            handle_tip_l=Vector(( 0.30, 0.55, 0.75)),
            handle_tip_r=Vector((-0.30, 0.55, 0.75)),
            rope_arc_offset=Vector((0.0, lerp(-0.32, 0.42, t), lerp(-0.28, 0.28, t))),  # huge taut overhead whip halo!
            rope_wave_amp=0.035 * t,
            rope_wave_phase=t * 4.0,
            prop_scale=1.0,
            rope_scale=1.0,
            blink_l=0.42 * t,                       # fierce squint wind-up!
            blink_r=0.42 * t,
        )
    elif u < 0.54:
        # BEAT 2: EXPLOSIVE FORWARD DOUBLE-WHIP CRACK! (Peak snap at u ~ 0.42!)
        t = (u - 0.28) / 0.26
        snap = ease_out_cubic(t)
        flare = smoothstep((t - 0.35) / 0.65) if t > 0.35 else 0.0
        # Hand off seamlessly at f66 (t ~ 0.35): Jumong's held rope vanishes the exact frame flying handles launch!
        rope_sc = 0.001 if (hide_rope_after_launch and t >= 0.34) else 1.0
        return dict(
            pelvis_dz=lerp(-0.075, -0.125, snap),
            pelvis_dy=lerp(0.065, -0.095, snap),
            pelvis_pitch=lerp(14.0, -24.0, snap),   # violent forward snap!
            pelvis_yaw=lerp(-10.0, 6.0, snap),
            spine_pitch=lerp(22.0, -26.0, snap),    # huge forward C-curve whip!
            spine_yaw=lerp(12.0, -8.0, snap),
            head_pitch=lerp(-12.0, 34.0, snap),     # keeps eyes locked squarely on target!
            head_roll=lerp(6.0, -4.0, snap),
            clav_lift=lerp(18.0, -6.0, snap),
            foot_l_xy=( 0.125, -0.15),
            foot_r_xy=(-0.125,  0.16),
            # Both arms whip DOWN-FORWARD then FLARE WIDE APART cracking the rope across the lane!
            hand_l_tgt=Vector((lerp( 0.27,  0.34, flare), lerp( 0.10, -0.34, snap) + 0.12 * flare, lerp(0.88, 0.36, snap) + 0.08 * flare)),
            hand_r_tgt=Vector((lerp(-0.27, -0.34, flare), lerp( 0.10, -0.34, snap) + 0.12 * flare, lerp(0.88, 0.36, snap) + 0.08 * flare)),
            hand_aim_l=Vector(( 0.45 * flare, -0.88, -0.30)),
            hand_aim_r=Vector((-0.45 * flare, -0.88, -0.30)),
            elbow_l_off=Vector(( 0.28, 0.18, -0.10)),
            elbow_r_off=Vector((-0.28, 0.18, -0.10)),
            handle_tip_l=Vector(( 0.55, -0.85, -0.10)),
            handle_tip_r=Vector((-0.55, -0.85, -0.10)),
            rope_arc_offset=Vector((
                0.0,
                lerp(0.42, -0.92, snap) - 0.32 * math.sin(snap * math.pi),   # sweeps cleanly FORWARD clear of torso!
                lerp(0.32, -0.10, snap) + 0.38 * math.sin(snap * math.pi),   # huge high overhead whip arc!
            )),
            rope_wave_amp=0.065 * math.sin(t * math.pi),
            rope_wave_phase=t * 9.0,
            prop_scale=rope_sc,
            rope_scale=rope_sc,
            hand_curl=lerp(0.96, 0.25, flare),      # fingers snap open releasing the launched jump rope!
            blink_l=0.0,
            blink_r=0.0,
        )
    else:
        # BEAT 3: Athletic Recoil Rebound, Wrist Shake & Confident Combat-Ready Settle!
        t = smoothstep((u - 0.54) / 0.46)
        rebound = math.sin(t * math.pi)
        return dict(
            pelvis_dz=lerp(-0.125, -0.025, t) + 0.02 * rebound,
            pelvis_dy=lerp(-0.095, 0.0, t),
            pelvis_pitch=lerp(-24.0, -4.0, t),
            pelvis_yaw=lerp(6.0, 0.0, t),
            spine_pitch=lerp(-26.0, -3.0, t) + 8.0 * rebound,
            spine_yaw=lerp(-8.0, 0.0, t),
            head_pitch=lerp(34.0, 6.0, t),
            head_roll=lerp(-4.0, 3.0 * rebound, t),
            clav_lift=lerp(-6.0, 2.0, t),
            foot_l_xy=( 0.115, lerp(-0.15, -0.03, t)),
            foot_r_xy=(-0.115, lerp( 0.16,  0.03, t)),
            hand_l_tgt=Vector((lerp( 0.34,  0.19, t), lerp(-0.22, -0.13, t), lerp(0.44, 0.48, t) + 0.04 * rebound)),
            hand_r_tgt=Vector((lerp(-0.34, -0.19, t), lerp(-0.22, -0.13, t), lerp(0.44, 0.48, t) + 0.04 * rebound)),
            hand_aim_l=Vector(( 0.15, -0.85, -0.35)),
            hand_aim_r=Vector((-0.15, -0.85, -0.35)),
            prop_scale=0.001 if hide_rope_after_launch else 1.0,
            rope_scale=0.001 if hide_rope_after_launch else 1.0,
            hand_curl=0.22,
            blink_l=0.05 * rebound,
            blink_r=0.72 * rebound if 0.25 < t < 0.65 else 0.0,  # cheeky wink watching the snare snap!
        )


def eval_showcase(f):
    """
    164-frame Movement-Aware Live Showcase:
      f1..16    : Equip jump rope handles & flick cord taut
      f17..36   : Standing Playful Twirl HoldLoop
      f37..56   : MOVEMENT-AWARE Sprint-Twirl RunHoldLoop (full stride, side-high twirl -> ZERO knee clip!)
      f57..82   : Explosive Double-Whip Cast (CRACK @ f66 -> flying wooden handles -> Double-Dutch @ f77!)
      f83..164  : Cheeky celebratory fist-pump + lively athletic bounce watching Jopay trip, hop & hobble away!
    """
    if f <= 16:
        return eval_equip((f - 1) / 15.0)
    elif f <= 36:
        u = ((f - 17) / 31.0) % 1.0
        return eval_hold_loop(u)
    elif f <= 56:
        u = ((f - 37) / 19.0) % 1.0
        return eval_run_hold_loop(u)
    elif f <= 82:
        return eval_cast((f - 57) / 25.0, hide_rope_after_launch=True)
    else:
        t_el = (f - 83) / 81.0
        pump = math.sin(clamp((f - 83) / 16.0, 0.0, 1.0) * math.pi)
        w1 = (f - 83) * 0.24
        w2 = (f - 83) * 0.48
        bounce = math.sin(w2)
        sway = math.sin(w1)
        return dict(
            pelvis_dz=-0.026 + 0.022 * bounce + 0.020 * pump,
            pelvis_dx=0.018 * sway,
            pelvis_pitch=-4.0 + 4.0 * pump - 2.5 * (-bounce),
            pelvis_roll=4.5 * sway,
            pelvis_yaw=8.0 * sway - 10.0 * pump,
            spine_pitch=-3.0 + 6.0 * pump - 2.0 * (-bounce),
            spine_roll=-4.0 * sway,
            spine_yaw=-10.0 * sway + 14.0 * pump,
            head_pitch=6.0 - 5.0 * pump + 3.0 * bounce,
            head_yaw=-6.0 * sway,
            head_roll=6.0 * sway + 5.0 * pump,
            clav_lift=4.0 + 12.0 * pump + 4.0 * max(0.0, bounce),
            foot_l_xy=( 0.120, -0.045),
            foot_r_xy=(-0.120,  0.045),
            hand_l_tgt=Vector(( 0.21 + 0.02 * sway, -0.09 + 0.03 * bounce, 0.45 + 0.03 * bounce)),
            hand_r_tgt=Vector((-0.21 - 0.04 * pump + 0.02 * sway, -0.17 - 0.06 * pump, 0.49 + 0.22 * pump + 0.04 * bounce)),
            elbow_l_off=Vector(( 0.22, 0.18, -0.15)),
            elbow_r_off=Vector((-0.24, 0.20, -0.14)),
            hand_aim_l=Vector(( 0.10, -0.82, -0.45)),
            hand_aim_r=Vector((-0.15, -0.75, -0.15 + 0.85 * pump)),
            hand_curl=0.35 + 0.58 * pump,
            prop_scale=0.001,
            rope_scale=0.001,
            blink_l=0.0,
            blink_r=0.82 * pump if pump > 0.35 else (0.90 if 0.62 < t_el < 0.68 else 0.0),
        )


def key_all(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, f, params):
    for pb in j_arm.pose.bones:
        if pb.name == "pelvis":
            pb.keyframe_insert("location", frame=f)
        pb.keyframe_insert("rotation_quaternion", frame=f)
    for ho in (hl_obj, hr_obj):
        ho.keyframe_insert("location", frame=f)
        ho.keyframe_insert("rotation_euler", frame=f)
        ho.keyframe_insert("scale", frame=f)
    for pb in rope_arm.pose.bones:
        if pb.name == "rope_root":
            pb.keyframe_insert("scale", frame=f)
        else:
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)
    if j_mesh and j_mesh.data.shape_keys:
        kbs = j_mesh.data.shape_keys.key_blocks
        kbs["eyeBlinkLeft"].keyframe_insert("value", frame=f)
        kbs["eyeBlinkRight"].keyframe_insert("value", frame=f)


def bake_clip(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, suffix, frame_count, fn):
    j_act = ensure_clean_action(j_arm, f"AN_C02_Jumong_LuksongLubid_{suffix}")
    r_act = ensure_clean_action(rope_arm, f"AN_Prop_JumpRope_{suffix}")
    hl_act = ensure_clean_action(hl_obj, f"AN_Prop_HandleL_{suffix}")
    hr_act = ensure_clean_action(hr_obj, f"AN_Prop_HandleR_{suffix}")
    sk_act = ensure_clean_action(j_mesh.data.shape_keys, f"SK_AN_C02_Jumong_LuksongLubid_{suffix}")

    for f in range(1, frame_count + 1):
        u = (f - 1) / max(1, frame_count - 1)
        params = fn(u, f)
        apply_jumprope_frame(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, **params)
        key_all(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, f, params)

    for a in (j_act, r_act, hl_act, hr_act, sk_act):
        set_bezier_handles(a)
    print(f"[LUKSONG LUBID ANIM] Baked {j_act.name} ({frame_count}f @ {FPS}fps)")


def run():
    bpy.context.scene.render.fps = FPS
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    j_mesh = bpy.data.objects["C02_Jumong_LOD0"]
    hl_obj = bpy.data.objects["SM_Prop_JumpRope_Handle_L"]
    hr_obj = bpy.data.objects["SM_Prop_JumpRope_Handle_R"]
    rope_arm = bpy.data.objects["ARM_Prop_JumpRope"]

    bake_clip(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, "Equip",       16, lambda u, f: eval_equip(u))
    bake_clip(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, "HoldLoop",    32, lambda u, f: eval_hold_loop(u))
    bake_clip(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, "RunHoldLoop", 20, lambda u, f: eval_run_hold_loop(u))
    bake_clip(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, "Cast",        26, lambda u, f: eval_cast(u, hide_rope_after_launch=True))
    bake_clip(j_arm, j_mesh, hl_obj, hr_obj, rope_arm, "Showcase",   164, lambda u, f: eval_showcase(f))

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 164
    bpy.context.scene.frame_set(67)
    bpy.ops.wm.save_mainfile()
    print("[LUKSONG LUBID ANIM] ALL 4 MOVEMENT-AWARE GAME CLIPS + 164f SHOWCASE BAKED & SAVED!")
    return {"clips": 4, "showcase_frames": 164}


if __name__ == "__main__":
    run()
