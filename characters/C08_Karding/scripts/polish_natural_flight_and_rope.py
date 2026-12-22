"""
Natural Organic Salagubang Flight + Real 24-Node Verlet Sinulid Rope Physics (Blender 5.3)
Runs live inside C08_Karding_Skill1_Salagubang.blend via MCP or headless bpy.

Upgrades:
1. Organic June-Beetle Flight (F001-F300 @ 30fps, every frame keyframed):
   - Authentic heavy-bodied nose-up Salagubang helicopter posture (~26-34 deg pitch)
   - Real 5-frame gravity dip-and-catch right after Karding's palm toss (F098-F106)
   - Velocity & centripetal-acceleration driven aerodynamic banking (up to +-46 deg roll)
   - Slight wide corner overshoot (F172-F175) & subtle elastic bounce-back when sinulid leash locks taut!
   - Multi-harmonic organic hovering drift, 30Hz wing-buzz micro-bob, snappy Pollen Dart recoil (F185-F196)
   - Realistic string-tugged initial backward yank on Recall (F249-F254), air-brake landing flare, reaching legs &
     asymmetric Pixar elytra close (1-frame L/R offset)!
2. Real 24-Node Verlet Physics Sinulid Rope (60 sub-steps/frame, exact corner-wall collision!):
   - Anchored 1:1 to Karding's wooden karete spool rim & Salagubang's evaluated `socket_string_knot` bone
   - Real gravity catenary sag (soft hanging U-loop during equip, sweeping S-drag curves during corner flight,
     realistic slight natural sag even at taut max-leash!)
   - Real physical transverse wave impulse down the string when Karding tugs to fire (F175) & reels in (F249)
   - Exact 3D collision + friction sliding cleanly around the Barangay Corner Wall pilaster post!
3. Syncs Karding's right hand (string tug + circular reel-in), Flight Pollen Ribbon, Wake Sparkles,
   3 Signal Beads, Muzzle Pop, Pollen Dart launch origin, and smooth lag-damped Beetle POV camera!
"""

import math
import os
import bpy
from mathutils import Vector, Euler, Matrix

OUT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_salagubang_natural"

FPS = 30.0
JUMONG_POS = Vector((1.42, -3.55, 0.0))


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def lerp(a, b, t):
    return a + (b - a) * t


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (u ** 3) * p0 + 3 * (u ** 2) * t * p1 + 3 * u * (t ** 2) * p2 + (t ** 3) * p3


def clear_obj_action(obj):
    if obj and obj.animation_data:
        obj.animation_data_clear()


def set_beetle_bone_world(arm_b, bname, euler_deg):
    pb = arm_b.pose.bones[bname]
    rot_w = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_matrix()
    bm = pb.bone.matrix_local.to_3x3()
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (bm.transposed() @ rot_w @ bm).to_euler("XYZ")


# ==============================================================================
# 1. ORGANIC SALAGUBANG TRAJECTORY & AERODYNAMIC ORIENTATION ENGINE
# ==============================================================================
def compute_organic_beetle_positions(shoulder_w, palm_w):
    """
    Generate frame-by-frame (F001..F300) natural beetle world positions with:
    - Cute clumsy gravity dip on shoulder hop & palm toss launch
    - Multi-harmonic organic hover weaving (never a mechanical sine loop!)
    - Wide centripetal corner swoop + slight overshoot & elastic tether bounce-back at F172-F181
    - Snappy Pollen Dart recoil kickback at F185-F196
    - String-tugged backward pull initiation on Recall (F249-F254) + curved brake-landing!
    """
    scout_base = Vector((1.14, -2.24, 1.02))
    jumong_chest = JUMONG_POS + Vector((0.0, 0.0, 0.56))
    pos = {}
    flying = {}
    recoil_map = {}

    for f in range(1, 301):
        t_s = (f - 1) / FPS
        # Subtle multi-frequency natural insect hover tremor (layered irrational harmonics!)
        buzz_z = (math.sin(t_s * 34.0) * 0.0045 + math.sin(t_s * 11.3) * 0.009)
        drift_x = math.sin(t_s * 2.7 + 0.4) * 0.032 + math.sin(t_s * 6.1) * 0.014
        drift_y = math.cos(t_s * 2.2 + 1.1) * 0.024 + math.sin(t_s * 5.3) * 0.010
        drift_z = math.sin(t_s * 3.4 + 0.7) * 0.026 + math.cos(t_s * 7.8) * 0.008

        sh = shoulder_w[f]
        pm = palm_w[f]
        rec = 0.0

        if f <= 38:
            # Perched snugly on Karding's left shoulder collar
            p = sh.copy()
            ff = 0.0

        elif f <= 56:
            # Anticipation hop off shoulder -> clumsy gravity dip -> catch air over palm!
            u = (f - 38) / 18.0
            t = ease_in_out_cubic(u)
            p_end = pm + Vector((0.0, -0.03, 0.11))
            # Hop up first, tiny dip at u=0.55 as heavy body catches air, settle hovering!
            arc_z = math.sin(u * math.pi) * 0.13 - math.sin(max(0.0, (u - 0.35) / 0.65) * math.pi) * 0.035
            p = sh.lerp(p_end, t) + Vector((math.sin(u * math.pi) * 0.05, 0.0, arc_z))
            ff = smoothstep((f - 39) / 7.0)

        elif f <= 96:
            # Alive, eager June-beetle buzz hover above Karding's right palm (irregular playful weave!)
            u = (f - 56) / 40.0
            weave_x = math.sin(u * math.pi * 2.15) * 0.078 + math.sin(u * math.pi * 4.6) * 0.022
            weave_y = math.sin(u * math.pi * 3.8 + 0.5) * 0.042
            weave_z = 0.125 + math.cos(u * math.pi * 2.3) * 0.030 + buzz_z
            # Slight downward anticipation pull as Karding dips his hand at F89-F96!
            dip = smoothstep((f - 88) / 8.0)
            p = pm + Vector((weave_x * (1.0 - 0.5 * dip), weave_y - 0.03, weave_z - 0.035 * dip))
            ff = 1.0

        elif f <= 182:
            # LAUNCH WITH REAL OPEN-AIR GRAVITY DIP-AND-CATCH (F97-F110) -> WIDE CENTRIPETAL CORNER SWOOP -> ELASTIC LEASH CATCH!
            u = (f - 96) / 86.0
            t = ease_in_out_cubic(u)
            p0 = palm_w[96] + Vector((-0.02, -0.06, 0.14))
            p1 = Vector((0.88, -0.76, 1.24))       # sweeps high & wide clearing corner post by >30cm!
            p2 = Vector((1.56, -1.58, 1.14))       # wide organic centripetal swing outside corner pillar!
            p3 = scout_base
            p = cubic_bezier(p0, p1, p2, p3, t)

            # 1) Authentic heavy-beetle open-air toss arc + brief gravity catch dip right above Karding's tossed palm (F97-F114)!
            if f <= 116:
                gu = (f - 96) / 20.0
                # Toss lifts cleanly up (+0.26m) off palm first, then dips 0.08m mid-air as heavy beetle catches lift!
                toss_lift = math.sin(min(1.0, gu * 1.45) * math.pi) * 0.28
                grav_dip = -0.10 * math.sin(min(1.0, max(0.0, (gu - 0.22) / 0.58)) * math.pi)
                p.z += toss_lift + grav_dip

            # 2) Organic undulating flight bob & gentle breeze sway along the corner arc
            p.x += math.sin(t_s * 4.8) * 0.045 * math.sin(u * math.pi)
            p.z += (math.sin(t_s * 6.5) * 0.038 + buzz_z) * math.sin(u * math.pi)

            # 3) REAL ELASTIC LEASH OVERSHOOT & BOUNCE-BACK (F166-F182) as the sinulid hits max length!
            if f >= 164:
                lu = (f - 164) / 18.0
                # Overshoots outward (+0.16m toward Jumong/left) at F173, then elastically recoils back by F180!
                overshoot = math.sin(lu * math.pi * 1.35) * math.exp(-lu * 1.4) * 0.19
                out_dir = Vector((0.55, -0.82, 0.12)).normalized()
                p += out_dir * overshoot
            ff = 1.0

        elif f <= 248:
            # Alive hovering scout stance facing Jumong: organic multi-harmonic drift + brisk Pollen Shot recoil (F185-F196)
            # + slight elastic strain against taut string!
            to_j = (jumong_chest - scout_base).normalized()
            # Quick dampened recoil kickback when firing Pollen Dart at F185!
            if 185 <= f <= 199:
                ru = (f - 185) / 14.0
                rec = math.sin(min(1.0, ru * 2.2) * math.pi) * math.exp(-ru * 2.1)
                if ru > 0.45:
                    rec = max(0.0, (1.0 - (ru - 0.45) / 0.55) * 0.25)
            else:
                rec = 0.0

            # Subtle playful forward-back straining bob against the taut sinulid string!
            tug_bob = math.sin((f - 182) * 0.18) * 0.045
            p = scout_base + Vector((drift_x * 1.4, drift_y * 1.2, drift_z * 1.2 + buzz_z)) - to_j * (0.145 * rec - tug_bob)
            ff = 1.0

        elif f <= 284:
            # RECALL: First gets YANKED backward by Karding's spool tug (F249-F254), then swoops cleanly around corner,
            # air-brakes & settles onto Karding's shoulder with tiny soft bounce!
            if f <= 254:
                # Startled tug backward/inward toward corner as Karding yanks the wooden karete spool!
                yu = (f - 248) / 6.0
                p_start = pos[248]
                p_yank = p_start + Vector((-0.14, 0.22, -0.05))
                p = p_start.lerp(p_yank, ease_out_cubic(yu)) + Vector((0.0, 0.0, buzz_z))
                ff = 1.0
            else:
                u = (f - 254) / 30.0
                t = ease_in_out_cubic(u)
                p0 = pos[254]
                p1 = Vector((1.34, -1.52, 1.20))   # wide clean swoop back around corner pillar!
                p2 = Vector((0.64, -0.78, 1.06))   # arcing smoothly in toward Karding's shoulder
                p3 = sh
                p = cubic_bezier(p0, p1, p2, p3, t)
                # Air-brake flare lift right before touching down (u 0.72..0.94), then soft 8mm settle bounce!
                flare = math.sin(min(1.0, max(0.0, (u - 0.65) / 0.30)) * math.pi) * 0.055
                p.z += flare + buzz_z * (1.0 - smoothstep((u - 0.85) / 0.15))
                ff = 1.0 - smoothstep((f - 277) / 7.0)

        else:
            # Settled happily back on Karding's left shoulder collar (tiny 2-frame settle compress at F285-F287)
            settle = math.sin(min(1.0, (f - 284) / 5.0) * math.pi) * 0.008 if f <= 289 else 0.0
            p = sh - Vector((0.0, 0.0, settle))
            ff = 0.0

        pos[f] = p
        flying[f] = ff
        recoil_map[f] = rec

    return pos, flying, recoil_map


def compute_organic_beetle_rotations(pos, flying, recoil_map):
    """
    Derive natural aerodynamic Pitch, Roll (centripetal bank!), and Yaw directly from the
    actual evaluated velocity & acceleration vectors + authentic nose-up heavy Salagubang hover posture!
    """
    rot = {}
    bank_map = {}
    speed_map = {}
    jumong_chest = JUMONG_POS + Vector((0.0, 0.0, 0.56))

    # Smooth smoothed yaw & roll states for zero jitter
    prev_yaw = math.radians(-18.0)
    prev_roll = 0.0
    prev_pitch = 0.0

    for f in range(1, 301):
        p_prev = pos[max(1, f - 1)]
        p_curr = pos[f]
        p_next = pos[min(300, f + 1)]
        vel = (p_next - p_prev) * (FPS * 0.5)  # m/s
        acc = (p_next - 2.0 * p_curr + p_prev) * (FPS * FPS)  # m/s^2
        spd_xy = math.hypot(vel.x, vel.y)
        speed_map[f] = vel.length

        ff = flying[f]
        rec = recoil_map[f]

        if f <= 38 or f >= 285:
            tgt_yaw = math.radians(-18.0)
            tgt_pitch = 0.0
            tgt_roll = 0.0
        elif f <= 96:
            # Playful hovering above palm — faces gently outward & banks into micro-weave!
            tgt_yaw = math.radians(10.0) - vel.x * 0.85
            # Authentic heavy nose-up June-beetle helicopter hover pitch (~24 deg!)
            tgt_pitch = math.radians(24.0) - vel.y * 0.35
            tgt_roll = max(-0.55, min(0.55, -vel.x * 1.45))
        elif 183 <= f <= 248:
            # Scouting hover facing Jumong! Nose-up heavy beetle hover (~26 deg) + dramatic shot recoil kick (+26 deg!)
            to_j = (jumong_chest - p_curr).normalized()
            tgt_yaw = math.atan2(to_j.x, -to_j.y) + math.sin(f * 0.14) * 0.10
            tgt_pitch = math.radians(24.0 + 28.0 * rec) - vel.z * 0.25
            # Roll slightly with hover drift & breeze
            fwd_xy = Vector((to_j.x, to_j.y, 0.0)).normalized()
            right_xy = Vector((-fwd_xy.y, fwd_xy.x, 0.0))
            lat_v = vel.dot(right_xy)
            tgt_roll = max(-0.42, min(0.42, lat_v * 1.25 + math.sin(f * 0.23) * 0.09))
        elif 249 <= f <= 254:
            # Startled tug backward — stays looking slightly back at Jumong while getting pulled tail-first!
            to_j = (jumong_chest - p_curr).normalized()
            tgt_yaw = math.atan2(to_j.x, -to_j.y)
            tgt_pitch = math.radians(38.0)
            tgt_roll = math.radians(-22.0)
        else:
            # Dynamic flying / corner swoop / recall swoop!
            if spd_xy > 0.18:
                tgt_yaw = math.atan2(vel.x, -vel.y)
            else:
                tgt_yaw = prev_yaw

            # Smooth blend toward Jumong near arrival (F170-F182) or toward shoulder perch near landing (F276-F284)
            if 168 <= f <= 182:
                to_j = (jumong_chest - p_curr).normalized()
                yaw_j = math.atan2(to_j.x, -to_j.y)
                b = smoothstep((f - 168) / 14.0)
                # Shortest angular delta
                dy = math.atan2(math.sin(yaw_j - tgt_yaw), math.cos(yaw_j - tgt_yaw))
                tgt_yaw = tgt_yaw + dy * b
            elif 274 <= f <= 284:
                b = smoothstep((f - 274) / 10.0)
                yaw_land = math.radians(-18.0)
                dy = math.atan2(math.sin(yaw_land - tgt_yaw), math.cos(yaw_land - tgt_yaw))
                tgt_yaw = tgt_yaw + dy * b

            # Aerodynamic pitch: nose tilts slightly down when accelerating fast forward (still slightly nose-up like a beetle!),
            # pitches HIGH (+42 deg) when air-braking to land (F274-F282) or during launch gravity-dip catch!
            if 272 <= f <= 283:
                tgt_pitch = math.radians(40.0 * math.sin(min(1.0, (f - 272) / 11.0) * math.pi))
            elif 97 <= f <= 107:
                tgt_pitch = math.radians(34.0)  # tumbling nose-up off palm toss!
            else:
                tgt_pitch = math.radians(26.0) - min(0.28, spd_xy * 0.08) + vel.z * 0.14

            # True centripetal banking roll from lateral acceleration perpendicular to velocity!
            fwd_xy = Vector((math.sin(tgt_yaw), -math.cos(tgt_yaw), 0.0))
            right_xy = Vector((math.cos(tgt_yaw), math.sin(tgt_yaw), 0.0))
            lat_acc = acc.dot(right_xy)
            tgt_roll = max(-0.80, min(0.80, -math.atan2(lat_acc, 7.5)))

        # Exponential angular smoothing (gives genuine natural physical mass & inertia!)
        alpha = 0.32 if f > 1 else 1.0
        dyaw = math.atan2(math.sin(tgt_yaw - prev_yaw), math.cos(tgt_yaw - prev_yaw))
        prev_yaw = prev_yaw + dyaw * alpha
        prev_pitch = lerp(prev_pitch, tgt_pitch, alpha)
        prev_roll = lerp(prev_roll, tgt_roll, alpha * 0.85)

        rot[f] = Euler((prev_pitch, prev_roll, prev_yaw), "XYZ")
        bank_map[f] = math.degrees(prev_roll)

    return rot, bank_map, speed_map


def animate_organic_beetle_bones(arm_b, f, ff, bank_deg, spd, rec):
    """
    Pose all 17 bones of ARM_Salagubang with organic living-insect secondary motion:
    - Asymmetric 1-frame elytra snap-close on landing (Pixar realism!)
    - High-energy figure-8 amber hindwing beat with slight aerodynamic sweep
    - Velocity-driven leg air-drag tuck during fast swoops + reaching grip legs on landing + frantic kick on recoil!
    - Curious scanning head & independent twinkling lamellate fan antennae!
    """
    for p in arm_b.pose.bones:
        p.rotation_mode = "XYZ"
        p.rotation_euler = (0.0, 0.0, 0.0)
        p.location = (0.0, 0.0, 0.0)
        p.scale = (1.0, 1.0, 1.0)

    t_s = (f - 1) / FPS
    # Slight asymmetric Pixar delay between L and R elytra opening/closing!
    ff_l = max(0.0, min(1.0, ff))
    ff_r = max(0.0, min(1.0, ff * 1.06 - 0.04 if ff < 0.95 else ff))

    # Wingbeat resonance flutter on raised obsidian gull-wing elytra
    vib_e = math.sin(f * 2.4) * 3.8 * ff
    set_beetle_bone_world(arm_b, "elytron_l", (lerp(0.0, 50.0, ff_l) + vib_e, -lerp(0.0, 26.0, ff_l), -lerp(0.0, 42.0, ff_l)))
    set_beetle_bone_world(arm_b, "elytron_r", (lerp(0.0, 50.0, ff_r) - vib_e * 0.8, lerp(0.0, 26.0, ff_r), lerp(0.0, 42.0, ff_r)))

    # Translucent amber hindwings: fast figure-8 buzz stroke while airborne, tucked inside shell when perched!
    if ff < 0.08:
        set_beetle_bone_world(arm_b, "wing_l", (-10.0, 0.0, 82.0))
        set_beetle_bone_world(arm_b, "wing_r", (-10.0, 0.0, -82.0))
        arm_b.pose.bones["wing_l"].scale = (0.30, 0.30, 0.30)
        arm_b.pose.bones["wing_r"].scale = (0.30, 0.30, 0.30)
    else:
        flap = math.sin(f * 2.85) * 38.0 * ff
        sweep = math.cos(f * 2.85) * 14.0 * ff
        set_beetle_bone_world(arm_b, "wing_l", (8.0 + flap * 0.30, -8.0 + flap, 14.0 + sweep))
        set_beetle_bone_world(arm_b, "wing_r", (8.0 + flap * 0.30,  8.0 - flap, -14.0 - sweep))

    # Expressive living head & fan antennae!
    # Head counter-levels slightly against beetle's nose-up body pitch so its masked eyes always look eagerly ahead!
    head_scan_y = math.sin(t_s * 3.2) * 12.0 * (1.0 - 0.5 * ff) + math.sin(t_s * 7.5) * 5.0
    head_tilt_r = math.sin(t_s * 2.1) * 9.0 * (1.0 - ff) - bank_deg * 0.25
    head_pitch = -16.0 * ff + 16.0 * rec
    set_beetle_bone_world(arm_b, "body", (-10.0 * rec, 0.0, 0.0))
    set_beetle_bone_world(arm_b, "head", (head_pitch, head_tilt_r, head_scan_y))

    # Independent lively fan-tipped lamellate antennae (flare excitedly when scouting & spotting Jumong!)
    alert = 1.0 if 175 <= f <= 248 else 0.0
    ant_l_w = math.sin(t_s * 11.0) * 12.0 + math.sin(t_s * 4.3) * 8.0
    ant_r_w = math.sin(t_s * 11.0 + 1.3) * 12.0 + math.cos(t_s * 3.9) * 8.0
    set_beetle_bone_world(arm_b, "antenna_l", (-12.0 * ff - 10.0 * alert + ant_l_w * 0.5, 0.0, 14.0 + 12.0 * alert + ant_l_w))
    set_beetle_bone_world(arm_b, "antenna_r", (-12.0 * ff - 10.0 * alert + ant_r_w * 0.5, 0.0, -14.0 - 12.0 * alert - ant_r_w))

    # Asynchronous 6-leg physics:
    # - Fast flight -> legs tuck slightly back from air drag
    # - Hovering -> gentle dangling kick cycles at staggered phases
    # - Landing flare (F273-F284) -> front & mid legs reach eagerly forward/down to grab Karding's shoulder!
    # - Recoil (rec > 0.1) -> comic startled splayed leg kick!
    drag_back = min(22.0, spd * 6.5) * ff
    land_reach = math.sin(min(1.0, max(0.0, (f - 272) / 12.0)) * math.pi) if 272 <= f <= 284 else 0.0

    k_fl = math.sin(t_s * 14.0 + 0.0) * 12.0 * ff
    k_fr = math.sin(t_s * 14.0 + 2.1) * 12.0 * ff
    k_ml = math.sin(t_s * 12.5 + 1.1) * 10.0 * ff
    k_mr = math.sin(t_s * 12.5 + 3.4) * 10.0 * ff
    k_bl = math.sin(t_s * 11.0 + 0.7) * 14.0 * ff
    k_br = math.sin(t_s * 11.0 + 2.9) * 14.0 * ff

    set_beetle_bone_world(arm_b, "leg_f_l", (12.0 * ff - drag_back * 0.5 + 24.0 * land_reach + 26.0 * rec + k_fl, 0.0, -8.0 * ff))
    set_beetle_bone_world(arm_b, "leg_f_r", (12.0 * ff - drag_back * 0.5 + 24.0 * land_reach + 26.0 * rec + k_fr, 0.0,  8.0 * ff))
    set_beetle_bone_world(arm_b, "leg_m_l", (-drag_back * 0.8 + 16.0 * land_reach + k_ml, 0.0, 6.0 * ff + 18.0 * rec))
    set_beetle_bone_world(arm_b, "leg_m_r", (-drag_back * 0.8 + 16.0 * land_reach + k_mr, 0.0, -6.0 * ff - 18.0 * rec))
    set_beetle_bone_world(arm_b, "leg_b_l", (-14.0 * ff - drag_back - 22.0 * rec + k_bl, 0.0, 10.0 * ff))
    set_beetle_bone_world(arm_b, "leg_b_r", (-14.0 * ff - drag_back - 22.0 * rec + k_br, 0.0, -10.0 * ff))

    for p in arm_b.pose.bones:
        p.keyframe_insert("rotation_euler", frame=f)
        if p.name in ("wing_l", "wing_r"):
            p.keyframe_insert("scale", frame=f)


# ==============================================================================
# 2. REAL 24-NODE VERLET ROPE PHYSICS SIMULATION WITH WALL COLLISION!
# ==============================================================================
def collide_barangay_wall(p):
    """
    Exact 3D padded collision + smooth rounded corner pushout against ENV_CornerWall_* & ground!
    - Wall main slab: X in [-1.62, 0.52], Y in [-1.80, -1.50], Z in [0.0, 1.44]
    - Corner post:    X in [0.34, 0.665], Y in [-1.825, -1.475], Z in [0.0, 1.53]
    Returns (pushed_pos, collided_bool).
    """
    collided = False
    # Ground clearance (cotton thread never sinks underground!)
    if p.z < 0.018:
        p.z = 0.018
        collided = True

    boxes = (
        (-1.62, 0.52, -1.80, -1.50, 0.0, 1.44),
        ( 0.34, 0.668, -1.825, -1.475, 0.0, 1.53),
    )
    for xmin, xmax, ymin, ymax, zmin, zmax in boxes:
        if xmin < p.x < xmax and ymin < p.y < ymax and zmin < p.z < zmax:
            # Find minimum penetration face to push cleanly out!
            dx_l = p.x - xmin
            dx_r = xmax - p.x
            dy_b = p.y - ymin
            dy_f = ymax - p.y
            dz_t = zmax - p.z
            m = min(dx_l, dx_r, dy_b, dy_f, dz_t)
            if m == dx_r:
                p.x = xmax
            elif m == dy_f:
                p.y = ymax
            elif m == dy_b:
                p.y = ymin
            elif m == dz_t:
                p.z = zmax
            else:
                p.x = xmin
            collided = True
    return p, collided


def simulate_verlet_sinulid_rope(spool_w, knot_w, n_nodes=24):
    """
    Simulate a true 24-node physical cotton sinulid thread across F040..F286 with:
    - 60 sub-steps per frame (super stiff, non-stretchy cotton thread!)
    - Real gravity (-9.81 m/s^2) + gentle tropical street breeze + aerodynamic damping
    - Dynamic spool payout & reel-in rope length `L(f)` so it hangs in a lush U-loop during Equip,
      trails with gorgeous sweeping air-drag slack curves during corner flight, pulls taut with natural
      slight catenary droop near max reach, and carries real physical wave ripples when Karding tugs/reels!
    - Exact 3D collision & friction wrapping smoothly around the Barangay Corner Wall post!
    """
    substeps = 60
    dt = (1.0 / FPS) / substeps
    dt2 = dt * dt
    gravity = Vector((0.0, 0.0, -9.81))

    # Initialize straight between F042 anchors
    p0_init = spool_w[42]
    p1_init = knot_w[42]
    curr = [p0_init.lerp(p1_init, i / (n_nodes - 1)) for i in range(n_nodes)]
    prev = [p.copy() for p in curr]

    # Measure shortest corner-cleared path length at each frame to set realistic spool payout length L(f)!
    corner_ref = Vector((0.70, -1.46, 0.80))
    def approx_path_len(a, b):
        if b.y < -1.52:
            return (corner_ref - a).length + (b - corner_ref).length
        return (b - a).length

    rope_frames = {}

    for f in range(42, 287):
        a_prev = spool_w[max(42, f - 1)]
        a_next = spool_w[f]
        b_prev = knot_w[max(42, f - 1)]
        b_next = knot_w[f]

        # Dynamic physical spool length L(f):
        path_d = approx_path_len(a_next, b_next)
        if f <= 96:
            # Playful Equip over palm: generous soft hanging U-loop (~1.42x distance, >= 0.40m)!
            target_len = max(0.40, path_d * 1.45)
        elif f <= 168:
            # Launch & Corner Swoop: spool freely pays out slack (~1.16x path -> soft trailing S-curves & catenary sag!)
            u = (f - 96) / 72.0
            slack_mult = lerp(1.36, 1.075, smoothstep(u))
            target_len = max(0.42, path_d * slack_mult)
        elif f <= 248:
            # Max-leash corner scouting: pulls genuinely taut (1.018x path = taut w/ realistic 6-8cm natural cotton sag — NEVER a stiff steel rod!)
            # Slight extra slack dip right during recoil (F185-F193) as beetle kicks backward toward Karding!
            rec_slack = 0.04 * math.sin(min(1.0, max(0.0, (f - 185) / 10.0)) * math.pi) if 185 <= f <= 195 else 0.0
            target_len = path_d * (1.016 + rec_slack)
        else:
            # Reel-in Recall: pulls taut first (F249-F260), then trails a cute playful slack loop as beetle nears shoulder!
            u = (f - 248) / 38.0
            slack_mult = lerp(1.015, 1.32, smoothstep((u - 0.35) / 0.65))
            target_len = max(0.32, path_d * slack_mult)

        seg_len = target_len / (n_nodes - 1)
        t_frame = (f - 1) / FPS

        # Real physical impulse wave when Karding tugs the spool to trigger the Pollen Dart (F175-F178) or yanks to Recall (F249-F252)!
        tug_wave = 0.0
        if 175 <= f <= 178:
            tug_wave = math.sin(((f - 175) / 3.5) * math.pi) * 2.8
        elif 249 <= f <= 253:
            tug_wave = -math.sin(((f - 249) / 4.5) * math.pi) * 3.4

        for sub in range(substeps):
            frac = (sub + 1) / substeps
            pin_a = a_prev.lerp(a_next, frac)
            pin_b = b_prev.lerp(b_next, frac)
            t_now = t_frame + frac / FPS

            # Subtle gentle barangay breeze swaying the lightweight cotton sinulid!
            breeze = Vector((
                math.sin(t_now * 2.9) * 1.15,
                math.cos(t_now * 2.1) * 0.55,
                math.sin(t_now * 4.2) * 0.40,
            ))

            # Verlet integration step for all interior nodes
            for i in range(1, n_nodes - 1):
                u_i = i / (n_nodes - 1)
                vel = (curr[i] - prev[i]) * 0.992  # realistic light cotton air drag!
                prev[i] = curr[i].copy()
                # Subtle micro-flutter wind wave along the thread
                w_local = breeze * (0.65 + 0.35 * math.sin(u_i * 6.0 - t_now * 7.0))
                accel = gravity + w_local
                # Inject Karding's physical finger-tug impulse near his spool hand (nodes 2..5)!
                if abs(tug_wave) > 0.01 and 1 <= i <= 5:
                    w_imp = math.sin((i / 5.0) * math.pi)
                    accel += Vector((tug_wave * 4.5 * w_imp, 0.0, tug_wave * 9.5 * w_imp))
                curr[i] = curr[i] + vel + accel * dt2

            # Pin endpoints strictly to live spool rim & Salagubang belly knot!
            curr[0] = pin_a.copy()
            prev[0] = pin_a.copy()
            curr[-1] = pin_b.copy()
            prev[-1] = pin_b.copy()

            # Gauss-Seidel distance + wall collision constraint projection (14 iterations per substep!)
            for _ in range(14):
                curr[0] = pin_a.copy()
                curr[-1] = pin_b.copy()
                for i in range(n_nodes - 1):
                    d = curr[i + 1] - curr[i]
                    dist = d.length
                    if dist < 1e-6:
                        continue
                    diff = (dist - seg_len) / dist
                    if i == 0:
                        curr[i + 1] -= d * diff
                    elif i == n_nodes - 2:
                        curr[i] += d * diff
                    else:
                        half = d * (diff * 0.5)
                        curr[i] += half
                        curr[i + 1] -= half

                # Exact 3D Barangay Corner Wall + Ground collision with slight surface friction!
                for i in range(1, n_nodes - 1):
                    p_new, hit = collide_barangay_wall(curr[i])
                    if hit:
                        # Subtle wall edge friction damps unrealistic sliding jitter
                        prev[i] = prev[i].lerp(p_new, 0.25)
                        curr[i] = p_new

        rope_frames[f] = [p.copy() for p in curr]

    return rope_frames


def rebuild_sinulid_curve_object(tether_obj, rope_frames, n_nodes=24):
    """Rebuild FX_Salagubang_StringTether with 24 smooth NURBS points & authentic 2.0mm cotton thread thickness!"""
    c_data = tether_obj.data
    if c_data.animation_data:
        c_data.animation_data_clear()
    if tether_obj.animation_data:
        tether_obj.animation_data_clear()

    c_data.splines.clear()
    c_data.dimensions = "3D"
    c_data.resolution_u = 10
    c_data.bevel_depth = 0.0021  # authentic delicate 2.1mm cotton sinulid thread (not a chunky pipe!)
    c_data.bevel_resolution = 4
    c_data.use_fill_caps = True

    sp = c_data.splines.new("NURBS")
    sp.points.add(n_nodes - 1)
    sp.use_endpoint_u = True
    sp.order_u = 3

    mat_teth = tether_obj.data.materials[0] if tether_obj.data.materials else None
    bsdf_t = None
    if mat_teth and mat_teth.node_tree:
        if mat_teth.node_tree.animation_data:
            mat_teth.node_tree.animation_data_clear()
        bsdf_t = next((n for n in mat_teth.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)

    for f in range(1, 301):
        if f < 44 or f > 284 or f not in rope_frames:
            tether_obj.scale = (0.0001, 0.0001, 0.0001)
            tether_obj.keyframe_insert("scale", frame=f)
            if bsdf_t:
                bsdf_t.inputs["Emission Strength"].default_value = 0.15
                bsdf_t.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        else:
            tether_obj.scale = (1.0, 1.0, 1.0)
            tether_obj.keyframe_insert("scale", frame=f)
            pts = rope_frames[f]
            for i in range(n_nodes):
                p = pts[i]
                sp.points[i].co = (p.x, p.y, p.z, 1.0)
                sp.points[i].keyframe_insert("co", frame=f)
            if bsdf_t:
                # Subtle natural golden tension glow only when string is genuinely pulled taut (F168-F252)!
                tens = smoothstep((f - 165) / 12.0) * (1.0 - smoothstep((f - 252) / 10.0))
                bsdf_t.inputs["Emission Strength"].default_value = lerp(0.14, 1.45, tens)
                bsdf_t.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def eval_polyline(pts, u):
    u = max(0.0, min(1.0, u))
    n = len(pts)
    s = u * (n - 1)
    idx = min(n - 2, int(s))
    return pts[idx].lerp(pts[idx + 1], s - idx)


def resync_flight_vfx_and_cameras(b_pos, b_rot, b_speed, b_flying, rope_frames):
    """
    Re-sync Flight Pollen Ribbon, Wake Sparkles, Equip Swirl, 3 String Signal Beads,
    Muzzle Pop, Pollen Dart Launch Origin, and organic damped Beetle POV camera to the
    new physics-driven Salagubang & Verlet sinulid rope!
    """
    jumong_chest = JUMONG_POS + Vector((0.0, 0.08, 0.56))
    b_fwd = {f: (b_rot[f].to_matrix() @ Vector((0.0, -1.0, 0.0))).normalized() for f in range(1, 301)}

    equip_swirl = bpy.data.objects.get("FX_V2_EquipSwirl")
    flight_ribbon = bpy.data.objects.get("FX_V2_FlightPollenRibbon")
    muzzle_ring = bpy.data.objects.get("FX_V2_MuzzlePopRing")
    dart_core = bpy.data.objects.get("FX_V2_PollenDart_Core")
    dart_swirl_a = bpy.data.objects.get("FX_V2_PollenDart_SwirlA")
    dart_swirl_b = bpy.data.objects.get("FX_V2_PollenDart_SwirlB")
    wake_sparks = [bpy.data.objects.get(f"FX_V2_WakeSpark_{k}") for k in range(1, 11)]
    dart_sparks = [bpy.data.objects.get(f"FX_V2_DartSpark_{k}") for k in range(1, 7)]
    signal_beads = [bpy.data.objects.get(f"FX_V2_StringSignal_{k}") for k in range(3)]
    wing_blurs = [bpy.data.objects.get("FX_Salagubang_WingBlur_L"), bpy.data.objects.get("FX_Salagubang_WingBlur_R")]
    cam_beetle = bpy.data.objects.get("CAM_Beetle_POV")

    for ob in ([equip_swirl, flight_ribbon, muzzle_ring, dart_core, dart_swirl_a, dart_swirl_b, cam_beetle]
               + wake_sparks + dart_sparks + signal_beads + wing_blurs):
        if ob:
            clear_obj_action(ob)
            if ob.type == "CURVE" and ob.data.animation_data:
                ob.data.animation_data_clear()

    launch_origin = b_pos[185] + b_fwd[185] * 0.13 + Vector((0.0, 0.0, 0.02))

    # Smoothly damped Beetle POV camera state so it feels like riding a living buzzing insect (not a bolted GoPro!)
    cam_pos_smooth = b_pos[1] - b_fwd[1] * 0.56 + Vector((0.0, 0.0, 0.25))
    cam_tgt_smooth = b_pos[1] + b_fwd[1] * 1.40

    def hide_f(ob, f):
        if ob:
            ob.scale = (0.0001, 0.0001, 0.0001)
            ob.keyframe_insert("scale", frame=f)

    for f in range(1, 301):
        # Wing blur arcs follow organic flying_factor
        for wb in wing_blurs:
            if wb:
                s = 1.0 if b_flying[f] > 0.55 else 0.0001
                wb.scale = (s, s, s)
                wb.keyframe_insert("scale", frame=f)

        # Equip swirl (F56-F96)
        if equip_swirl:
            if 56 <= f <= 96:
                fade = smoothstep((f - 56) / 8.0) * (1.0 - smoothstep((f - 90) / 6.0))
                equip_swirl.location = b_pos[f] + Vector((0.0, 0.0, -0.015))
                equip_swirl.rotation_euler = (math.radians(16.0), math.radians(12.0), f * 0.24)
                s = max(0.0001, fade)
                equip_swirl.scale = (s, s, s)
                equip_swirl.keyframe_insert("location", frame=f)
                equip_swirl.keyframe_insert("rotation_euler", frame=f)
                equip_swirl.keyframe_insert("scale", frame=f)
            else:
                hide_f(equip_swirl, f)

        # Curved flight pollen ribbon & wake sparkles synced 1:1 to organic beetle motion!
        if 98 <= f <= 278:
            spd = b_speed[f]
            ribbon_vis = smoothstep((spd - 0.35) / 1.10)
            if flight_ribbon and ribbon_vis > 0.02:
                flight_ribbon.scale = (1.0, 1.0, 1.0)
                flight_ribbon.keyframe_insert("scale", frame=f)
                r_pts = flight_ribbon.data.splines[0].points
                n_r = len(r_pts)
                for i in range(n_r):
                    frac_back = (n_r - 1 - i) / (n_r - 1)
                    lag_f = max(97, int(round(f - frac_back * 18.0)))
                    p_lag = b_pos[lag_f] - b_fwd[lag_f] * 0.08 + Vector((0.0, 0.0, 0.02 + math.sin(f * 0.32 + i * 0.6) * 0.012 * frac_back))
                    r_pts[i].co = (p_lag.x, p_lag.y, p_lag.z, 1.0)
                    r_pts[i].radius = (0.04 + 0.96 * (math.sin((i / (n_r - 1)) * math.pi) ** 0.7)) * ribbon_vis
                    r_pts[i].keyframe_insert("co", frame=f)
                    r_pts[i].keyframe_insert("radius", frame=f)
            else:
                hide_f(flight_ribbon, f)

            hover_clear = smoothstep((spd - 0.35) / 1.0)
            for idx, ws in enumerate(wake_sparks):
                if not ws:
                    continue
                lag_f = max(97, f - (idx + 1) * 3)
                phase = f * 0.28 + idx * 1.4
                jitter = Vector((math.sin(phase) * 0.08, math.cos(phase * 0.8) * 0.06, math.sin(phase * 1.2) * 0.05 + 0.02))
                ws.location = b_pos[lag_f] - b_fwd[lag_f] * 0.09 + jitter
                ws.rotation_euler = (0.0, 0.0, phase)
                tw = 0.45 + 0.65 * abs(math.sin(f * 0.42 + idx * 0.95))
                s = max(0.0001, tw * smoothstep((f - 98) / 8.0) * (1.0 - smoothstep((f - 270) / 8.0)) * hover_clear)
                ws.scale = (s, s, s)
                ws.keyframe_insert("location", frame=f)
                ws.keyframe_insert("rotation_euler", frame=f)
                ws.keyframe_insert("scale", frame=f)
        else:
            hide_f(flight_ribbon, f)
            for ws in wake_sparks:
                hide_f(ws, f)

        # 3 Luminous Signal Beads zipping cleanly along the REAL physics-simulated Verlet sinulid curve (F175-F186)!
        if 175 <= f <= 186 and f in rope_frames:
            r_pts = rope_frames[f]
            base_u = (f - 175) / 10.0
            for idx, sb in enumerate(signal_beads):
                if not sb:
                    continue
                u = base_u - idx * 0.14
                if 0.0 <= u <= 1.0:
                    p_now = eval_polyline(r_pts, u)
                    p_nxt = eval_polyline(r_pts, min(1.0, u + 0.03))
                    tang = p_nxt - p_now
                    sb.location = p_now
                    if tang.length > 1e-4:
                        sb.rotation_euler = tang.normalized().to_track_quat("Y", "Z").to_euler()
                    sc = 1.0 + 0.30 * math.sin(u * math.pi)
                    sb.scale = (sc, sc, sc)
                    sb.keyframe_insert("location", frame=f)
                    sb.keyframe_insert("rotation_euler", frame=f)
                    sb.keyframe_insert("scale", frame=f)
                else:
                    hide_f(sb, f)
        else:
            for sb in signal_beads:
                hide_f(sb, f)

        # Muzzle pop & Pollen Dart synced to exact beetle snout position at F185!
        if muzzle_ring:
            if 185 <= f <= 192:
                mt = (f - 185) / 7.0
                muzzle_ring.location = launch_origin
                shot_dir = (jumong_chest - launch_origin).normalized()
                muzzle_ring.rotation_euler = shot_dir.to_track_quat("Z", "Y").to_euler()
                ms = max(0.0001, lerp(0.35, 1.35, ease_out_cubic(mt)) * (1.0 - smoothstep((mt - 0.50) / 0.50)))
                muzzle_ring.scale = (ms, ms, ms)
                muzzle_ring.keyframe_insert("location", frame=f)
                muzzle_ring.keyframe_insert("rotation_euler", frame=f)
                muzzle_ring.keyframe_insert("scale", frame=f)
            else:
                hide_f(muzzle_ring, f)

        if 185 <= f <= 198:
            t = (f - 185) / 13.0
            arc = math.sin(t * math.pi) * 0.13
            pos_d = launch_origin.lerp(jumong_chest, t) + Vector((0.0, 0.0, arc))
            sc_d = lerp(0.65, 1.35, smoothstep(t * 2.2))
            if dart_core:
                dart_core.location = pos_d
                dart_core.rotation_euler = (f * 0.28, f * 0.35, f * 0.22)
                dart_core.scale = (sc_d, sc_d, sc_d)
                dart_core.keyframe_insert("location", frame=f)
                dart_core.keyframe_insert("rotation_euler", frame=f)
                dart_core.keyframe_insert("scale", frame=f)
            for sw, sgn_r, tilt in ((dart_swirl_a, 1.0, 32.0), (dart_swirl_b, -1.0, -38.0)):
                if sw:
                    sw.location = pos_d
                    sw.rotation_euler = (math.radians(tilt), math.radians(18.0 * sgn_r), f * 0.52 * sgn_r)
                    sw.scale = (sc_d, sc_d, sc_d)
                    sw.keyframe_insert("location", frame=f)
                    sw.keyframe_insert("rotation_euler", frame=f)
                    sw.keyframe_insert("scale", frame=f)
            for idx, ds in enumerate(dart_sparks):
                if not ds:
                    continue
                lag = max(0.0, t - (idx + 1) * 0.075)
                p_l = launch_origin.lerp(jumong_chest, lag) + Vector((
                    math.sin(idx * 2.3 + f * 0.6) * 0.055,
                    math.cos(idx * 1.9 + f * 0.5) * 0.045,
                    math.sin(lag * math.pi) * 0.13 + math.cos(idx * 2.1 + f * 0.5) * 0.05,
                ))
                ds.location = p_l
                ds.rotation_euler = (f * 0.3, idx, f * 0.5)
                dss = max(0.0001, (1.25 - idx * 0.15) * (1.0 if lag > 0.005 else 0.0001))
                ds.scale = (dss, dss, dss)
                ds.keyframe_insert("location", frame=f)
                ds.keyframe_insert("rotation_euler", frame=f)
                ds.keyframe_insert("scale", frame=f)
        else:
            hide_f(dart_core, f)
            hide_f(dart_swirl_a, f)
            hide_f(dart_swirl_b, f)
            for ds in dart_sparks:
                hide_f(ds, f)

        # Smooth spring-damped Sova-Drone Beetle POV camera (gentle natural chase inertia!)
        if cam_beetle:
            # Flatten forward vector slightly so beetle's nose-up June-bug pitch doesn't stare up at the sky!
            flat_fwd = Vector((b_fwd[f].x, b_fwd[f].y, 0.0))
            if flat_fwd.length < 1e-4:
                flat_fwd = Vector((0.0, -1.0, 0.0))
            flat_fwd.normalize()
            tgt_cam_p = b_pos[f] - flat_fwd * 0.58 + Vector((0.0, 0.0, 0.28))
            tgt_cam_look = b_pos[f] + flat_fwd * 1.45 + Vector((0.0, 0.0, -0.22))
            if 180 <= f <= 248:
                # Aim steadily toward Jumong during scouting lock-on while riding beetle's soft hover!
                to_j = (jumong_chest - b_pos[f]).normalized()
                tgt_cam_p = b_pos[f] - Vector((to_j.x, to_j.y, 0.0)).normalized() * 0.58 + Vector((0.0, 0.0, 0.28))
                tgt_cam_look = jumong_chest + Vector((0.0, 0.0, 0.06))
            cam_pos_smooth = cam_pos_smooth.lerp(tgt_cam_p, 0.24 if f > 1 else 1.0)
            cam_tgt_smooth = cam_tgt_smooth.lerp(tgt_cam_look, 0.26 if f > 1 else 1.0)
            cam_beetle.location = cam_pos_smooth
            cam_beetle.rotation_euler = (cam_tgt_smooth - cam_pos_smooth).to_track_quat("-Z", "Y").to_euler()
            cam_beetle.keyframe_insert("location", frame=f)
            cam_beetle.keyframe_insert("rotation_euler", frame=f)


def apply_natural_flight_and_rope():
    scene = bpy.context.scene
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    b_arm = bpy.data.objects["ARM_Salagubang"]
    spool = bpy.data.objects["SM_Prop_KareteSpool"]
    tether = bpy.data.objects["FX_Salagubang_StringTether"]

    # 1. Sample Karding's exact live world sockets (left shoulder collar, right palm, wooden karete spool rim)
    shoulder_w = {}
    palm_w = {}
    spool_w = {}
    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        amw = k_arm.matrix_world
        shoulder_w[f] = amw @ k_arm.pose.bones["clavicle_l"].tail + Vector((0.005, 0.002, 0.044))
        palm_w[f] = amw @ k_arm.pose.bones["hand_r"].tail + Vector((0.0, -0.025, 0.022))
        spool_w[f] = spool.matrix_world.translation.copy() + Vector((0.0, -0.022, 0.008))

    # 2. Compute & keyframe Organic Salagubang Flight (every frame F001..F300!)
    clear_obj_action(b_arm)
    b_pos, b_flying, b_recoil = compute_organic_beetle_positions(shoulder_w, palm_w)
    b_rot, b_bank, b_speed = compute_organic_beetle_rotations(b_pos, b_flying, b_recoil)

    for f in range(1, 301):
        # Smooth organic scale transition: 0.62x shoulder perch -> 0.74x palm hover -> 0.96x full scouting scale!
        if f <= 38 or f >= 284:
            sc = 0.62
        elif f <= 56:
            sc = lerp(0.62, 0.74, smoothstep((f - 38) / 18.0))
        elif f <= 96:
            sc = 0.74
        elif f <= 130:
            sc = lerp(0.74, 0.96, smoothstep((f - 96) / 34.0))
        elif f <= 254:
            sc = 0.96
        else:
            sc = lerp(0.96, 0.62, smoothstep((f - 254) / 30.0))

        b_arm.location = b_pos[f]
        b_arm.rotation_euler = b_rot[f]
        b_arm.scale = (sc, sc, sc)
        b_arm.keyframe_insert("location", frame=f)
        b_arm.keyframe_insert("rotation_euler", frame=f)
        b_arm.keyframe_insert("scale", frame=f)

        animate_organic_beetle_bones(b_arm, f, b_flying[f], b_bank[f], b_speed[f], b_recoil[f])

    if b_arm.animation_data and b_arm.animation_data.action:
        b_arm.animation_data.action.name = "AN_Salagubang_Showcase_Natural"
        b_arm.animation_data.action.use_fake_user = True

    # 3. Sample EXACT evaluated world position of `socket_string_knot` bone right underneath Salagubang's mahogany belly!
    knot_w = {}
    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pb_knot = b_arm.pose.bones["socket_string_knot"]
        knot_w[f] = b_arm.matrix_world @ pb_knot.head

    # 4. Run 24-Node Real Verlet Sinulid Rope Physics Simulation (60 sub-steps/frame + exact corner wall wrap!)
    rope_frames = simulate_verlet_sinulid_rope(spool_w, knot_w, n_nodes=24)
    rebuild_sinulid_curve_object(tether, rope_frames, n_nodes=24)

    # 5. Re-sync Flight Ribbon, Wake Sparkles, 3 String Signal Beads, Pollen Dart & Beetle POV to new physics!
    resync_flight_vfx_and_cameras(b_pos, b_rot, b_speed, b_flying, rope_frames)

    # 6. Render 6 verification frames capturing the organic gravity dip, soft slack palm loop,
    #    sweeping curved rope around the corner, elastic taut sag, and natural banking!
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    orig_cam = scene.camera
    orig_rx, orig_ry = scene.render.resolution_x, scene.render.resolution_y
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("n01_f072_equip_slack_loop.png",    72,  "CAM_Karding_CasterPOV"),
        ("n02_f105_launch_gravity_dip.png", 105,  "CAM_Showcase_Hero"),
        ("n03_f138_corner_bank_slack.png",  138,  "CAM_Showcase_Hero"),
        ("n04_f175_leash_overshoot_tug.png",175,  "CAM_Showcase_Hero"),
        ("n05_f187_recoil_beetle_pov.png",  187,  "CAM_Beetle_POV"),
        ("n06_f264_reelin_curved_rope.png", 264,  "CAM_Showcase_Hero"),
    ]
    for fname, frame, cname in shots:
        scene.frame_set(frame)
        scene.camera = bpy.data.objects[cname]
        scene.render.filepath = os.path.join(OUT_RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Restore showcase hero camera @ F138 (shows curved natural Verlet rope & banking beetle right away!) and save!
    scene.camera = bpy.data.objects["CAM_Showcase_Hero"]
    scene.frame_set(138)
    scene.render.resolution_x = orig_rx
    scene.render.resolution_y = orig_ry
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"
                        space.region_3d.view_perspective = "CAMERA"
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("NATURAL_FLIGHT_AND_ROPE_COMPLETE: saved", OUT_BLEND)


if __name__ == "__main__":
    apply_natural_flight_and_rope()
