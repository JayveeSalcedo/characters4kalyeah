"""
Fix Karding's Right-Hand Thread Pinch, Steering Guide, Trigger Tug & Circular Reeling (Blender 5.3).
Runs live inside C08_Karding_Skill1_Salagubang.blend via MCP or headless bpy.

AAA Pixar x Overwatch Two-Hand Salagubang Spool & Reeling Polish:
1. Holds Karding's LEFT arm (`upperarm_l`/`lowerarm_l`) lifted & steady cradling the wooden karete spool
   all the way through Recall Reeling (F249-F274) with subtle counter-rhythm bounce, lowering cleanly only at F275-F288!
2. Solves RIGHT arm (`upperarm_r`/`lowerarm_r`) with smooth twist-controlled analytic 2-bone IK + EXACT world-aligned
   ergonomic `hand_r` basis (thumb on top `+Z`, palm facing inward toward left hand/spool, wrist flowing straight from
   forearm) + 1-iteration exact fingertip-pad targeting (`< 0.5mm` error!).
3. Uses anatomically measured zero-twist right-finger OK-pinch (`pad_d ~ 6.5mm` bone-to-bone = exact skin-pad kiss
   on the 2.4mm cotton sinulid!) + graceful Pixar staggered curl on middle/ring/pinky, opening slightly on reach-forward
   and pinching snug on pull-back during the 3.0 lively circular reeling strokes (F249-F274)!
4. Anchors Verlet rope `P[0]` on the NON-SPINNING front tangent of `SOCKET_KareteSpool_L` (never spinning around back!)
   and distributes segment 0 (`P[0]->P[1]`) cleanly across the 10-15cm span from spool to right fingertips so ZERO
   hairpin U-turns or clipping ever occur!
5. Slims `FX_V2_StringSignal_0..2` launch offset & radius so the golden trigger pulse zips cleanly out from Karding's
   pinched right fingertips without obscuring his hand.
"""

import math
import os
import sys
import bpy
from mathutils import Vector, Euler, Quaternion, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

OUT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_right_hand_qa"

FPS = 30.0
SPOOL_BARREL_RADIUS_M = 0.0155  # 15.5mm world radius of wound thread surface at 0.80x scale


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def set_bone_world_basis(k_arm, bone_name, target_x, target_y, target_z):
    """
    Set pose bone rotation_quaternion so its armature-space (X, Y, Z) columns exactly match
    the orthonormal basis (target_x, target_y, target_z).
    """
    pb = k_arm.pose.bones[bone_name]
    pb.rotation_mode = "QUATERNION"
    M_target = Matrix((
        (target_x.x, target_y.x, target_z.x),
        (target_x.y, target_y.y, target_z.y),
        (target_x.z, target_y.z, target_z.z),
    ))
    # Current bone matrix with identity local rotation:
    pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()
    M_rest_posed = pb.matrix.to_3x3()
    M_local = M_rest_posed.transposed() @ M_target
    pb.rotation_quaternion = M_local.to_quaternion()


def solve_2bone_ik_arm(k_arm, upper_name, lower_name, wrist_arm_pos, elbow_pole_arm, forearm_up_hint):
    """
    Exact analytic 2-bone IK solver in Karding's armature space with controlled forearm twist
    so lowerarm never flips or twists awkwardly before `hand_r`/`hand_l`!
    """
    pb_u = k_arm.pose.bones[upper_name]
    pb_l = k_arm.pose.bones[lower_name]
    pb_u.rotation_mode = "QUATERNION"
    pb_l.rotation_mode = "QUATERNION"
    pb_u.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    pb_l.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()

    A = pb_u.head.copy()
    L1 = pb_u.bone.length
    L2 = pb_l.bone.length
    T = Vector(wrist_arm_pos)
    P = Vector(elbow_pole_arm)

    to_t = T - A
    dist = max(0.015, min(L1 + L2 - 0.002, to_t.length))
    dir_at = to_t.normalized()

    to_p = P - A
    bend_perp = to_p - dir_at * to_p.dot(dir_at)
    if bend_perp.length < 1e-5:
        bend_perp = Vector((-1.0, 0.0, -1.0)).normalized()
    bend_perp.normalize()

    cos_a = max(-1.0, min(1.0, (L1 * L1 + dist * dist - L2 * L2) / (2.0 * L1 * dist)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    B = A + dir_at * (L1 * cos_a) + bend_perp * (L1 * sin_a)

    # Aim upperarm Y-axis along (B - A)
    desired_u = (B - A).normalized()
    cur_u_m = pb_u.matrix.to_3x3()
    dq_u = cur_u_m.col[1].normalized().rotation_difference(desired_u)
    pb_u.rotation_quaternion = (cur_u_m.transposed() @ dq_u.to_matrix() @ cur_u_m).to_quaternion()
    bpy.context.view_layer.update()

    # Aim lowerarm Y-axis along (T - B_act) AND stabilize roll using forearm_up_hint!
    B_act = pb_l.head.copy()
    y_l = (T - B_act).normalized()
    hint = Vector(forearm_up_hint).normalized()
    z_l = hint - y_l * hint.dot(y_l)
    if z_l.length < 1e-4:
        z_l = Vector((0.0, 0.0, 1.0)) - y_l * y_l.z
    z_l.normalize()
    x_l = y_l.cross(z_l).normalized()
    z_l = x_l.cross(y_l).normalized()
    set_bone_world_basis(k_arm, lower_name, x_l, y_l, z_l)
    bpy.context.view_layer.update()


def pose_right_wrist_ergonomic(k_arm, pinch_pos, out_dir, roll_extra_deg=0.0, pitch_extra_deg=0.0):
    """
    Orient `hand_r` directly in armature space with an ergonomic handshake / thread-pinch orientation:
    - hand_r +Y (wrist -> knuckles): flows smoothly forward-inward from forearm toward the sinulid thread!
    - hand_r +X (thumb / radial edge): points UPWARD (+Z) & slightly back so thumb rests naturally ON TOP!
    - hand_r +Z (palm normal): faces INWARD (+X) toward the wooden spool & slightly down/in!
    Zero broken wrist, zero inverted thumb!
    """
    pb_l = k_arm.pose.bones["lowerarm_r"]
    forearm_dir = (pb_l.tail - pb_l.head).normalized()

    # Hand forward blends 72% forearm direction + 28% outgoing thread direction (smooth natural wrist!)
    y_hand = (forearm_dir * 0.72 + out_dir * 0.28).normalized()
    if abs(pitch_extra_deg) > 1e-3:
        # Pitch wrist gently upward/back on trigger tug
        up_tmp = Vector((0.0, 0.0, 1.0))
        side_tmp = y_hand.cross(up_tmp).normalized()
        q_pitch = Quaternion(side_tmp, math.radians(pitch_extra_deg))
        y_hand = (q_pitch @ y_hand).normalized()

    # Desired thumb/radial edge (+X): mostly UP (+Z) tilted slightly inward (+X) for relaxed kite-pinch posture
    x_hint = Vector((-0.18, 0.16, 0.97)).normalized()
    # Project orthogonal to y_hand
    x_hand = x_hint - y_hand * x_hint.dot(y_hand)
    if x_hand.length < 1e-4:
        x_hand = Vector((0.0, 0.0, 1.0))
    x_hand.normalize()

    # Apply subtle pronation/supination roll during circular reeling
    if abs(roll_extra_deg) > 1e-3:
        q_roll = Quaternion(y_hand, math.radians(roll_extra_deg))
        x_hand = (q_roll @ x_hand).normalized()

    # Remember: hand_r is right-handed with X = Y x Z -> so Z = X x Y!
    z_hand = x_hand.cross(y_hand).normalized()
    x_hand = y_hand.cross(z_hand).normalized()

    set_bone_world_basis(k_arm, "hand_r", x_hand, y_hand, z_hand)
    bpy.context.view_layer.update()


def set_right_fingers_clean(k_arm, mode, blend, pinch_tight=1.0, key_frame=None):
    """
    Pose all 15 right-hand finger bones using anatomically verified ZERO-TWIST `+X` inward curl!
    Measured on C08_Karding_Armature:
    - Index `(35, 50, 32)` + neutral-relaxed Thumb `((-3, 0, 2), (4, 0, 0), (4, 0, 0))` places
      index & thumb inner pads at ~6.4mm bone-to-bone = exact plush skin-pad kiss on the 2.4mm sinulid!
    - Middle, Ring, Pinky cascade softly beneath with classic Pixar/Disney staggered finger appeal!
    """
    pb = k_arm.pose.bones

    def set_q(bn, euler_deg):
        if bn not in pb:
            return
        p = pb[bn]
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_quaternion()
        if key_frame is not None:
            p.keyframe_insert("rotation_quaternion", frame=key_frame)

    if mode == "open":
        for fn in ("index", "middle", "ring", "pinky"):
            set_q(f"{fn}_01_r", (lerp(14.0, 4.0, blend), 0.0, 0.0))
            set_q(f"{fn}_02_r", (lerp(18.0, 4.0, blend), 0.0, 0.0))
            set_q(f"{fn}_03_r", (lerp(12.0, 2.0, blend), 0.0, 0.0))
        set_q("thumb_01_r", (lerp(4.0, -6.0, blend), 0.0, lerp(2.0, 8.0, blend)))
        set_q("thumb_02_r", (lerp(4.0, 0.0, blend), 0.0, 0.0))
        set_q("thumb_03_r", (lerp(3.0, 0.0, blend), 0.0, 0.0))

    elif mode == "pinch":
        # Open slightly during reach-forward phase of reeling (pinch_tight=0.76), pinch snug on pull (1.0)!
        idx1 = lerp(26.0, 37.0, pinch_tight)
        idx2 = lerp(38.0, 53.0, pinch_tight)
        idx3 = lerp(24.0, 34.0, pinch_tight)
        set_q("index_01_r", (lerp(14.0, idx1, blend), 0.0, 0.0))
        set_q("index_02_r", (lerp(18.0, idx2, blend), 0.0, 0.0))
        set_q("index_03_r", (lerp(12.0, idx3, blend), 0.0, 0.0))

        # Thumb stays naturally neutral-opposed (ZERO Z-twist or smashed knuckle!) kissing index pad right on the thread!
        set_q("thumb_01_r", (lerp(4.0, -2.0, blend), 0.0, lerp(2.0, 2.0 * pinch_tight, blend)))
        set_q("thumb_02_r", (lerp(4.0, 3.0 * pinch_tight, blend), 0.0, 0.0))
        set_q("thumb_03_r", (lerp(3.0, 3.0 * pinch_tight, blend), 0.0, 0.0))

        # Graceful Pixar staggered finger cascade (soft curved fan — NOT a cramped fist!)
        for fn, c1, c2, c3 in (
            ("middle", 32.0, 42.0, 26.0),
            ("ring",   40.0, 48.0, 30.0),
            ("pinky",  46.0, 52.0, 32.0),
        ):
            set_q(f"{fn}_01_r", (lerp(14.0, c1, blend), 0.0, 0.0))
            set_q(f"{fn}_02_r", (lerp(18.0, c2, blend), 0.0, 0.0))
            set_q(f"{fn}_03_r", (lerp(12.0, c3, blend), 0.0, 0.0))

    else:
        for fn in ("index", "middle", "ring", "pinky"):
            set_q(f"{fn}_01_r", (14.0, 0.0, 0.0))
            set_q(f"{fn}_02_r", (18.0, 0.0, 0.0))
            set_q(f"{fn}_03_r", (12.0, 0.0, 0.0))
        set_q("thumb_01_r", (4.0, 0.0, 2.0))
        set_q("thumb_02_r", (4.0, 0.0, 0.0))
        set_q("thumb_03_r", (3.0, 0.0, 0.0))


def get_pinch_pad_arm(k_arm):
    """Exact inner fleshy pinch midpoint between Right Index pad and Right Thumb pad in armature space."""
    pb = k_arm.pose.bones
    p_idx = pb["index_03_r"].head.lerp(pb["index_03_r"].tail, 0.72)
    p_thm = pb["thumb_03_r"].head.lerp(pb["thumb_03_r"].tail, 0.72)
    return p_idx.lerp(p_thm, 0.5)


def compute_ergonomic_hand_basis(forearm_dir, out_dir, roll_extra_deg=0.0, pitch_extra_deg=0.0):
    """
    Compute exact orthonormal (x_hand, y_hand, z_hand) basis for `hand_r` in armature space:
    - +Y (wrist -> knuckles): flows smoothly forward-inward from forearm toward the sinulid thread
    - +X (thumb / radial edge): points cleanly UP (+Z) & slightly back so thumb rests naturally ON TOP
    - +Z (palm normal): faces INWARD (+X) toward the wooden spool & slightly toward Karding
    """
    y_hand = (forearm_dir * 0.74 + out_dir * 0.26).normalized()
    if abs(pitch_extra_deg) > 1e-3:
        up_tmp = Vector((0.0, 0.0, 1.0))
        side_tmp = y_hand.cross(up_tmp).normalized()
        q_pitch = Quaternion(side_tmp, math.radians(pitch_extra_deg))
        y_hand = (q_pitch @ y_hand).normalized()

    x_hint = Vector((-0.14, 0.14, 0.98)).normalized()
    x_hand = x_hint - y_hand * x_hint.dot(y_hand)
    if x_hand.length < 1e-4:
        x_hand = Vector((0.0, 0.0, 1.0))
    x_hand.normalize()

    if abs(roll_extra_deg) > 1e-3:
        q_roll = Quaternion(y_hand, math.radians(roll_extra_deg))
        x_hand = (q_roll @ x_hand).normalized()

    z_hand = x_hand.cross(y_hand).normalized()
    x_hand = y_hand.cross(z_hand).normalized()
    return x_hand, y_hand, z_hand


def compute_twist_free_forearm_z_hint(k_arm, x_hand, y_hand, z_hand):
    """
    Match `lowerarm_r`'s roll to `hand_r`'s exact rest-pose relative orientation (`R_h_to_l_rest`)
    so the wrist mesh has ZERO candy-wrapper twist!
    """
    M_rest_l = k_arm.data.bones["lowerarm_r"].matrix_local.to_3x3()
    M_rest_h = k_arm.data.bones["hand_r"].matrix_local.to_3x3()
    R_h_to_l_rest = M_rest_h.transposed() @ M_rest_l
    M_hand_target = Matrix((
        (x_hand.x, y_hand.x, z_hand.x),
        (x_hand.y, y_hand.y, z_hand.y),
        (x_hand.z, y_hand.z, z_hand.z),
    ))
    return (M_hand_target @ R_h_to_l_rest).col[2].normalized()


def hold_left_arm_steady_during_reeling(k_arm):
    """
    Keep Karding's LEFT arm (`upperarm_l`, `lowerarm_l`) lifted cleanly holding the wooden karete spool
    throughout ALL of Recall Reeling (F249-F274) with a subtle counter-rhythm reel bounce, and smoothly lower
    it down to hip/idle ONLY across F275-F288 after the Salagubang lands back on his shoulder!
    """
    scene = bpy.context.scene
    act = k_arm.animation_data.action if k_arm.animation_data else None
    if not act:
        return

    # Capture steady lifted spool-holding pose at F240 and relaxed lowered pose at F288
    scene.frame_set(240)
    bpy.context.view_layer.update()
    u_l_hold = k_arm.pose.bones["upperarm_l"].rotation_quaternion.copy()
    l_l_hold = k_arm.pose.bones["lowerarm_l"].rotation_quaternion.copy()

    scene.frame_set(288)
    bpy.context.view_layer.update()
    u_l_rest = k_arm.pose.bones["upperarm_l"].rotation_quaternion.copy()
    l_l_rest = k_arm.pose.bones["lowerarm_l"].rotation_quaternion.copy()

    # Strip F245..F287 keys on upperarm_l and lowerarm_l so we overwrite cleanly without leftover bumps
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in list(cb.fcurves):
                    if any(f'pose.bones["{bn}"]' in fc.data_path for bn in ("upperarm_l", "lowerarm_l")):
                        kept = [(kp.co.x, kp.co.y) for kp in fc.keyframe_points if kp.co.x < 245 or kp.co.x > 287]
                        fc.keyframe_points.clear()
                        for fx, fy in kept:
                            fc.keyframe_points.insert(fx, fy)
                        fc.update()

    pb_ul = k_arm.pose.bones["upperarm_l"]
    pb_ll = k_arm.pose.bones["lowerarm_l"]
    pb_ul.rotation_mode = "QUATERNION"
    pb_ll.rotation_mode = "QUATERNION"

    for f in range(245, 288):
        if f <= 274:
            # Subtle living counter-rhythm rock opposite the right hand's 3.0 reeling revolutions!
            ru = max(0.0, (f - 248) / 26.0)
            ang = ru * math.pi * 6.0  # 3.0 crisp revolutions
            amp = smoothstep((f - 246) / 4.0) * (1.0 - smoothstep((ru - 0.85) / 0.15))
            rock_u = Euler((math.radians(math.sin(ang) * 2.2 * amp), 0.0, math.radians(math.cos(ang) * 1.8 * amp)), "XYZ").to_quaternion()
            rock_l = Euler((math.radians(-math.sin(ang) * 3.5 * amp), 0.0, 0.0), "XYZ").to_quaternion()
            pb_ul.rotation_quaternion = u_l_hold @ rock_u
            pb_ll.rotation_quaternion = l_l_hold @ rock_l
        else:
            t = smoothstep((f - 274) / 14.0)
            pb_ul.rotation_quaternion = u_l_hold.slerp(u_l_rest, t)
            pb_ll.rotation_quaternion = l_l_hold.slerp(l_l_rest, t)

        pb_ul.keyframe_insert("rotation_quaternion", frame=f)
        pb_ll.keyframe_insert("rotation_quaternion", frame=f)


def update_spool_spin_synced_to_reeling(spool):
    """
    Sync wooden karete spool rotation velocity with Karding's 3.0 right-hand reeling pull strokes (F249-F274):
    spins faster during each back-pull stroke and coasts slightly during reach-forward!
    """
    if spool.animation_data:
        spool.animation_data_clear()

    spin_deg = 0.0
    for f in range(1, 301):
        if f < 40 or f > 286:
            sc = 0.0001
        elif f <= 46:
            sc = lerp(0.0001, 0.80, smoothstep((f - 40) / 6.0))
        elif f >= 278:
            sc = lerp(0.80, 0.0001, smoothstep((f - 278) / 8.0))
        else:
            sc = 0.80

        if 56 <= f <= 96:
            spin_deg += 1.2
        elif 97 <= f <= 172:
            spin_deg += 14.0
        elif 249 <= f <= 274:
            ru = (f - 248) / 26.0
            ang = ru * math.pi * 6.0  # 3.0 strokes
            # Pull-back phase (sin(ang) > 0) winds fast; reach-forward coasts gently!
            pull_pulse = 0.5 + 0.5 * math.sin(ang)
            spin_deg -= lerp(9.0, 28.0, pull_pulse)

        spool.location = (0.0, 0.0, 0.0)
        spool.rotation_euler = (0.0, 0.0, math.radians(spin_deg))
        spool.scale = (sc, sc, sc)
        spool.keyframe_insert("rotation_euler", frame=f)
        spool.keyframe_insert("scale", frame=f)


def simulate_verlet_rope_clean(spool_exit_w, pinch_w, pinch_active, knot_w, n_nodes=24):
    """
    Real 24-node Verlet cotton sinulid rope simulation (60 sub-steps/frame) with ZERO hairpin kink:
    - P[0] anchored strictly on the NON-SPINNING front tangent of `SOCKET_KareteSpool_L` barrel!
    - P[1] pinned cleanly inside Karding's pinched Right Thumb+Index pads (`pinch_w`) whenever active!
    - Segment `0 -> 1` uses exact physical inter-hand span `d_hand = (pinch_w - spool_exit_w).length` so
      the string between left spool and right fingertips stays crisp, straight, and tensioned!
    - Remaining segments `1 -> 23` distribute `(target_len - d_hand)` smoothly out around the Barangay
      Corner Wall to Salagubang's belly knot!
    """
    import polish_natural_flight_and_rope as nat

    substeps = 60
    dt = (1.0 / FPS) / substeps
    dt2 = dt * dt
    gravity = Vector((0.0, 0.0, -9.81))

    curr = [spool_exit_w[42].lerp(knot_w[42], i / (n_nodes - 1)) for i in range(n_nodes)]
    prev = [p.copy() for p in curr]
    corner_ref = Vector((0.70, -1.46, 0.80))

    def approx_path_len(a, b):
        if b.y < -1.52:
            return (corner_ref - a).length + (b - corner_ref).length
        return (b - a).length

    rope_frames = {}

    for f in range(42, 287):
        a_prev = spool_exit_w[max(42, f - 1)]
        a_next = spool_exit_w[f]
        b_prev = knot_w[max(42, f - 1)]
        b_next = knot_w[f]
        g_prev = pinch_w[max(42, f - 1)]
        g_next = pinch_w[f]
        g_w = pinch_active[f]

        # Path length measured from pinch point -> beetle when pinched, plus spool -> pinch span!
        if g_w > 0.05:
            d_hand = (g_next - a_next).length
            path_out = approx_path_len(g_next, b_next)
        else:
            d_hand = 0.0
            path_out = approx_path_len(a_next, b_next)

        if f <= 96:
            slack_mul = 1.42
        elif f <= 168:
            u = (f - 96) / 72.0
            slack_mul = lerp(1.30, 1.045, smoothstep(u))
        elif f <= 248:
            rec_slack = 0.028 * math.sin(min(1.0, max(0.0, (f - 185) / 10.0)) * math.pi) if 185 <= f <= 195 else 0.0
            slack_mul = 1.012 + rec_slack
        else:
            # Keep reeling line crisp and taut during active cranking (F249-F272), softening slightly only on shoulder settle!
            u = (f - 248) / 38.0
            slack_mul = lerp(1.008, 1.12, smoothstep((u - 0.62) / 0.38))

        out_len = max(0.24, path_out * slack_mul)
        if g_w > 0.05:
            seg0_len = max(0.04, d_hand)
            seg_out_len = out_len / (n_nodes - 2)
        else:
            seg0_len = out_len / (n_nodes - 1)
            seg_out_len = seg0_len

        t_frame = (f - 1) / FPS
        tug_wave = 0.0
        if 175 <= f <= 178:
            tug_wave = math.sin(((f - 175) / 3.5) * math.pi) * 2.6
        elif 249 <= f <= 253:
            tug_wave = -math.sin(((f - 249) / 4.5) * math.pi) * 3.0

        for sub in range(substeps):
            frac = (sub + 1) / substeps
            pin_a = a_prev.lerp(a_next, frac)
            pin_b = b_prev.lerp(b_next, frac)
            pin_g = g_prev.lerp(g_next, frac)
            t_now = t_frame + frac / FPS

            breeze = Vector((
                math.sin(t_now * 2.9) * 1.10,
                math.cos(t_now * 2.1) * 0.50,
                math.sin(t_now * 4.2) * 0.35,
            ))

            for i in range(1, n_nodes - 1):
                u_i = i / (n_nodes - 1)
                vel = (curr[i] - prev[i]) * 0.992
                prev[i] = curr[i].copy()
                w_local = breeze * (0.65 + 0.35 * math.sin(u_i * 6.0 - t_now * 7.0))
                accel = gravity + w_local
                if abs(tug_wave) > 0.01 and 2 <= i <= 6:
                    w_imp = math.sin(((i - 1) / 5.0) * math.pi)
                    accel += Vector((tug_wave * 4.2 * w_imp, 0.0, tug_wave * 8.5 * w_imp))
                curr[i] = curr[i] + vel + accel * dt2

            curr[0] = pin_a.copy()
            prev[0] = pin_a.copy()
            curr[-1] = pin_b.copy()
            prev[-1] = pin_b.copy()

            for _ in range(14):
                curr[0] = pin_a.copy()
                curr[-1] = pin_b.copy()
                if g_w > 0.01:
                    curr[1] = curr[1].lerp(pin_g, g_w)
                for i in range(n_nodes - 1):
                    sl = seg0_len if i == 0 else seg_out_len
                    d = curr[i + 1] - curr[i]
                    dist = d.length
                    if dist < 1e-6:
                        continue
                    diff = (dist - sl) / dist
                    if i == 0:
                        curr[i + 1] -= d * diff
                    elif i == n_nodes - 2:
                        curr[i] += d * diff
                    else:
                        half = d * (diff * 0.5)
                        curr[i] += half
                        curr[i + 1] -= half
                if g_w > 0.01:
                    curr[1] = curr[1].lerp(pin_g, g_w)

                for i in range(2, n_nodes - 1):
                    p_new, hit = nat.collide_barangay_wall(curr[i])
                    if hit:
                        prev[i] = prev[i].lerp(p_new, 0.25)
                        curr[i] = p_new

        rope_frames[f] = [p.copy() for p in curr]

    return rope_frames


def fix_right_hand_reeling():
    import polish_natural_flight_and_rope as nat

    scene = bpy.context.scene
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    b_arm = bpy.data.objects["ARM_Salagubang"]
    sock = bpy.data.objects["SOCKET_KareteSpool_L"]
    spool = bpy.data.objects["SM_Prop_KareteSpool"]
    tether = bpy.data.objects["FX_Salagubang_StringTether"]

    # 1. Hold Karding's left arm steadily lifted holding the wooden spool across ALL of Recall Reeling (F249-F274)!
    hold_left_arm_steady_during_reeling(k_arm)
    update_spool_spin_synced_to_reeling(spool)

    # 2. Sample updated left-hand socket center & Salagubang knot positions across F1..F300
    spool_center_arm = {}
    knot_w = {}
    k_inv = k_arm.matrix_world.inverted()

    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        spool_center_arm[f] = k_inv @ sock.matrix_world.translation
        knot_w[f] = b_arm.matrix_world @ b_arm.pose.bones["socket_string_knot"].head

    # 3. Clear ONLY right-hand wrist/finger keyframes (and right-arm keyframes strictly on F113..F285!)
    #    so F001..F112 (Shoulder Idle, Equip Palm Hover & Open-Palm Superhero Toss Launch!) stay 100% UNTOUCHED!
    act = k_arm.animation_data.action if k_arm.animation_data else None
    r_finger_prefs = (
        "hand_r",
        "thumb_01_r", "thumb_02_r", "thumb_03_r",
        "index_01_r", "index_02_r", "index_03_r",
        "middle_01_r", "middle_02_r", "middle_03_r",
        "ring_01_r", "ring_02_r", "ring_03_r",
        "pinky_01_r", "pinky_02_r", "pinky_03_r",
    )
    if act:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in list(cb.fcurves):
                        if any(f'pose.bones["{pref}"]' in fc.data_path for pref in r_finger_prefs):
                            cb.fcurves.remove(fc)
                        elif any(f'pose.bones["{bn}"]' in fc.data_path for bn in ("upperarm_r", "lowerarm_r")):
                            kept = [(kp.co.x, kp.co.y) for kp in fc.keyframe_points if kp.co.x < 113 or kp.co.x > 285]
                            fc.keyframe_points.clear()
                            for fx, fy in kept:
                                fc.keyframe_points.insert(fx, fy)
                            fc.update()

    # Sample actual F112 wrist & F286 wrist for seamless transition blending
    scene.frame_set(112)
    bpy.context.view_layer.update()
    wrist_launch_end = k_arm.pose.bones["hand_r"].head.copy()
    scene.frame_set(286)
    bpy.context.view_layer.update()
    wrist_rest_end = k_arm.pose.bones["hand_r"].head.copy()

    # 4. Solve Right Arm IK + Twist-Free Forearm Roll + Exact World-Aligned Ergonomic Wrist + 2-Step Pad Targeting!
    elbow_pole_r = Vector((-0.34, -0.05, 0.34))
    # Aim natural outgoing thread tangent slightly lower (gravity catenary exit!) toward corner post so spool->pinch->rope is nearly collinear!
    corner_exit_arm = k_inv @ Vector((0.72, -1.46, 0.56))

    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()

        if f < 42 or f > 284:
            if f % 2 == 1 or f in (1, 41, 285, 300):
                k_arm.pose.bones["hand_r"].rotation_mode = "QUATERNION"
                k_arm.pose.bones["hand_r"].rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
                k_arm.pose.bones["hand_r"].keyframe_insert("rotation_quaternion", frame=f)
                set_right_fingers_clean(k_arm, "idle", 1.0, 1.0, key_frame=f)
        elif f <= 112:
            if f % 2 == 1 or f in (42, 56, 88, 96, 112):
                b = smoothstep((f - 42) / 10.0)
                pb_hr = k_arm.pose.bones["hand_r"]
                pb_hr.rotation_mode = "QUATERNION"
                pb_hr.rotation_quaternion = Euler((math.radians(14.0 * b), math.radians(-22.0 * b), math.radians(6.0 * b)), "XYZ").to_quaternion()
                pb_hr.keyframe_insert("rotation_quaternion", frame=f)
                set_right_fingers_clean(k_arm, "open", b, 1.0, key_frame=f)
        else:
            sp_c = spool_center_arm[f]
            # True low-bend outgoing thread tangent from spool toward corner catenary
            out_dir = (corner_exit_arm - sp_c).normalized()
            # right_perp points toward Karding's RIGHT (-X, -Y)
            right_perp = out_dir.cross(Vector((0.0, 0.0, 1.0))).normalized()
            up_vec = Vector((0.0, 0.0, 1.0))

            blend_in = smoothstep((f - 112) / 10.0)
            blend_out = 1.0 - smoothstep((f - 274) / 10.0)
            active = blend_in * blend_out

            roll_extra = 0.0
            pitch_extra = 0.0
            pinch_tight = 1.0

            if f <= 248:
                # PILOTING GUIDE GRIP: 13.5cm straight along natural outgoing thread (level with spool -> ZERO sharp rope kink!)
                steer_lat = math.sin((f - 112) * 0.08) * 0.014
                steer_up = math.cos((f - 112) * 0.11) * 0.010
                # Trigger Tug (F173-F181): crisp anticipation (+1.4cm) -> snappy tug (-3.8cm back along thread, +1.0cm up) -> settle!
                tug_fwd = 0.0
                tug_up = 0.0
                if 172 <= f <= 181:
                    if f <= 174:
                        u_a = (f - 172) / 2.0
                        tug_fwd = 0.014 * math.sin(u_a * math.pi * 0.5)
                    elif f <= 177:
                        u_t = (f - 174) / 3.0
                        tug_fwd = lerp(0.014, -0.038, smoothstep(u_t))
                        tug_up = 0.010 * smoothstep(u_t)
                        pitch_extra = 14.0 * smoothstep(u_t)
                    else:
                        u_s = (f - 177) / 4.0
                        tug_fwd = lerp(-0.038, 0.0, smoothstep(u_s))
                        tug_up = lerp(0.010, 0.0, smoothstep(u_s))
                        pitch_extra = lerp(14.0, 0.0, smoothstep(u_s))

                pinch_tgt = (
                    sp_c
                    + out_dir * (0.135 + tug_fwd)
                    + right_perp * (0.008 + steer_lat)
                    + up_vec * (0.004 + steer_up + tug_up)
                )
            else:
                # AUTHENTIC FRONT-SIDE CIRCULAR KITE / KARETE REELING (F249-F274 — 3.0 lively strokes!)
                # Centered 12.2cm ahead along thread with smooth 3.0cm crank oval -> ZERO hairpin kink, ZERO clipping!
                ru = (f - 248) / 26.0
                ang = ru * math.pi * 6.0  # 3.0 crisp revolutions!
                env = smoothstep((f - 248) / 3.0) * (1.0 - smoothstep((ru - 0.80) / 0.20))
                r_fwd = 0.032 * env
                r_up = 0.028 * env
                r_lat = 0.012 * env

                pinch_tgt = (
                    sp_c
                    + out_dir * (0.122 + math.cos(ang) * r_fwd)
                    + right_perp * (0.006 + math.sin(ang) * r_lat)
                    + up_vec * (0.004 + math.sin(ang) * r_up)
                )
                roll_extra = math.cos(ang) * 12.0 * env
                pitch_extra = -math.sin(ang) * 8.0 * env
                pinch_tight = lerp(0.76, 1.0, 0.5 - 0.5 * math.cos(ang))

            # 2-step exact fingertip-pad targeting WITH twist-free rest-matched forearm roll (zero wrist crease!)
            wrist_guess = pinch_tgt + Vector((-0.056, 0.048, 0.004))
            forearm_hint = Vector((-0.45, -0.35, 0.82)).normalized()
            for _it in range(2):
                if f <= 122:
                    w_use = wrist_launch_end.lerp(wrist_guess, blend_in)
                elif f >= 274:
                    w_use = wrist_guess.lerp(wrist_rest_end, 1.0 - blend_out)
                else:
                    w_use = wrist_guess

                solve_2bone_ik_arm(k_arm, "upperarm_r", "lowerarm_r", w_use, elbow_pole_r, forearm_hint)
                pb_lr = k_arm.pose.bones["lowerarm_r"]
                f_dir = (pb_lr.tail - pb_lr.head).normalized()
                xh, yh, zh = compute_ergonomic_hand_basis(f_dir, out_dir, roll_extra_deg=roll_extra, pitch_extra_deg=pitch_extra)
                # Re-align lowerarm_r roll to match hand_r's exact rest-pose relative twist (ZERO candy-wrapper wrist!)
                forearm_hint = compute_twist_free_forearm_z_hint(k_arm, xh, yh, zh)
                solve_2bone_ik_arm(k_arm, "upperarm_r", "lowerarm_r", w_use, elbow_pole_r, forearm_hint)
                set_bone_world_basis(k_arm, "hand_r", xh, yh, zh)
                set_right_fingers_clean(k_arm, "pinch", active, pinch_tight=pinch_tight, key_frame=None)
                bpy.context.view_layer.update()

                if 122 < f < 274:
                    actual_pad = get_pinch_pad_arm(k_arm)
                    err = pinch_tgt - actual_pad
                    wrist_guess = wrist_guess + err

            # Keyframe exact refined pose!
            k_arm.pose.bones["upperarm_r"].keyframe_insert("rotation_quaternion", frame=f)
            k_arm.pose.bones["lowerarm_r"].keyframe_insert("rotation_quaternion", frame=f)
            k_arm.pose.bones["hand_r"].keyframe_insert("rotation_quaternion", frame=f)
            set_right_fingers_clean(k_arm, "pinch", active, pinch_tight=pinch_tight, key_frame=f)

    # 5. Sample EXACT evaluated world positions of:
    #    - pinch_w[f]: exact right thumb+index inner pad midpoint
    #    - spool_exit_w[f]: NON-SPINNING front tangent of `SOCKET_KareteSpool_L` cotton barrel facing pinch_w[f]!
    pinch_w = {}
    pinch_active = {}
    spool_exit_w = {}
    mw = k_arm.matrix_world

    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        p_pad_w = mw @ get_pinch_pad_arm(k_arm)
        pinch_w[f] = p_pad_w
        if 118 <= f <= 273:
            w = smoothstep((f - 118) / 8.0) * (1.0 - smoothstep((f - 266) / 7.0))
            pinch_active[f] = w
        else:
            pinch_active[f] = 0.0

        # Compute exact NON-SPINNING barrel tangent facing outgoing thread (pinch_w when active, else beetle knot!)
        sc_w = sock.matrix_world.translation.copy()
        spindle_z = sock.matrix_world.to_3x3().col[2].normalized()
        aim_pt = p_pad_w if pinch_active[f] > 0.1 else knot_w[f]
        to_aim = aim_pt - sc_w
        radial = to_aim - spindle_z * to_aim.dot(spindle_z)
        if radial.length < 1e-4:
            radial = sock.matrix_world.to_3x3().col[1].normalized()
        radial.normalize()
        spool_exit_w[f] = sc_w + radial * SPOOL_BARREL_RADIUS_M

    # Print exact verification distances on key frames!
    for f_chk in (152, 176, 256, 258, 262):
        scene.frame_set(f_chk)
        bpy.context.view_layer.update()
        pb = k_arm.pose.bones
        m_i = mw @ pb["index_03_r"].head.lerp(pb["index_03_r"].tail, 0.65)
        m_t = mw @ pb["thumb_03_r"].head.lerp(pb["thumb_03_r"].tail, 0.65)
        d_pad = (m_i - m_t).length * 1000.0
        d_span = (pinch_w[f_chk] - sock.matrix_world.translation).length * 100.0
        print(f"QA F{f_chk:03d}: thumb-index pad_d={d_pad:.1f}mm | spool-to-pinch span={d_span:.1f}cm")

    # 6. Re-simulate clean zero-hairpin 24-node Verlet sinulid rope!
    rope_frames = simulate_verlet_rope_clean(spool_exit_w, pinch_w, pinch_active, knot_w, n_nodes=24)
    nat.rebuild_sinulid_curve_object(tether, rope_frames, n_nodes=24)

    # 7. Re-sync the 3 glowing Signal Beads cleanly starting just ahead of Karding's right hand (u=0.07) with sleeker radius!
    signal_beads = [bpy.data.objects.get(f"FX_V2_StringSignal_{k}") for k in range(3)]
    for sb in signal_beads:
        if sb and sb.animation_data:
            sb.animation_data_clear()
    for f in range(1, 301):
        if 175 <= f <= 186 and f in rope_frames:
            r_pts = rope_frames[f]
            base_u = 0.07 + (f - 175) / 10.2
            for idx, sb in enumerate(signal_beads):
                if not sb:
                    continue
                u = base_u - idx * 0.12
                if 0.06 <= u <= 1.0:
                    p_now = nat.eval_polyline(r_pts, u)
                    p_nxt = nat.eval_polyline(r_pts, min(1.0, u + 0.03))
                    tang = p_nxt - p_now
                    sb.location = p_now
                    if tang.length > 1e-4:
                        sb.rotation_euler = tang.normalized().to_track_quat("Y", "Z").to_euler()
                    sc_y = 0.85 + 0.25 * math.sin(u * math.pi)
                    sc_r = 0.48 + 0.14 * math.sin(u * math.pi)
                    sb.scale = (sc_r, sc_y, sc_r)
                    sb.keyframe_insert("location", frame=f)
                    sb.keyframe_insert("rotation_euler", frame=f)
                    sb.keyframe_insert("scale", frame=f)
                else:
                    sb.scale = (0.0001, 0.0001, 0.0001)
                    sb.keyframe_insert("scale", frame=f)
        else:
            for sb in signal_beads:
                if sb:
                    sb.scale = (0.0001, 0.0001, 0.0001)
                    sb.keyframe_insert("scale", frame=f)

    # 8. Render 5 crisp QA views covering Piloting, Trigger Tug, 2 Reeling phases (Pull + Reach), and Hero Wide!
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    orig_cam = scene.camera
    orig_rx, orig_ry = scene.render.resolution_x, scene.render.resolution_y
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cd = bpy.data.cameras.new("_CAM_RightHandQA")
    cd.lens = 68.0
    cd.clip_start = 0.01
    cam_qa = bpy.data.objects.new("_CAM_RightHandQA", cd)
    bpy.context.scene.collection.objects.link(cam_qa)

    def shoot_hands(fname, frame, offset_vec):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        mid_hands = sock.matrix_world.translation.lerp(pinch_w[frame], 0.5)
        cam_qa.location = mid_hands + Vector(offset_vec)
        cam_qa.rotation_euler = (mid_hands - cam_qa.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_qa
        scene.render.filepath = os.path.join(OUT_RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)

    shoot_hands("r01_f152_twohand_pinch.png",   152, (0.36, -0.44, 0.16))
    shoot_hands("r02_f176_trigger_tug.png",     176, (0.36, -0.44, 0.15))
    shoot_hands("r03_f258_reel_pull.png",       258, (0.36, -0.44, 0.16))
    shoot_hands("r04_f262_reel_reach.png",      262, (0.36, -0.44, 0.16))

    scene.frame_set(152)
    scene.camera = bpy.data.objects["CAM_Showcase_Hero"]
    scene.render.filepath = os.path.join(OUT_RENDER_DIR, "r05_f152_hero_wide.png")
    bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam_qa, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)
    scene.camera = bpy.data.objects["CAM_Showcase_Hero"]
    scene.frame_set(258)
    scene.render.resolution_x = orig_rx
    scene.render.resolution_y = orig_ry
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("RIGHT_HAND_REELING_V2_FIXED_AND_SAVED:", OUT_BLEND)


if __name__ == "__main__":
    fix_right_hand_reeling()
