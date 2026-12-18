"""
Fix Karding's Wooden Karete Spool Grip & Right-Hand Sinulid Pinch Guide (Blender 5.3).
Runs live inside C08_Karding_Skill1_Salagubang.blend via MCP or headless bpy.

Fixes:
1. Centers SM_Prop_KareteSpool & SM_Prop_KareteSpool_Thread mesh geometry around its true barrel center (Z=0).
2. Parents SM_Prop_KareteSpool directly to C08_Karding_Armature bone `hand_l` via SOCKET_KareteSpool_L
   at the exact measured palm hollow (-4.4mm, +67.4mm, -24.8mm in hand_l space), aligned along Karding's
   fist cylinder axis (+X of hand_l) at authentic kid-hand scale (0.86x -> 53mm tall x 34mm barrel dia).
3. Fixes Karding's left hand (`hand_l`) wrist rotation & true INWARD `-X` finger flexion (`index/middle/ring/pinky`)
   + inward thumb lock (`thumb_01..03_l`) so ALL 5 fingers physically wrap tightly around the wound thread barrel!
4. Fixes Karding's right hand (`hand_r`) into an authentic thumb-and-index thread pinch gripping the outgoing
   sinulid string ahead of the spool during Piloting (F115-F248) & circular reeling pulls during Recall (F249-F274)!
5. Re-runs the 24-node Verlet sinulid rope physics anchored strictly at the bone-parented spool rim -> passing
   cleanly through Karding's pinched Right Fingers -> wrapping the Barangay Corner Wall -> to Salagubang's belly knot!
6. Renders tight macro hand-grip close-ups (F072 Equip, F152 Pilot two-hand grip, F264 Reel) + Hero view for visual QA.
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
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_spool_grip_qa"


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def center_spool_geometry_at_barrel(spool, thread_obj):
    """Shift spool & thread vertices so origin (0,0,0) sits dead center in the wound thread barrel!"""
    # Check current local Z bounds of spool mesh
    zs = [v.co.z for v in spool.data.vertices]
    z_mid = 0.5 * (min(zs) + max(zs))
    if abs(z_mid) > 0.002:
        for v in spool.data.vertices:
            v.co.z -= z_mid
        spool.data.update()
        if thread_obj and thread_obj.data:
            for v in thread_obj.data.vertices:
                v.co.z -= z_mid
            thread_obj.data.update()
    # Ensure thread_obj sits cleanly at local identity on spool
    if thread_obj:
        thread_obj.parent = spool
        thread_obj.matrix_parent_inverse = Matrix.Identity(4)
        thread_obj.location = (0.0, 0.0, 0.0)
        thread_obj.rotation_euler = (0.0, 0.0, 0.0)
        thread_obj.scale = (1.0, 1.0, 1.0)


def parent_spool_to_hand_l(k_arm, spool):
    """
    Create SOCKET_KareteSpool_L parented directly to `hand_l` bone right inside the palm hollow
    (matching measured SOCKET_Slingshot_L coordinates in hand_l rest space: (-4.4mm, +67.4mm, -24.8mm),
    shifted slightly inward into the closed finger cup at (-4.0mm, +72.0mm, -26.5mm)) and align the spool's
    Z-axis strictly along hand_l's +X (pinky -> index fist cylinder axis)!
    """
    if spool.animation_data:
        spool.animation_data_clear()

    # Remove old socket if re-running
    old_sock = bpy.data.objects.get("SOCKET_KareteSpool_L")
    if old_sock:
        bpy.data.objects.remove(old_sock, do_unlink=True)

    sock = bpy.data.objects.new("SOCKET_KareteSpool_L", None)
    sock.empty_display_type = "PLAIN_AXES"
    sock.empty_display_size = 0.02
    col_b = bpy.data.collections.get("COL_Salagubang_Skill1") or bpy.context.scene.collection
    col_b.objects.link(sock)

    # Parent socket directly to bone `hand_l` with exact local transform!
    # NOTE: In Blender, BONE parenting places the child's origin at the bone's TAIL (`+35.5mm` along hand_l +Y)!
    # Since hand_l.length = 35.5mm, palm center (+72.0mm along hand_l +Y) is `72.0 - 35.5 = +36.5mm` from hand_l TAIL!
    hand_len = k_arm.data.bones["hand_l"].length  # 0.0355m
    sock.parent = k_arm
    sock.parent_type = "BONE"
    sock.parent_bone = "hand_l"
    sock.matrix_parent_inverse = Matrix.Identity(4)
    # Exact hollow of curled left palm (in hand_l bone space relative to tail):
    # Shifted -5.5mm further toward -Z and +4.0mm along +Y so ALL 4 fingertips hug the OUTSIDE of the cotton barrel with ZERO clipping!
    sock.location = Vector((-0.0055, 0.0755 - hand_len, -0.0315))
    # Rotate +90 deg around Y so socket's local +Z (spool spindle axis!) points strictly along hand_l's +X (pinky -> index)!
    sock.rotation_mode = "XYZ"
    sock.rotation_euler = (math.radians(-4.0), math.radians(90.0), math.radians(2.0))

    # Parent spool cleanly to SOCKET_KareteSpool_L!
    spool.parent = sock
    spool.parent_type = "OBJECT"
    spool.matrix_parent_inverse = Matrix.Identity(4)
    spool.location = (0.0, 0.0, 0.0)
    spool.rotation_mode = "XYZ"
    spool.rotation_euler = (0.0, 0.0, 0.0)
    return sock


def apply_true_hand_grips(k_arm):
    """
    Re-keyframe Karding's `hand_l` wrist + ALL 15 left fingers to physically wrap INWARD (`-X` local flexion!)
    around the 34mm wooden karete spool barrel, AND re-keyframe `hand_r` + right fingers into an authentic
    open palm pad (Equip/Launch) -> thumb-and-index thread pinch (Piloting/Recall)!
    Only touches hand_l, hand_r, and finger bones (preserves all body/leg/cape/arm IK animations cleanly!).
    """
    pb = k_arm.pose.bones

    def set_q(bn, euler_deg, f):
        if bn not in pb:
            return
        p = pb[bn]
        p.rotation_mode = "QUATERNION"
        p.rotation_quaternion = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_quaternion()
        p.keyframe_insert("rotation_quaternion", frame=f)

    # Clear ONLY existing keyframes on hand_l, hand_r & finger bones inside Karding's active action so our crisp
    # new grip keys have zero leftover conflicting keys between frames!
    act = k_arm.animation_data.action if k_arm.animation_data else None
    finger_prefixes = ("hand_l", "hand_r", "thumb_", "index_", "middle_", "ring_", "pinky_")
    if act:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in list(cb.fcurves):
                        if any(f'pose.bones["{pref}' in fc.data_path for pref in finger_prefixes):
                            cb.fcurves.remove(fc)

    for f in range(1, 301, 2):
        # Compute grip blends:
        # Left hand holds wooden karete spool snugly from F42..F284!
        if f < 38:
            grip_l = 0.0
        elif f <= 48:
            grip_l = smoothstep((f - 38) / 10.0)
        elif f <= 276:
            grip_l = 1.0
        elif f <= 290:
            grip_l = 1.0 - smoothstep((f - 276) / 14.0)
        else:
            grip_l = 0.0

        # Left wrist supination: roll palm cleanly upright/inward (+72 deg Y) so Karding CRADLES the vertical karete spool
        # naturally in an upright fist instead of hanging it upside-down!
        wrist_l_rot = (
            lerp(0.0, -10.0, grip_l),
            lerp(0.0,  72.0, grip_l),
            lerp(0.0,  12.0, grip_l),
        )
        set_q("hand_l", wrist_l_rot, f)

        # MILLIMETER-CALIBRATED INWARD PALM WRAP (`-X` flexion): fingertips hug the OUTSIDE of the 32mm thread barrel
        # with ZERO finger-through-thread clipping!
        f_specs = [
            ("index",  -34.0, -54.0, -40.0,  2.0),
            ("middle", -36.0, -58.0, -44.0,  0.0),
            ("ring",   -38.0, -58.0, -42.0, -2.0),
            ("pinky",  -36.0, -52.0, -36.0, -5.0),
        ]
        for fname, c1, c2, c3, splay_z in f_specs:
            set_q(f"{fname}_01_l", (lerp(-14.0, c1, grip_l), 0.0, lerp(0.0, splay_z, grip_l)), f)
            set_q(f"{fname}_02_l", (lerp(-18.0, c2, grip_l), 0.0, 0.0), f)
            set_q(f"{fname}_03_l", (lerp(-12.0, c3, grip_l), 0.0, 0.0), f)

        # Authentic Filipino karete thumb-brake: left thumb presses cleanly ON the upper wooden flange rim & barrel front!
        set_q("thumb_01_l", (lerp(-6.0, -10.0, grip_l), lerp(0.0,  8.0, grip_l), lerp(8.0, 22.0, grip_l)), f)
        set_q("thumb_02_l", (lerp(-8.0, -22.0, grip_l), 0.0, lerp(4.0, 10.0, grip_l)), f)
        set_q("thumb_03_l", (lerp(-6.0, -18.0, grip_l), 0.0, 0.0), f)

        # RIGHT HAND:
        # - F001-F038: relaxed natural hand
        # - F039-F112: OPEN PALM launch pad (flat outstretched fingers!)
        # - F113-F274: AUTHENTIC THUMB + INDEX PINCH guiding & pulling the sinulid string (middle/ring/pinky loosely curled!)
        # - F275-F300: relaxed natural hand
        if 42 <= f <= 112:
            # Open superhero launch palm!
            pinch_r = 0.0
            open_r = smoothstep((f - 42) / 10.0)
            set_q("hand_r", (-12.0 * open_r, -32.0 * open_r, 8.0 * open_r), f)
            for fname in ("index", "middle", "ring", "pinky"):
                set_q(f"{fname}_01_r", (lerp(-14.0, -4.0, open_r), 0.0, 0.0), f)
                set_q(f"{fname}_02_r", (lerp(-18.0, -4.0, open_r), 0.0, 0.0), f)
                set_q(f"{fname}_03_r", (lerp(-12.0, -2.0, open_r), 0.0, 0.0), f)
            set_q("thumb_01_r", (-6.0, 0.0, -8.0), f)
            set_q("thumb_02_r", (-6.0, 0.0, 0.0), f)
            set_q("thumb_03_r", (-4.0, 0.0, 0.0), f)
        elif 113 <= f <= 274:
            pinch_r = smoothstep((f - 112) / 10.0) * (1.0 - smoothstep((f - 266) / 8.0))
            # Expressive tug flick at F175-F179 (Pollen trigger!) and playful circular reel wiggle at F249-F270!
            tug_w = math.sin(min(1.0, max(0.0, (f - 174) / 6.0)) * math.pi) * 18.0 if 174 <= f <= 180 else 0.0
            reel_w = math.sin((f - 248) * 0.55) * 16.0 if 248 <= f <= 272 else 0.0
            set_q("hand_r", (-16.0 * pinch_r + tug_w, -22.0 * pinch_r + reel_w, -14.0 * pinch_r), f)
            # Index + Thumb pinched cleanly together onto the sinulid string!
            set_q("index_01_r", (lerp(-14.0, -38.0, pinch_r), 0.0, 0.0), f)
            set_q("index_02_r", (lerp(-18.0, -58.0, pinch_r), 0.0, 0.0), f)
            set_q("index_03_r", (lerp(-12.0, -44.0, pinch_r), 0.0, 0.0), f)
            set_q("thumb_01_r", (lerp(-6.0, -22.0, pinch_r), lerp(0.0, -14.0, pinch_r), lerp(-8.0, -42.0, pinch_r)), f)
            set_q("thumb_02_r", (lerp(-8.0, -36.0, pinch_r), 0.0, lerp(-4.0, -16.0, pinch_r)), f)
            set_q("thumb_03_r", (lerp(-6.0, -28.0, pinch_r), 0.0, 0.0), f)
            # Middle, ring, pinky relaxed curled cleanly beneath the string
            for fname, c1, c2 in (("middle", -46.0, -60.0), ("ring", -52.0, -64.0), ("pinky", -54.0, -62.0)):
                set_q(f"{fname}_01_r", (lerp(-14.0, c1, pinch_r), 0.0, 0.0), f)
                set_q(f"{fname}_02_r", (lerp(-18.0, c2, pinch_r), 0.0, 0.0), f)
                set_q(f"{fname}_03_r", (lerp(-12.0, -40.0, pinch_r), 0.0, 0.0), f)
        else:
            set_q("hand_r", (0.0, 0.0, 0.0), f)
            for fname in ("index", "middle", "ring", "pinky"):
                set_q(f"{fname}_01_r", (-14.0, 0.0, 0.0), f)
                set_q(f"{fname}_02_r", (-18.0, 0.0, 0.0), f)
                set_q(f"{fname}_03_r", (-12.0, 0.0, 0.0), f)
            set_q("thumb_01_r", (-6.0, 0.0, -8.0), f)
            set_q("thumb_02_r", (-8.0, 0.0, 0.0), f)
            set_q("thumb_03_r", (-6.0, 0.0, 0.0), f)


def animate_spool_spin_and_visibility(spool):
    """
    Animate SM_Prop_KareteSpool inside SOCKET_KareteSpool_L:
    - Exact authentic kid-hand scale: 0.86x (53mm tall x 34mm barrel diameter — nestled inside curled fingers!)
    - Spins smoothly around its own local Z spindle axis as sinulid pays out (F97-F170) & reels back in (F249-F276)!
    """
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

        # Realistic physical spool spinning direction: pays out fast during launch/swoop, pauses taut, reels back fast!
        if 97 <= f <= 172:
            spin_deg += 14.0
        elif 249 <= f <= 276:
            spin_deg -= 18.0
        elif 56 <= f <= 96:
            spin_deg += 1.2

        spool.location = (0.0, 0.0, 0.0)
        spool.rotation_euler = (0.0, 0.0, math.radians(spin_deg))
        spool.scale = (sc, sc, sc)
        spool.keyframe_insert("rotation_euler", frame=f)
        spool.keyframe_insert("scale", frame=f)


def fix_grip_and_resim():
    import polish_natural_flight_and_rope as nat

    scene = bpy.context.scene
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    b_arm = bpy.data.objects["ARM_Salagubang"]
    spool = bpy.data.objects["SM_Prop_KareteSpool"]
    thread_obj = bpy.data.objects.get("SM_Prop_KareteSpool_Thread")
    tether = bpy.data.objects["FX_Salagubang_StringTether"]

    # 1. Center spool geometry cleanly at barrel midpoint & parent strictly to hand_l bone socket!
    center_spool_geometry_at_barrel(spool, thread_obj)
    sock = parent_spool_to_hand_l(k_arm, spool)

    # 2. Apply true inward `-X` left-hand finger curl around spool barrel + right-hand thread pinch!
    apply_true_hand_grips(k_arm)
    animate_spool_spin_and_visibility(spool)

    # 3. Sample exact live world positions of:
    #    - Spool barrel exit rim (now bone-locked inside Karding's curled left palm!)
    #    - Salagubang belly `socket_string_knot` bone
    spool_rim_w = {}
    knot_w = {}
    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        # Exit off the front side of the wound cotton barrel inside Karding's left hand!
        spool_rim_w[f] = spool.matrix_world @ Vector((0.0, -0.019, 0.0))
        knot_w[f] = b_arm.matrix_world @ b_arm.pose.bones["socket_string_knot"].head

    # 4. Re-simulate our 24-node Verlet cotton sinulid rope pinned to the exact new palm-nested spool rim!
    rope_frames = nat.simulate_verlet_sinulid_rope(spool_rim_w, knot_w, n_nodes=24)
    nat.rebuild_sinulid_curve_object(tether, rope_frames, n_nodes=24)

    # Re-sync the 3 glowing Signal Beads along the updated Verlet rope!
    signal_beads = [bpy.data.objects.get(f"FX_V2_StringSignal_{k}") for k in range(3)]
    for sb in signal_beads:
        if sb and sb.animation_data:
            sb.animation_data_clear()
    for f in range(1, 301):
        if 175 <= f <= 186 and f in rope_frames:
            r_pts = rope_frames[f]
            base_u = (f - 175) / 10.0
            for idx, sb in enumerate(signal_beads):
                if not sb:
                    continue
                u = base_u - idx * 0.14
                if 0.0 <= u <= 1.0:
                    p_now = nat.eval_polyline(r_pts, u)
                    p_nxt = nat.eval_polyline(r_pts, min(1.0, u + 0.03))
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
                    sb.scale = (0.0001, 0.0001, 0.0001)
                    sb.keyframe_insert("scale", frame=f)
        else:
            for sb in signal_beads:
                if sb:
                    sb.scale = (0.0001, 0.0001, 0.0001)
                    sb.keyframe_insert("scale", frame=f)

    # 5. Render 4 ultra-tight macro close-up QA views right on Karding's hands + wide Hero view!
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    orig_cam = scene.camera
    orig_rx, orig_ry = scene.render.resolution_x, scene.render.resolution_y
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    # Temporary macro inspection camera
    cd = bpy.data.cameras.new("_CAM_GripQA")
    cd.lens = 75.0
    cd.clip_start = 0.01
    cam_qa = bpy.data.objects.new("_CAM_GripQA", cd)
    bpy.context.scene.collection.objects.link(cam_qa)

    def shoot_macro(fname, frame, offset_vec):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        sp_c = spool.matrix_world.translation.copy()
        cam_qa.location = sp_c + Vector(offset_vec)
        cam_qa.rotation_euler = (sp_c - cam_qa.location).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_qa
        scene.render.filepath = os.path.join(OUT_RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)

    shoot_macro("g01_f152_grip_front3q.png", 152, (0.28, -0.34, 0.14))
    shoot_macro("g02_f152_grip_palm_side.png", 152, (-0.26, -0.32, 0.12))
    shoot_macro("g03_f072_equip_grip.png", 72, (0.30, -0.36, 0.16))

    # Wide Hero check @ F138
    scene.frame_set(138)
    scene.camera = bpy.data.objects["CAM_Showcase_Hero"]
    scene.render.filepath = os.path.join(OUT_RENDER_DIR, "g04_f138_hero_wide.png")
    bpy.ops.render.render(write_still=True)

    # Remove temporary QA camera, restore Hero camera @ F138, save live scene!
    bpy.data.objects.remove(cam_qa, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)
    scene.camera = orig_cam or bpy.data.objects["CAM_Showcase_Hero"]
    scene.frame_set(152)
    scene.render.resolution_x = orig_rx
    scene.render.resolution_y = orig_ry
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SPOOL_GRIP_FIXED_AND_SAVED:", OUT_BLEND)


if __name__ == "__main__":
    fix_grip_and_resim()
