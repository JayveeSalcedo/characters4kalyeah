"""
C02_Jumong — Skill 1: Sack Race Dash (Karera ng Sako)
Expressive 30fps Pixar/Overwatch/Valorant Animation Suite for C02_Jumong_Armature + ARM_Prop_Sako.
Builds:
  - 6 Game-Ready In-Place Unity Clips (Prime, PrimeIdle loop, DashFwd, DashLeft, DashRight, DashBack)
    for BOTH C02_Jumong_Armature and ARM_Prop_Sako (plus SM_Prop_Sako shape keys + C02_Jumong eye blinks!)
  - 1 Live Viewport Master Showcase Sequence (Frames 1..150, with real travel on stage)
Strictly zero bone scale keyframes on character armature (game-ready animation skill rule).
Uses exact analytic 2-bone IK in world space so hands clench the live gathered sack ears with 0mm drift
and feet stay tucked cleanly inside the burlap sack without clipping!
"""
import math
import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

FPS = 30


# ---------------------------------------------------------------------------
# Math & Easing Helpers
# ---------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return a.lerp(b, t)


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t):
    t = clamp(t)
    return t ** 3


def ease_out_back(t, s=1.45):
    t = clamp(t) - 1.0
    return 1.0 + t * t * ((s + 1.0) * t + s)


def deg(a):
    return math.radians(a)


# ---------------------------------------------------------------------------
# Rig Axis & Analytic 2-Bone World-Space IK Utilities (Blender 5.3 Safe!)
# ---------------------------------------------------------------------------
def clear_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.location = Vector((0.0, 0.0, 0.0))
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
        pb.scale = Vector((1.0, 1.0, 1.0))


def set_bone_rot_local(pb, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
    """Set pose bone local rotation cleanly (supports both QUATERNION and XYZ)."""
    e = Euler((deg(rx_deg), deg(ry_deg), deg(rz_deg)), 'XYZ')
    if pb.rotation_mode == 'QUATERNION':
        pb.rotation_quaternion = e.to_quaternion()
    else:
        pb.rotation_euler = e


def set_bone_world_offset(arm_obj, bone_name, world_vec):
    """Convert desired world-space delta Vector into bone's local pose space accurately."""
    pb = arm_obj.pose.bones[bone_name]
    m_rest_3 = pb.bone.matrix_local.to_3x3()
    pb.location = m_rest_3.inverted() @ world_vec


def set_pelvis_world_offset(arm_obj, world_dx, world_dy, world_dz):
    """Convert desired world delta (dx, dy, dz) into pelvis local location accurately!"""
    set_bone_world_offset(arm_obj, "pelvis", Vector((world_dx, world_dy, world_dz)))


def _aim_bone_world(arm_obj, bone_name, target_dir_w, pole_dir_w=None, pole_axis='X'):
    """
    Rotate a single pose bone so its local +Y axis aligns with target_dir_w (world),
    and align the specified bone local axis ('X', '-X', 'Z', '-Z') smoothly toward pole_dir_w!
    Using the bone's TRUE anatomical pole axis ('X' for thighs/calves, '-X' for upper/lower arms)
    guarantees ZERO axial candy-wrapper twist on elbows, wrists, thighs, and ankles!
    """
    pb = arm_obj.pose.bones[bone_name]
    bpy.context.view_layer.update()

    mw = arm_obj.matrix_world @ pb.matrix
    m3 = mw.to_3x3()
    cur_y = m3.col[1].normalized()
    want_y = target_dir_w.normalized()

    # Shortest-arc world rotation from cur_y -> want_y
    q_world = cur_y.rotation_difference(want_y)

    # Align chosen local axis cleanly toward pole_dir_w around want_y!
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
            q_roll = Quaternion(want_y, ang)
            q_world = q_roll @ q_world

    # Convert world delta rotation into bone's local pose space
    m_bone_3 = m3.normalized()
    q_local_delta = m_bone_3.inverted().to_quaternion() @ q_world @ m_bone_3.to_quaternion()
    if pb.rotation_mode == 'QUATERNION':
        pb.rotation_quaternion = (pb.rotation_quaternion @ q_local_delta).normalized()
    else:
        q = (pb.rotation_euler.to_quaternion() @ q_local_delta).normalized()
        pb.rotation_euler = q.to_euler(pb.rotation_mode)


def solve_2bone_ik_world(arm_obj, upper_name, lower_name, end_name, target_w, pole_w, pole_axis='X', bend_sign=1.0, hand_aim_w=None, hand_pole_w=None, hand_pole_axis='X'):
    """
    Analytic 2-bone world-space IK solver for Jumong's arms & legs with TRUE anatomical pole axes!
      - Legs (thigh/calf): pole_axis='X'  (local +X points forward -Y -> ZERO leg/foot twist!)
      - Arms (upper/lower): pole_axis='-X' (local -X points toward back of elbow -> ZERO elbow twist!)
    """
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


def pose_fingers(arm_obj, side, curl=0.0, spread=0.0):
    """
    Anatomically accurate finger curl verified against AN_C02_Jumong_ShootHold & Reload:
      - C02_Jumong finger curl is strictly on local rotX (NEGATIVE on left _l, POSITIVE on right _r)!
      - Zero sideways Z-scissoring!
    """
    curl_sign = -1.0 if side == 'l' else 1.0
    for f_name, weights in [
        ("index",  (0.75, 1.10, 0.85)),
        ("middle", (0.85, 1.15, 0.90)),
        ("ring",   (0.92, 1.15, 0.90)),
        ("pinky",  (0.98, 1.10, 0.85)),
    ]:
        for idx, w in enumerate(weights, start=1):
            bn = f"{f_name}_0{idx}_{side}"
            pb = arm_obj.pose.bones.get(bn)
            if not pb:
                continue
            ang_x = curl_sign * curl * 56.0 * w
            # Subtle natural splay only when hand is wide open (curl near 0)
            splay_z = 0.0
            if idx == 1 and spread > 0.1:
                splay_map = {"index": 6.0, "middle": 1.5, "ring": -3.0, "pinky": -8.0}
                splay_z = splay_map[f_name] * spread * (1.0 if side == 'l' else -1.0)
            set_bone_rot_local(pb, rx_deg=ang_x, ry_deg=0.0, rz_deg=splay_z)

    # Natural thumb opposition wrapping against the burlap cloth (verified from ShootHold/Reload!)
    if side == 'l':
        thumb_pose = [
            (1,  12.0 * curl,   4.0 * curl,  14.0 * curl),
            (2, -32.0 * curl,  -4.0 * curl,   8.0 * curl),
            (3, -24.0 * curl,   0.0,          4.0 * curl),
        ]
    else:
        thumb_pose = [
            (1,  12.0 * curl,  -6.0 * curl, -14.0 * curl),
            (2,  32.0 * curl,   2.0 * curl,   4.0 * curl),
            (3,  24.0 * curl,   0.0,          2.0 * curl),
        ]
    for idx, rx, ry, rz in thumb_pose:
        pb = arm_obj.pose.bones.get(f"thumb_0{idx}_{side}")
        if pb:
            set_bone_rot_local(pb, rx_deg=rx, ry_deg=ry, rz_deg=rz)


def keyframe_armature_pose(arm_obj, frame, bone_names=None, key_sako_scale=False):
    if bone_names is None:
        bone_names = [pb.name for pb in arm_obj.pose.bones]
    for bn in bone_names:
        pb = arm_obj.pose.bones.get(bn)
        if pb is None:
            continue
        if bn in ("pelvis", "root", "sako_root", "sako_base", "sako_grip_l", "sako_grip_r"):
            pb.keyframe_insert(data_path="location", frame=frame)
        if key_sako_scale and bn == "sako_root":
            pb.keyframe_insert(data_path="scale", frame=frame)
        if pb.rotation_mode == 'QUATERNION':
            pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        else:
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)


def keyframe_shape_keys(mesh_obj, frame, values_dict):
    if not mesh_obj or not mesh_obj.data.shape_keys:
        return
    kbs = mesh_obj.data.shape_keys.key_blocks
    for kname, val in values_dict.items():
        kb = kbs.get(kname)
        if kb is not None:
            kb.value = float(val)
            kb.keyframe_insert(data_path="value", frame=frame)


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
    """Smooth Pixar Bezier spline handles on all curves (never stiff linear!)."""
    if action is None:
        return
    # Blender 5.x Layered Action compatibility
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
# Unified Expressive Sack-Race Frame Evaluator
# ---------------------------------------------------------------------------
def apply_sack_race_state(
    j_arm, j_mesh, s_arm, s_mesh,
    # World root travel offset (0 for in-place Unity clips, animated for Blender Showcase!)
    travel_xy=Vector((0.0, 0.0)),
    # Pelvis & Spine Expressive Params
    pelvis_dz=0.0,          # vertical jump (+) or squat (-) relative to standing pelvis (0.49m)
    pelvis_dy=0.0,          # local fore/aft pelvic shift (-Y forward)
    pelvis_dx=0.0,          # local lateral shift (+X left)
    pelvis_pitch=0.0,       # deg: negative = lean forward (-Y), positive = lean back
    pelvis_roll=0.0,        # deg: bank left/right
    pelvis_yaw=0.0,         # deg: athletic hip twist
    spine_pitch=0.0,        # total chest C-curve bend forward (<0) or proud arch (>0)
    spine_roll=0.0,         # total lateral ribcage C-curve
    spine_yaw=0.0,          # counter-twist chest
    head_pitch=0.0,         # positive = look UP / ahead compensating forward lean!
    head_yaw=0.0,           # eager glance left/right
    head_roll=0.0,          # playful head tilt
    clav_lift=0.0,          # shoulder shrug (+ = shrugging up yanking sack!)
    # Legs inside (or jumping into) sack
    feet_z=0.0,             # height of feet above ground (0.0 = planted on floor!)
    feet_spread_x=0.056,    # compact side-by-side inside sack!
    feet_offset_y=-0.015,   # fore/aft foot placement relative to travel_xy
    feet_tilt_x=0.0,        # lateral kick shift inside sack for L/R dash!
    knee_fwd_bias=-0.35,    # knees point forward (-Y)
    foot_toe_pitch=0.0,     # point toes down on aerial hop!
    # Sack Pose & Secondary Cloth Params
    in_sack_lock=True,               # When True: sack bottom tracks feet & rim accordions cleanly to Jumong's waist!
    sack_pos_offset=Vector((0.0, 0.0, 0.0)),
    sack_rot_deg=(0.0, 0.0, 0.0),    # extra artistic lag/whip on top of feet->waist alignment!
    sack_mid_bend=(0.0, 0.0, 0.0),   # mid cloth lag/curve
    sack_rim_bend=(0.0, 0.0, 0.0),   # rim cloth pull/flutter
    sack_corner_whip=(0.0, 0.0),     # (back_whip_deg, flare_up_deg) on floppy bottom corners!
    sack_flap_flutter=0.0,           # front/back rim flutter deg
    sack_grip_pull_z=0.0,            # hands yanking cloth ears UP (+) or dipping (-)
    sack_scale=Vector((1.0, 1.0, 1.0)),  # sako_root scale (for open-pop / eject vanish in showcase)
    sack_squash_sk=0.0,              # Sako_SquashWide shape key 0..1
    sack_billow_sk=0.0,              # Sako_AirBillow shape key 0..1
    # Hand Grip Mode
    hands_grip_sack=True,
    hand_curl=0.88,
    free_hand_l_target=None,
    free_hand_r_target=None,
    elbow_flare=0.22,
    # Facial Blink Attitude
    blink_l=0.0,
    blink_r=0.0,
):
    """Evaluate ONE full expressive frame across Jumong + Sako + Shape Keys with analytic IK."""
    clear_pose(j_arm)
    clear_pose(s_arm)

    # 1. Pose Jumong Pelvis, 5-Segment Spine C-Curve, Neck, Head & Clavicles FIRST!
    set_pelvis_world_offset(j_arm, travel_xy.x + pelvis_dx, travel_xy.y + pelvis_dy, pelvis_dz)
    set_bone_rot_local(j_arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)

    # Distribute C-curve gracefully across all 5 spine joints (weighted heavier in mid/upper chest!)
    sp_weights = [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]
    for sname, w in sp_weights:
        set_bone_rot_local(j_arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)

    # Neck + Head counter-pitch & expressive attitude
    set_bone_rot_local(j_arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(j_arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(j_arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)

    # Natural athletic clavicles (subtle shrug only, NEVER jammed into ears!)
    set_bone_rot_local(j_arm.pose.bones["clavicle_l"], rx_deg=clav_lift * 0.25, ry_deg=0.0, rz_deg=clav_lift * 0.45)
    set_bone_rot_local(j_arm.pose.bones["clavicle_r"], rx_deg=clav_lift * 0.25, ry_deg=0.0, rz_deg=-clav_lift * 0.45)

    bpy.context.view_layer.update()

    # 2. Analytic 2-Bone Leg IK — feet tucked cleanly side-by-side inside the sack!
    foot_joint_z = 0.072 + feet_z
    base_xy = Vector((travel_xy.x + feet_tilt_x, travel_xy.y + feet_offset_y, 0.0))
    foot_l_tgt = base_xy + Vector(( feet_spread_x, 0.0, foot_joint_z))
    foot_r_tgt = base_xy + Vector((-feet_spread_x, 0.0, foot_joint_z))

    pelvis_w = j_arm.matrix_world @ j_arm.pose.bones["pelvis"].head
    knee_pole_l = pelvis_w + Vector(( 0.12, knee_fwd_bias, -0.18))
    knee_pole_r = pelvis_w + Vector((-0.12, knee_fwd_bias, -0.18))

    solve_2bone_ik_world(j_arm, "thigh_l", "calf_l", "foot_l", foot_l_tgt, knee_pole_l, pole_axis='X', bend_sign=1.0)
    solve_2bone_ik_world(j_arm, "thigh_r", "calf_r", "foot_r", foot_r_tgt, knee_pole_r, pole_axis='X', bend_sign=1.0)

    # Exact world-level foot solver: preserves each foot's exact rest flat-sole orientation (0.0° ankle roll!)
    # and applies ONLY clean toe-point pitch around world X + subtle yaw matching pelvis_yaw!
    bpy.context.view_layer.update()
    for f_name in ("foot_l", "foot_r"):
        pb_f = j_arm.pose.bones[f_name]
        # Rest world rotation of this foot bone (when soles sit 100% flat on Z=0!)
        rest_w_3 = (j_arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        # Desired world rotation = yaw around Z + toe pitch around X (negative X pitches toes DOWN in -Y forward!)
        q_pitch_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.45)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-foot_toe_pitch))
        want_w_3 = q_pitch_w.to_matrix() @ rest_w_3
        # Parent (calf) evaluated world rotation -> compute exact local pose quaternion!
        parent_w_3 = (j_arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        cur_base_w_3 = parent_w_3 @ rest_local_3
        q_local = (cur_base_w_3.inverted() @ want_w_3).to_quaternion().normalized()
        pb_f.rotation_quaternion = q_local

    bpy.context.view_layer.update()

    # 3. Pose Sako Armature — WAIST-TO-FEET LOCKED ACCORDION PHYSICS when Jumong is inside!
    pb_sr = s_arm.pose.bones["sako_root"]
    pb_sb = s_arm.pose.bones["sako_base"]
    pb_sm = s_arm.pose.bones["sako_mid"]
    pb_srim = s_arm.pose.bones["sako_rim"]

    if in_sack_lock:
        # Read Jumong's ACTUAL evaluated waist (spine_01 head) & soles midpoint in world space!
        waist_w = j_arm.matrix_world @ j_arm.pose.bones["spine_01"].head
        fl_w = j_arm.matrix_world @ j_arm.pose.bones["foot_l"].head
        fr_w = j_arm.matrix_world @ j_arm.pose.bones["foot_r"].head
        soles_w = (fl_w + fr_w) * 0.5 - Vector((0.0, 0.0, 0.072))
        soles_w.z = max(0.0, soles_w.z)

        # Target rim center hugs Jumong's waist directly (0mm gap in front, never swallows his chest!)
        rim_target_w = waist_w + Vector((0.0, 0.0, 0.015))
        axis_v = rim_target_w - soles_w
        span = max(0.28, axis_v.length)
        axis_dir = axis_v.normalized()

        # Align sako_base from soles_w -> rim_target_w!
        # In sako_base local coords (Y=world +Z, X=world +X, Z=world +Y):
        #   pitch_x = atan2(-axis_dir.y, axis_dir.z)  (+ tilts top toward -Y forward!)
        #   roll_z  = atan2(-axis_dir.x, axis_dir.z)  (+ tilts top toward -X right, - tilts toward +X left!)
        auto_pitch_x = math.degrees(math.atan2(-axis_dir.y, max(0.15, axis_dir.z)))
        auto_roll_z  = math.degrees(math.atan2(-axis_dir.x, max(0.15, axis_dir.z)))

        # Accordion vertical scale so rim sits RIGHT at Jumong's waist whether crouching or leaping!
        # Compensate width slightly for volume preservation (Pixar squash & stretch!)
        h_scale = clamp(span / 0.515, 0.62, 1.12)
        vol_w = clamp(1.0 / math.sqrt(h_scale), 0.94, 1.16)

        set_bone_world_offset(s_arm, "sako_root", Vector((soles_w.x, soles_w.y + 0.018, soles_w.z)) + sack_pos_offset)
        pb_sr.scale = Vector((sack_scale.x * vol_w, sack_scale.z * h_scale, sack_scale.y * vol_w))

        # Apply exact feet->waist alignment + subtle artistic secondary lag/yaw!
        pb_sb.rotation_euler = Euler((
            deg(auto_pitch_x + sack_rot_deg[0] * 0.22),
            deg(pelvis_yaw * 0.65 + sack_rot_deg[2] * 0.35),
            deg(auto_roll_z  + sack_rot_deg[1] * 0.22),
        ), 'XYZ')
    else:
        set_bone_world_offset(s_arm, "sako_root", Vector((travel_xy.x, travel_xy.y, 0.0)) + sack_pos_offset)
        pb_sr.scale = Vector((sack_scale.x, sack_scale.z, sack_scale.y))
        pb_sb.rotation_euler = Euler((deg(sack_rot_deg[0]), deg(sack_rot_deg[2]), deg(sack_rot_deg[1])), 'XYZ')

    pb_sm.rotation_euler = Euler((deg(sack_mid_bend[0]), deg(sack_mid_bend[2]), deg(sack_mid_bend[1])), 'XYZ')
    pb_srim.rotation_euler = Euler((deg(sack_rim_bend[0]), deg(sack_rim_bend[2]), deg(sack_rim_bend[1])), 'XYZ')

    # Grip ears pulled upward & slightly outward by Jumong's fists!
    pb_gl = s_arm.pose.bones["sako_grip_l"]
    pb_gr = s_arm.pose.bones["sako_grip_r"]
    pb_gl.location = Vector((0.0, sack_grip_pull_z, 0.0))
    pb_gr.location = Vector((0.0, sack_grip_pull_z, 0.0))
    pb_gl.rotation_euler = Euler((0.0, 0.0, deg(-sack_grip_pull_z * 220.0)), 'XYZ')
    pb_gr.rotation_euler = Euler((0.0, 0.0, deg( sack_grip_pull_z * 220.0)), 'XYZ')

    # Front & Back cloth lip flutter
    pb_ff = s_arm.pose.bones["sako_flap_front"]
    pb_fb = s_arm.pose.bones["sako_flap_back"]
    pb_ff.rotation_euler = Euler((deg(sack_flap_flutter), 0.0, 0.0), 'XYZ')
    pb_fb.rotation_euler = Euler((deg(-sack_flap_flutter * 1.15), 0.0, 0.0), 'XYZ')

    # Floppy bottom triangular rice-sack corner ears kicking & trailing in the wind!
    whip_back, whip_flare = sack_corner_whip
    pb_cl = s_arm.pose.bones["sako_corner_l"]
    pb_cr = s_arm.pose.bones["sako_corner_r"]
    pb_cl.rotation_euler = Euler((deg(whip_flare), 0.0, deg(whip_back)), 'XYZ')
    pb_cr.rotation_euler = Euler((deg(whip_flare), 0.0, deg(-whip_back)), 'XYZ')

    # Rear belly wind puff
    pb_bb = s_arm.pose.bones["sako_belly_back"]
    pb_bb.rotation_euler = Euler((deg(sack_billow_sk * 18.0), 0.0, 0.0), 'XYZ')

    # Shape keys on Sako
    if s_mesh and s_mesh.data.shape_keys:
        s_mesh.data.shape_keys.key_blocks["Sako_SquashWide"].value = clamp(sack_squash_sk)
        s_mesh.data.shape_keys.key_blocks["Sako_AirBillow"].value = clamp(sack_billow_sk)

    # 4. Analytic 2-Bone Arm IK — hands LOCKED onto live waist-level gathered sack ears (ZERO twisted elbows/wrists!)
    bpy.context.view_layer.update()
    if hands_grip_sack:
        gl_w = s_arm.matrix_world @ pb_gl.head
        gr_w = s_arm.matrix_world @ pb_gr.head
        # Position wrists right at the outer-top rim edge so palms face INWARD gripping the gathered cloth ears!
        hand_l_tgt = gl_w + Vector(( 0.012, -0.012, 0.016))
        hand_r_tgt = gr_w + Vector((-0.012, -0.012, 0.016))
        hand_aim_l = Vector((-0.25, -0.45, -0.85)).normalized()
        hand_aim_r = Vector(( 0.25, -0.45, -0.85)).normalized()
        hand_pole_l = Vector(( 0.0, -1.0, 0.0))  # thumb/radial side forward (-Y) -> palm faces INWARD (-X) gripping sack!
        hand_pole_r = Vector(( 0.0, -1.0, 0.0))  # thumb/radial side forward (-Y) -> palm faces INWARD (+X) gripping sack!
    else:
        hand_l_tgt = free_hand_l_target if free_hand_l_target is not None else (pelvis_w + Vector(( 0.24, -0.10, 0.12)))
        hand_r_tgt = free_hand_r_target if free_hand_r_target is not None else (pelvis_w + Vector((-0.24, -0.10, 0.12)))
        hand_aim_l = (hand_l_tgt - (j_arm.matrix_world @ j_arm.pose.bones["upperarm_l"].head)).normalized()
        hand_aim_r = (hand_r_tgt - (j_arm.matrix_world @ j_arm.pose.bones["upperarm_r"].head)).normalized()
        hand_pole_l = Vector(( 0.0, -1.0, 0.2)).normalized()
        hand_pole_r = Vector(( 0.0, -1.0, 0.2)).normalized()

    sh_l = j_arm.matrix_world @ j_arm.pose.bones["upperarm_l"].head
    sh_r = j_arm.matrix_world @ j_arm.pose.bones["upperarm_r"].head
    elbow_pole_l = sh_l + Vector(( elbow_flare,  0.22, -0.15))
    elbow_pole_r = sh_r + Vector((-elbow_flare,  0.22, -0.15))

    # Arms use pole_axis='-X' (true back-of-elbow axis for BOTH left & right arms -> ZERO candy-wrapper twist!)
    solve_2bone_ik_world(j_arm, "upperarm_l", "lowerarm_l", "hand_l", hand_l_tgt, elbow_pole_l, pole_axis='-X', bend_sign=1.0,
                         hand_aim_w=hand_aim_l, hand_pole_w=hand_pole_l, hand_pole_axis='X')
    solve_2bone_ik_world(j_arm, "upperarm_r", "lowerarm_r", "hand_r", hand_r_tgt, elbow_pole_r, pole_axis='-X', bend_sign=1.0,
                         hand_aim_w=hand_aim_r, hand_pole_w=hand_pole_r, hand_pole_axis='X')

    pose_fingers(j_arm, 'l', curl=hand_curl, spread=1.0 - hand_curl)
    pose_fingers(j_arm, 'r', curl=hand_curl, spread=1.0 - hand_curl)

    if j_mesh and j_mesh.data.shape_keys:
        j_mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        j_mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)


# ---------------------------------------------------------------------------
# Clip Generators (Prime, PrimeIdle, 4-Way Dash, and Full Master Showcase!)
# ---------------------------------------------------------------------------
def eval_prime_frame(u, travel_xy=Vector((0.0, 0.0))):
    """
    u in [0..1] over 26 frames (0.87s):
      0.00..0.24: Whip folded sack forward & snap it open with crisp air pop!
      0.24..0.52: Joyful athletic tuck-hop UP & RIGHT INTO the open sack!
      0.52..0.76: Plunge inside -> juicy burlap landing squash -> fists yank sack ears UP to waist!
      0.76..1.00: Springy rebound into coiled Sack-Race Ready stance + cheeky grin-wink!
    """
    if u < 0.24:
        t = smoothstep(u / 0.24)
        # Quick prep crouch whipping sack open right in front of shins (NOT inside yet!)
        dip = math.sin(t * math.pi)
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=False,
            pelvis_dz=-0.075 * dip,
            pelvis_pitch=-10.0 * dip,
            spine_pitch=-12.0 * dip,
            head_pitch=14.0 * dip,
            head_yaw=-8.0 * dip,
            clav_lift=8.0 * t,
            feet_z=0.0,
            feet_spread_x=lerp(0.095, 0.068, t),
            sack_pos_offset=Vector((0.0, lerp(-0.26, -0.06, ease_out_cubic(t)), lerp(0.10, 0.0, ease_out_cubic(t)))),
            sack_rot_deg=(lerp(-18.0, 4.0, t), 0.0, 0.0),
            sack_scale=Vector((lerp(0.32, 1.02, ease_out_back(t, 0.9)), lerp(0.22, 1.02, ease_out_back(t, 0.9)), lerp(0.36, 0.86, ease_out_cubic(t)))),
            sack_billow_sk=0.60 * dip,
            sack_flap_flutter=-16.0 * dip,
            hands_grip_sack=True,
            hand_curl=lerp(0.50, 0.88, t),
            elbow_flare=0.26,
            blink_l=0.40 * dip,
            blink_r=0.40 * dip,
        )
    elif u < 0.54:
        # Expressive energetic tuck-hop HIGH OVER THE RIM & STRAIGHT INTO the open sack (zero shin clip!)
        t = (u - 0.24) / 0.30
        arc = math.sin(t * math.pi)
        tuck = math.sin(t * math.pi) ** 0.72
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=False,
            pelvis_dz=0.31 * arc - 0.02 * (1.0 - arc),
            pelvis_dy=-0.015 * arc,
            pelvis_pitch=-6.0 - 12.0 * arc,
            spine_pitch=-12.0 * arc,
            spine_yaw=8.0 * math.sin(t * math.pi),
            head_pitch=10.0 * arc - 14.0 * arc,  # glances playfully down at the sack mouth!
            head_roll=7.0 * arc,
            clav_lift=10.0 * arc,
            feet_z=0.43 * tuck,                  # knees tucked cleanly ABOVE the open mouth!
            feet_spread_x=0.048,
            feet_offset_y=0.015 * arc,           # feet centered dead-center over sack cavity!
            knee_fwd_bias=-0.22,
            foot_toe_pitch=34.0 * tuck,
            sack_pos_offset=Vector((0.0, -0.02 * (1.0 - t), 0.0)),
            sack_rot_deg=(-6.0 * arc, 0.0, 0.0),
            sack_scale=Vector((1.05, 1.05, lerp(0.84, 0.92, t))),
            sack_rim_bend=(-8.0 * arc, 0.0, 0.0),
            sack_corner_whip=(-10.0 * arc, 14.0 * arc),
            sack_flap_flutter=16.0 * arc,
            sack_grip_pull_z=0.030 * arc,
            sack_billow_sk=0.45 * arc,
            hands_grip_sack=True,
            hand_curl=0.92,
            elbow_flare=0.28,
            blink_l=0.0,
            blink_r=0.0,
        )
    elif u < 0.78:
        # Plunge down inside sack -> juicy bouncy landing squash -> yank ears UP!
        t = (u - 0.54) / 0.24
        sq = math.sin(t * math.pi)
        return dict(
            travel_xy=travel_xy,
            pelvis_dz=-0.145 * sq - 0.045 * t,
            pelvis_pitch=-16.0 * sq - 8.0 * t,
            spine_pitch=-14.0 * sq - 6.0 * t,
            head_pitch=22.0 * sq + 10.0 * t,
            head_roll=-5.0 * sq,
            clav_lift=18.0 * sq + 6.0 * t,   # big energetic yank UP on the sack rim!
            feet_z=0.0,
            feet_spread_x=0.056,
            sack_rot_deg=(-6.0 * sq, 0.0, 0.0),
            sack_mid_bend=(8.0 * sq, 0.0, 0.0),
            sack_corner_whip=(8.0 * sq, 26.0 * sq),  # floppy bottom corners pop out on landing!
            sack_flap_flutter=-14.0 * sq,
            sack_grip_pull_z=0.055 * sq + 0.025 * t,
            sack_squash_sk=0.90 * sq,
            hands_grip_sack=True,
            hand_curl=0.95,
            elbow_flare=0.34,
            blink_l=1.0 if 0.15 < t < 0.45 else 0.0,
            blink_r=1.0 if 0.15 < t < 0.45 else 0.0,
        )
    else:
        # Athletic spring settle into coiled Ready stance + playful cheeky wink!
        t = smoothstep((u - 0.78) / 0.22)
        rebound = math.sin(t * math.pi) * 0.035
        wink = math.sin(t * math.pi)
        return dict(
            travel_xy=travel_xy,
            pelvis_dz=lerp(-0.045, -0.055, t) + rebound,
            pelvis_pitch=lerp(-8.0, -9.0, t),
            spine_pitch=lerp(-6.0, -7.0, t),
            spine_yaw=lerp(0.0, 4.0, t),
            head_pitch=lerp(10.0, 14.0, t),
            head_yaw=lerp(0.0, -5.0, t),
            head_roll=lerp(0.0, 5.0, t),
            clav_lift=lerp(6.0, 4.0, t),
            feet_z=0.0,
            feet_spread_x=0.056,
            sack_grip_pull_z=lerp(0.025, 0.018, t),
            sack_squash_sk=lerp(0.18, 0.16, t),
            sack_corner_whip=(0.0, 8.0 * (1.0 - t)),
            hands_grip_sack=True,
            hand_curl=0.90,
            elbow_flare=0.25,
            blink_l=0.05 * wink,
            blink_r=0.72 * wink,  # playful street-kid wink ready to race!
        )


def eval_prime_idle_frame(u, travel_xy=Vector((0.0, 0.0))):
    """
    u in [0..1] seamless 32-frame loop (1.07s):
    Expressive 2-beat boxer/sack-racer coiled spring bounce inside the sack!
    Head & cloth lag 2 frames behind pelvis for silky Pixar overlapping action!
    """
    # 2 full energetic bounces per loop (exact periodic trig -> seamless f1 == f32!)
    w2 = u * 2.0 * math.pi * 2.0        # 2x frequency bounce
    w1 = u * 2.0 * math.pi              # 1x frequency left/right swagger shift
    w2_lag = w2 - 0.55                  # ~2-frame overlapping follow-through!

    bounce = math.sin(w2)               # -1 = deep spring coil, +1 = eager tiptoe lift
    lag = math.sin(w2_lag)
    sway = math.sin(w1)

    # Quick micro-hop on the peak of bounce #2 (adds infectious lively energy!)
    micro_hop = max(0.0, math.sin(w2) - 0.65) / 0.35 * 0.032

    return dict(
        travel_xy=travel_xy,
        pelvis_dz=-0.055 + 0.042 * bounce + micro_hop,
        pelvis_dx=0.018 * sway,
        pelvis_dy=-0.010 * bounce,
        pelvis_pitch=-9.0 - 4.5 * (-bounce),
        pelvis_roll=5.5 * sway,
        pelvis_yaw=7.0 * sway,
        spine_pitch=-7.0 - 4.5 * (-lag),
        spine_roll=-4.5 * sway,
        spine_yaw=-9.0 * sway,          # hip/chest contra-twist!
        head_pitch=14.0 + 5.5 * (-lag), # eyes locked sharply forward on target!
        head_yaw=-10.0 * sway,          # playful eager glance left & right!
        head_roll=6.5 * sway,
        clav_lift=4.0 + 6.5 * max(0.0, -bounce),
        feet_z=micro_hop * 1.15,
        feet_spread_x=0.056,
        foot_toe_pitch=12.0 * (micro_hop / 0.032) if micro_hop > 0 else 0.0,
        sack_pos_offset=Vector((0.008 * sway, 0.0, micro_hop * 0.95)),
        sack_rot_deg=(-4.0 * (-bounce), 5.0 * sway, 5.0 * sway),
        sack_mid_bend=(5.0 * (-lag), -4.0 * sway, 0.0),
        sack_rim_bend=(-5.0 * lag, 0.0, 0.0),
        sack_corner_whip=(6.0 * (-lag), 12.0 * max(0.0, -lag) + 8.0 * (micro_hop / 0.032)),
        sack_flap_flutter=8.0 * lag,
        sack_grip_pull_z=0.018 + 0.022 * max(0.0, -bounce),
        sack_squash_sk=0.16 + 0.28 * max(0.0, -bounce),
        sack_billow_sk=0.14 * max(0.0, bounce),
        hands_grip_sack=True,
        hand_curl=0.90,
        elbow_flare=0.26 + 0.05 * max(0.0, -bounce),
        blink_l=0.90 if 0.44 < u < 0.50 else 0.0,
        blink_r=0.90 if 0.44 < u < 0.50 else 0.0,
    )


def eval_dash_frame(u, direction="fwd", travel_xy=Vector((0.0, 0.0)), eject_sack=True):
    """
    OPTION 1 — SNAPPY 1-PRESS INSTANT DIRECTIONAL SACK RACE DASH (26 frames / 0.87s @ 30fps)!
    Press [Z] once -> immediately whips open sack & leaps right in -> 2 explosive directional hops -> hop-out sack eject!
    Supports all 4 genuine directional body-mechanics:
      - 'fwd'   : nose-down explosive kangaroo double-hop!
      - 'left'  : banked hard left (+X), right shoulder driving, sack whipping right!
      - 'right' : banked hard right (-X), left shoulder driving, sack whipping left!
      - 'back'  : playful backwards escape hops peering over front lip, heels kicking back!
    Snappy Beats:
      0.00..0.22: INSTANT SACK POP & TUCK-LEAP IN (whips sack open + quick tuck-hop right inside!)
      0.22..0.48: ROCKET HOP #1 (explosive C-curve launch, sky-cyan Tailwind burst, bottom ears whipping!)
      0.48..0.58: ELASTIC MID-DASH KANGAROO BOUNCE (juicy 3-frame pancake squash + dust & straw burst!)
      0.58..0.79: PLAYFUL HIGH-SWAGGER HOP #2 (joyful hip-twist kick + billowing sack!)
      0.79..1.00: ATHLETIC HOP-OUT SACK EJECT & COMBAT-READY RECOVERY (arms wide, empty sack tumbles back!)
    """
    # Directional banking vectors (Blender: -Y=fwd, +Y=back, +X=left, -X=right)
    dir_cfg = {
        "fwd":   dict(bank_roll=  0.0, lean_p=-26.0, yaw_bias=  0.0, sack_pitch= 30.0, sack_roll=  0.0, feet_tx= 0.00, feet_ty= 0.06),
        "left":  dict(bank_roll=-22.0, lean_p=-14.0, yaw_bias= 16.0, sack_pitch= 12.0, sack_roll= 26.0, feet_tx=-0.06, feet_ty= 0.02),
        "right": dict(bank_roll= 22.0, lean_p=-14.0, yaw_bias=-16.0, sack_pitch= 12.0, sack_roll=-26.0, feet_tx= 0.06, feet_ty= 0.02),
        "back":  dict(bank_roll=  0.0, lean_p= 18.0, yaw_bias=  0.0, sack_pitch=-26.0, sack_roll=  0.0, feet_tx= 0.00, feet_ty=-0.07),
    }[direction]

    bank = dir_cfg["bank_roll"]
    lean_p = dir_cfg["lean_p"]
    yaw_b = dir_cfg["yaw_bias"]
    sp_air = dir_cfg["sack_pitch"]
    sr_air = dir_cfg["sack_roll"]
    ftx = dir_cfg["feet_tx"]
    fty = dir_cfg["feet_ty"]

    if u < 0.14:
        # BEAT A1: Lightning-fast Sack Whip-Open & Tuck-Leap Over Rim (f1..f4)
        t = u / 0.14
        arc = math.sin(t * math.pi)
        tuck = math.sin(t * math.pi) ** 0.7
        open_pop = ease_out_back(min(1.0, t * 1.45), 1.0)
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=False,
            pelvis_dz=0.22 * arc - 0.03 * (1.0 - arc),
            pelvis_pitch=lerp(-4.0, lean_p * 0.45, t),
            pelvis_roll=bank * 0.35 * t,
            pelvis_yaw=-yaw_b * 0.35 * t,
            spine_pitch=-10.0 * arc + lean_p * 0.30 * t,
            spine_roll=bank * 0.25 * t,
            head_pitch=-lean_p * 0.40 * t + 6.0,
            head_roll=-bank * 0.20 * t,
            clav_lift=8.0 * arc,
            feet_z=0.38 * tuck,                  # snappy athletic tuck right over the popping sack mouth!
            feet_spread_x=lerp(0.090, 0.048, t),
            feet_offset_y=0.015 * arc,
            knee_fwd_bias=-0.22,
            foot_toe_pitch=30.0 * tuck,
            sack_pos_offset=Vector((0.0, lerp(-0.16, 0.0, ease_out_cubic(t)), 0.0)),
            sack_rot_deg=(lerp(-14.0, 0.0, t), 0.0, 0.0),
            sack_scale=Vector((lerp(0.28, 1.04, open_pop), lerp(0.20, 1.04, open_pop), lerp(0.32, 0.86, ease_out_cubic(t)))),
            sack_flap_flutter=18.0 * arc,
            sack_billow_sk=0.65 * arc,
            hands_grip_sack=True,
            hand_curl=lerp(0.55, 0.94, t),
            elbow_flare=0.26,
            blink_l=0.25 * arc,
            blink_r=0.25 * arc,
        )

    elif u < 0.23:
        # BEAT A2: Snappy Plunge-Squash Coiled Spring Load! (f5..f6 — explosive rubber-band anticipation!)
        t = (u - 0.14) / 0.09
        sq = math.sin(t * math.pi * 0.5)
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=True,
            pelvis_dz=lerp(-0.04, -0.165, sq),
            pelvis_dy=0.032 * sq if direction == "fwd" else -0.02 * sq,
            pelvis_pitch=lerp(lean_p * 0.45, lean_p * 0.90, sq),
            pelvis_roll=lerp(bank * 0.35, bank * 0.65, sq),
            pelvis_yaw=-yaw_b * 0.55 * sq,
            spine_pitch=lerp(lean_p * 0.30, lean_p * 0.72, sq),
            spine_roll=bank * 0.45 * sq,
            spine_yaw=yaw_b * 0.45 * sq,
            head_pitch=-lean_p * 0.95 * sq + 10.0,
            head_yaw=-yaw_b * 0.35 * sq,
            head_roll=-bank * 0.35 * sq,
            clav_lift=18.0 * sq,
            feet_z=0.0,
            feet_spread_x=0.052,
            sack_rot_deg=(sp_air * -0.18 * sq, sr_air * -0.18 * sq, 0.0),
            sack_mid_bend=(10.0 * sq, -bank * 0.25 * sq, 0.0),
            sack_corner_whip=(10.0 * sq, 28.0 * sq),
            sack_grip_pull_z=0.062 * sq,
            sack_squash_sk=0.94 * sq,
            hands_grip_sack=True,
            hand_curl=0.98,
            elbow_flare=0.34,
            blink_l=0.45 * sq,                   # fierce determined squint!
            blink_r=0.45 * sq,
        )

    elif u < 0.48:
        # BEAT B: ROCKET HOP #1 — Huge C-curve athletic launch & mid-air Tailwind stretch!
        t = (u - 0.23) / 0.25
        arc = math.sin(t * math.pi)
        launch_snap = ease_out_cubic(min(1.0, t * 2.2))
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=True,
            pelvis_dz=-0.06 + 0.36 * arc,
            pelvis_dy=-0.04 * arc if direction == "fwd" else (0.04 * arc if direction == "back" else 0.0),
            pelvis_pitch=lean_p * (0.65 + 0.55 * arc),
            pelvis_roll=bank * (0.75 + 0.40 * arc),
            pelvis_yaw=yaw_b * (0.4 + 0.7 * arc),
            spine_pitch=lean_p * (0.55 + 0.45 * arc) + 12.0 * (1.0 - arc),
            spine_roll=bank * (0.45 + 0.45 * arc),
            spine_yaw=-yaw_b * 0.45 * arc,
            head_pitch=-lean_p * 1.15 + 8.0 * arc,
            head_yaw=-yaw_b * 0.55 * arc,
            head_roll=-bank * 0.55 * arc,
            clav_lift=20.0 * arc + 4.0,
            feet_z=0.26 * (arc ** 0.85),
            feet_spread_x=0.048,
            feet_offset_y=fty * 2.1 * arc,
            feet_tilt_x=ftx * 2.1 * arc,
            foot_toe_pitch=34.0 * arc,
            sack_pos_offset=Vector((0.0, 0.0, 0.0)),
            sack_rot_deg=(sp_air * 0.45 * arc, sr_air * 0.45 * arc, yaw_b * 0.5 * arc),
            sack_mid_bend=(sp_air * 0.42 * arc, sr_air * 0.40 * arc, 0.0),
            sack_rim_bend=(-sp_air * 0.35 * arc, -sr_air * 0.35 * arc, 0.0),
            sack_corner_whip=(34.0 * arc, -14.0 * arc),
            sack_flap_flutter=22.0 * math.sin(t * math.pi * 2.0),
            sack_grip_pull_z=0.052 * launch_snap,
            sack_squash_sk=0.0,
            sack_billow_sk=0.92 * arc,
            hands_grip_sack=True,
            hand_curl=0.98,
            elbow_flare=0.36,
            blink_l=0.0,
            blink_r=0.0,
        )

    elif u < 0.58:
        # BEAT C: Elastic Mid-Dash Kangaroo Bounce (snappy rubber-ball squash!)
        t = (u - 0.48) / 0.10
        sq = math.sin(t * math.pi)
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=True,
            pelvis_dz=-0.04 - 0.135 * sq,
            pelvis_pitch=lean_p * (0.75 + 0.35 * sq),
            pelvis_roll=bank * (0.80 + 0.20 * sq),
            pelvis_yaw=-yaw_b * 0.35 * sq,
            spine_pitch=lean_p * 0.65 - 10.0 * sq,
            spine_roll=bank * 0.50,
            spine_yaw=yaw_b * 0.35 * sq,
            head_pitch=-lean_p * 0.85 + 16.0 * sq,
            head_roll=-bank * 0.40,
            clav_lift=6.0 + 16.0 * sq,
            feet_z=0.0,
            feet_spread_x=0.054,
            sack_rot_deg=(-10.0 * sq, sr_air * 0.25, 0.0),
            sack_mid_bend=(14.0 * sq, -sr_air * 0.25 * sq, 0.0),
            sack_corner_whip=(6.0 * sq, 32.0 * sq),
            sack_flap_flutter=-20.0 * sq,
            sack_grip_pull_z=0.060 * sq,
            sack_squash_sk=0.96 * sq,
            sack_billow_sk=0.10 * (1.0 - sq),
            hands_grip_sack=True,
            hand_curl=0.96,
            elbow_flare=0.34,
            blink_l=1.0 if 0.20 < t < 0.65 else 0.0,
            blink_r=1.0 if 0.20 < t < 0.65 else 0.0,
        )

    elif u < 0.79:
        # BEAT D: PLAYFUL HIGH-SWAGGER HOP #2 (extra cheeky hip twist & joyful airborne kick!)
        t = (u - 0.58) / 0.21
        arc = math.sin(t * math.pi)
        twist_swag = 18.0 if direction == "fwd" else yaw_b * 1.1
        return dict(
            travel_xy=travel_xy,
            in_sack_lock=True,
            pelvis_dz=-0.04 + 0.31 * arc,
            pelvis_pitch=lean_p * (0.55 + 0.45 * arc),
            pelvis_roll=bank * (0.85 + 0.35 * arc) + (8.0 * arc if direction == "fwd" else 0.0),
            pelvis_yaw=twist_swag * arc,
            spine_pitch=lean_p * 0.50 + 8.0 * arc,
            spine_roll=bank * 0.55 * arc - (6.0 * arc if direction == "fwd" else 0.0),
            spine_yaw=-twist_swag * 0.75 * arc,
            head_pitch=-lean_p * 1.0 + 10.0 * arc,
            head_yaw=-twist_swag * 0.35 * arc,
            head_roll=-bank * 0.50 * arc + (7.0 * arc if direction == "fwd" else 0.0),
            clav_lift=18.0 * arc + 4.0,
            feet_z=0.24 * (arc ** 0.85),
            feet_spread_x=0.048,
            feet_offset_y=fty * 2.2 * arc,
            feet_tilt_x=(ftx * 2.2 + (0.045 if direction == "fwd" else 0.0)) * arc,
            foot_toe_pitch=36.0 * arc,
            sack_pos_offset=Vector((0.0, 0.0, 0.0)),
            sack_rot_deg=(sp_air * 0.45 * arc, sr_air * 0.45 * arc, twist_swag * 0.7 * arc),
            sack_mid_bend=(sp_air * 0.45 * arc, sr_air * 0.45 * arc, 0.0),
            sack_rim_bend=(-sp_air * 0.30 * arc, -sr_air * 0.30 * arc, 0.0),
            sack_corner_whip=(38.0 * arc, -16.0 * arc),
            sack_flap_flutter=-24.0 * math.sin(t * math.pi * 2.0),
            sack_grip_pull_z=0.055 * arc,
            sack_billow_sk=0.95 * arc,
            hands_grip_sack=True,
            hand_curl=0.96,
            elbow_flare=0.38,
            blink_l=0.0,
            blink_r=0.0,
        )

    else:
        # BEAT E: Athletic Hop-Out Sack Eject & Heroic Combat-Ready Landing (ZERO leg-through-burlap clip!)
        t = (u - 0.79) / 0.21
        st = smoothstep(t)
        skid = math.sin(min(1.0, t * 2.2) * math.pi)
        pop_free = smoothstep((t - 0.16) / 0.84) if t > 0.16 else 0.0
        hop_out = math.sin(pop_free * math.pi) * 0.14  # crisp little hop freeing his legs out of the sack!

        p_base = Vector((travel_xy.x, travel_xy.y, 0.49 - 0.08 * skid + hop_out))
        if pop_free > 0.01:
            flourish = math.sin(pop_free * math.pi)
            hl_free = p_base + Vector((lerp(0.18, 0.16, pop_free) + 0.19 * flourish, lerp(-0.08, -0.14, pop_free), lerp(0.06, 0.02, pop_free) + 0.16 * flourish))
            hr_free = p_base + Vector((lerp(-0.18, -0.16, pop_free) - 0.19 * flourish, lerp(-0.08, -0.14, pop_free), lerp(0.06, 0.02, pop_free) + 0.16 * flourish))
        else:
            hl_free = None
            hr_free = None

        # Empty sako drops & kicks cleanly BEHIND Jumong (+Y) / opposite lateral vector as he hops clear!
        if eject_sack and pop_free > 0.0:
            s_off = Vector((ftx * 4.2 * pop_free, 0.72 * pop_free if direction != "back" else -0.65 * pop_free, 0.09 * math.sin(pop_free * math.pi)))
            s_rot = (82.0 * pop_free, -42.0 * pop_free, 28.0 * pop_free)
            sc = max(0.001, 1.0 - ease_in_cubic(pop_free))
            s_scale = Vector((sc, sc * 0.85, sc * 0.65))
        else:
            s_off = Vector((0.0, 0.0, 0.0))
            s_rot = (-8.0 * skid, 0.0, 0.0)
            s_scale = Vector((1.0, 1.0, 1.0))

        return dict(
            travel_xy=travel_xy,
            in_sack_lock=(pop_free <= 0.01),
            pelvis_dz=-0.095 * skid * (1.0 - pop_free) + hop_out,
            pelvis_pitch=lerp(lean_p * 0.45, -4.0, st),
            pelvis_roll=lerp(bank * 0.35, 0.0, st),
            pelvis_yaw=lerp(12.0, 0.0, st),
            spine_pitch=lerp(-10.0, -2.0, st) + 10.0 * math.sin(pop_free * math.pi),
            spine_roll=lerp(bank * 0.25, 0.0, st),
            spine_yaw=lerp(-10.0, 0.0, st),
            head_pitch=lerp(14.0, 2.0, st),
            head_roll=lerp(5.0, 0.0, st),
            clav_lift=lerp(10.0, 0.0, st),
            feet_z=hop_out * 1.35,
            feet_spread_x=lerp(0.054, 0.115, pop_free),
            feet_offset_y=lerp(0.0, -0.04, pop_free),
            sack_pos_offset=s_off,
            sack_rot_deg=s_rot,
            sack_corner_whip=(16.0 * skid, 24.0 * skid),
            sack_squash_sk=0.75 * skid * (1.0 - pop_free),
            sack_billow_sk=0.45 * pop_free,
            sack_scale=s_scale,
            hands_grip_sack=(pop_free <= 0.01),
            hand_curl=lerp(0.92, 0.18, pop_free),
            free_hand_l_target=hl_free,
            free_hand_r_target=hr_free,
            elbow_flare=0.26,
            blink_l=0.90 if 0.05 < t < 0.25 else 0.0,
            blink_r=0.90 if 0.05 < t < 0.25 else 0.0,
        )


def bake_clip(j_arm, j_mesh, s_arm, s_mesh, j_act_name, s_act_name, frame_count, eval_fn):
    """Bake synchronized actions on Jumong + Sako + Shape Keys across frames 1..frame_count."""
    j_act = ensure_clean_action(j_arm, j_act_name)
    s_act = ensure_clean_action(s_arm, s_act_name)

    # Create/assign shape key actions so blinks & sack squash/billow animate cleanly!
    j_sk_act = ensure_clean_action(j_mesh.data.shape_keys, f"SK_{j_act_name}")
    s_sk_act = ensure_clean_action(s_mesh.data.shape_keys, f"SK_{s_act_name}")

    for f in range(1, frame_count + 1):
        u = (f - 1) / max(1, frame_count - 1)
        params = eval_fn(u, f)
        apply_sack_race_state(j_arm, j_mesh, s_arm, s_mesh, **params)
        keyframe_armature_pose(j_arm, f, key_sako_scale=False)
        keyframe_armature_pose(s_arm, f, key_sako_scale=True)
        keyframe_shape_keys(j_mesh, f, {
            "eyeBlinkLeft": params.get("blink_l", 0.0),
            "eyeBlinkRight": params.get("blink_r", 0.0),
        })
        keyframe_shape_keys(s_mesh, f, {
            "Sako_SquashWide": params.get("sack_squash_sk", 0.0),
            "Sako_AirBillow": params.get("sack_billow_sk", 0.0),
        })

    for a in (j_act, s_act, j_sk_act, s_sk_act):
        set_bezier_handles(a)

    return j_act, s_act


def eval_showcase_frame(f):
    """
    OPTION 1 LIVE SHOWCASE (Frames 1..104 @ 30fps = 3.47s):
      f1..14   : Ready combat idle at Start Line
      f15..48  : INSTANT 1-PRESS DASH FORWARD (whip-open & leap into sack -> 2 explosive hops 3.95m -> hop-out eject!)
      f49..62  : Quick combat settle pause at Finish Line (Y = -3.95)
      f63..96  : INSTANT 1-PRESS DASH RIGHT (whip-open & leap in -> 2 lateral banked hops 2.15m right -> hop-out eject!)
      f97..104 : Athletic ready finish pose
    """
    if f <= 14:
        t = smoothstep((f - 1) / 13.0)
        b = math.sin(t * math.pi * 2.0)
        return dict(
            travel_xy=Vector((0.0, 0.0)),
            in_sack_lock=False,
            pelvis_dz=-0.02 + 0.01 * b,
            pelvis_pitch=-3.0,
            spine_pitch=-2.0,
            head_pitch=4.0,
            head_yaw=6.0 * math.sin(t * math.pi),
            feet_z=0.0,
            feet_spread_x=0.105,
            sack_pos_offset=Vector((0.0, 0.14, 0.34)),
            sack_scale=Vector((0.001, 0.001, 0.001)),
            hands_grip_sack=False,
            hand_curl=0.25,
            free_hand_l_target=Vector(( 0.18, -0.10, 0.48 + 0.01 * b)),
            free_hand_r_target=Vector((-0.18, -0.10, 0.48 + 0.01 * b)),
            elbow_flare=0.18,
            blink_l=0.0, blink_r=0.0,
        )
    elif f <= 48:
        u = (f - 15) / 33.0
        if u < 0.23:
            dist = lerp(0.0, 0.25, smoothstep(u / 0.23))
        elif u < 0.48:
            dist = lerp(0.25, 2.00, smoothstep((u - 0.23) / 0.25))
        elif u < 0.58:
            dist = lerp(2.00, 2.18, (u - 0.48) / 0.10)
        elif u < 0.79:
            dist = lerp(2.18, 3.68, smoothstep((u - 0.58) / 0.21))
        else:
            dist = lerp(3.68, 3.95, ease_out_cubic((u - 0.79) / 0.21))
        return eval_dash_frame(u, direction="fwd", travel_xy=Vector((0.0, -dist)), eject_sack=True)
    elif f <= 62:
        t = smoothstep((f - 49) / 13.0)
        b = math.sin(t * math.pi * 2.0)
        return dict(
            travel_xy=Vector((0.0, -3.95)),
            in_sack_lock=False,
            pelvis_dz=-0.02 + 0.01 * b,
            pelvis_pitch=-4.0,
            spine_pitch=-2.0,
            head_pitch=4.0,
            head_yaw=-10.0 * math.sin(t * math.pi),
            feet_z=0.0,
            feet_spread_x=0.110,
            sack_pos_offset=Vector((0.0, 0.14, 0.34)),
            sack_scale=Vector((0.001, 0.001, 0.001)),
            hands_grip_sack=False,
            hand_curl=0.22,
            free_hand_l_target=Vector(( 0.18, -4.05, 0.48 + 0.01 * b)),
            free_hand_r_target=Vector((-0.18, -4.05, 0.48 + 0.01 * b)),
            elbow_flare=0.18,
            blink_l=0.0, blink_r=0.0,
        )
    elif f <= 96:
        u = (f - 63) / 33.0
        if u < 0.23:
            lat = lerp(0.0, -0.14, smoothstep(u / 0.23))
        elif u < 0.48:
            lat = lerp(-0.14, -1.08, smoothstep((u - 0.23) / 0.25))
        elif u < 0.58:
            lat = lerp(-1.08, -1.18, (u - 0.48) / 0.10)
        elif u < 0.79:
            lat = lerp(-1.18, -1.96, smoothstep((u - 0.58) / 0.21))
        else:
            lat = lerp(-1.96, -2.15, ease_out_cubic((u - 0.79) / 0.21))
        return eval_dash_frame(u, direction="right", travel_xy=Vector((lat, -3.95)), eject_sack=True)
    else:
        t = smoothstep((f - 97) / 7.0)
        return dict(
            travel_xy=Vector((-2.15, -3.95)),
            in_sack_lock=False,
            pelvis_dz=-0.02,
            pelvis_pitch=-3.0,
            spine_pitch=-2.0,
            head_pitch=3.0,
            feet_z=0.0,
            feet_spread_x=0.110,
            sack_pos_offset=Vector((0.0, 0.14, 0.34)),
            sack_scale=Vector((0.001, 0.001, 0.001)),
            hands_grip_sack=False,
            hand_curl=0.22,
            free_hand_l_target=Vector((-1.97, -4.05, 0.48)),
            free_hand_r_target=Vector((-2.33, -4.05, 0.48)),
            elbow_flare=0.18,
            blink_l=0.0, blink_r=0.0,
        )


def run():
    bpy.context.scene.render.fps = FPS
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    j_mesh = bpy.data.objects["C02_Jumong_LOD0"]
    s_arm = bpy.data.objects["ARM_Prop_Sako"]
    s_mesh = bpy.data.objects["SM_Prop_Sako"]

    # Hide slingshot & hip pouch during Sack Race skill (Jumong uses BOTH hands to grip the rice sack!)
    for sn in ["SM_Prop_Slingshot_LOD0", "ARM_Prop_Slingshot", "SM_Prop_AmmoPouch_LOD0"]:
        so = bpy.data.objects.get(sn)
        if so:
            so.hide_viewport = True
            so.hide_render = True

    # 1. Bake all 6 clean IN-PLACE game-ready clips for Unity! (26f snappy 1-press Dash clips @ 30fps = 0.87s!)
    clips = [
        ("AN_C02_Jumong_SackRace_Prime",     "AN_Prop_Sako_Prime",     26, lambda u, f: eval_prime_frame(u)),
        ("AN_C02_Jumong_SackRace_PrimeIdle", "AN_Prop_Sako_PrimeIdle", 32, lambda u, f: eval_prime_idle_frame(u)),
        ("AN_C02_Jumong_SackRace_DashFwd",   "AN_Prop_Sako_DashFwd",   26, lambda u, f: eval_dash_frame(u, "fwd")),
        ("AN_C02_Jumong_SackRace_DashLeft",  "AN_Prop_Sako_DashLeft",  26, lambda u, f: eval_dash_frame(u, "left")),
        ("AN_C02_Jumong_SackRace_DashRight", "AN_Prop_Sako_DashRight", 26, lambda u, f: eval_dash_frame(u, "right")),
        ("AN_C02_Jumong_SackRace_DashBack",  "AN_Prop_Sako_DashBack",  26, lambda u, f: eval_dash_frame(u, "back")),
    ]
    for jn, sn, fc, fn in clips:
        bake_clip(j_arm, j_mesh, s_arm, s_mesh, jn, sn, fc, fn)
        print(f"[SACK RACE ANIM] Baked {jn} & {sn} ({fc}f @ {FPS}fps)")

    # 2. Bake Master Live Viewport Showcase (Option 1 Snappy 1-Press Forward + Right Dash, Frames 1..104!)
    bake_clip(
        j_arm, j_mesh, s_arm, s_mesh,
        "AN_C02_Jumong_SackRace_Showcase",
        "AN_Prop_Sako_Showcase",
        104,
        lambda u, f: eval_showcase_frame(f),
    )
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 104
    bpy.context.scene.frame_set(26)  # Peak Rocket Hop #1 hero frame!

    bpy.ops.wm.save_mainfile()
    print("[SACK RACE ANIM] ALL 6 IN-PLACE GAME CLIPS + 104f OPTION-1 1-PRESS SHOWCASE BAKED & SAVED!")
    return {"clips": len(clips), "showcase_frames": 104}


if __name__ == "__main__":
    run()
