"""
Natural, Organic & Physically Grounded AAA VFX Overhaul for C08 Karding's Ultimate: Seeker's Count (Tagu-Taguan).
Runs cleanly on C08_Karding_Ult_SeekersCount.blend in Blender 5.3, keeping Karding's approved
Eyes-Covered 3-2-1 Peek -> High-Knee Hero Stomp -> Hunter Action Crouch animation 100% intact!

Replaces artificial/sci-fi/rigid VFX (boxy compass ticks, hard cyan L-brackets, rigid hula-hoops,
stiff toothpick spears, CRT scanlines, smooth glass bubble) with genuinely NATURAL, BREATHING,
PHYSICALLY GROUNDED Pixar x Overwatch barangay superhero VFX:

  1. Organic Swirling Chalk-Dust & Breeze Eddy on the concrete (noise-broken misty eddy, zero plastic clock!).
  2. Real-World Hero Stomp Physics (F100):
     - 14 multi-scale soft-feathered billowing concrete dust plumes rolling radially with fluid drag + noise breakup!
     - 18 tiny angular barangay gravel/pebble bits popping off the asphalt & bouncing under real gravity (9.81 m/s^2)!
     - 6 graceful curved tapered wind-gust ribbon arcs whipping outward around Karding's stomp & billowing floral cape!
  3. Textured Powdery Street-Chalk Numerals (`3 -> 2 -> 1`) w/ organic chalk grain & soft dusty fade-out!
  4. 3x Organic Atmospheric Mist & Acoustic-Wind Recon Waves (F100 / F146 / F192):
     - Gently noise-rippled, 4D-turbulence-modulated translucent atmospheric pressure waves (zero rigid soap bubble!)
     - Noise-feathered dusk-amber & cool-mist ground acoustic ripples sweeping across the concrete!
  5. Natural Living Through-Wall "Seeker's Instinct / Heat-Echo" Reveal (NO sci-fi brackets, NO hula-hoops, NO CRT lines!):
     - Organic drifting warm sunset-amber & honey-gold heat-shimmer silhouettes (animated 3D turbulence rising smoothly!)
     - Softly dappled atmospheric golden-dusk light shafts (noise-modulated drifting dust shafts!)
     - Soft acoustic ground-echo rings pinging organically under Jumong & Kikay's feet on Waves 1, 2 & 3!
     - Compact powdery-chalk Superhero Domino Mask emblem with gentle breathing wind-echo arcs!

Blender 5.3 APIs used:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle=...)
  - scene.compositing_node_group
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

ULT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Ult_SeekersCount.blend"
OUT_QA_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_ult_natural_qa"

FPS = 30
FRAME_END = 270
GRAVITY = 9.81


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def snap_pop(t):
    t = max(0.0, min(1.0, t))
    if t < 0.45:
        return smoothstep(t / 0.45) * 1.24
    return lerp(1.24, 1.0, smoothstep((t - 0.45) / 0.55))


# ---------------------------------------------------------------------------
# 1. Organic Procedural bmesh FX Geometry (Zero Hard Sci-Fi Primitives!)
# ---------------------------------------------------------------------------

def build_organic_dust_cloud_mesh(name, seed=0):
    """Smooth single-shell organically billowed concrete dust cloud (subdiv-3 -> silky Fresnel feathering!)."""
    rng = random.Random(seed)
    p1 = rng.uniform(0.0, 6.28)
    p2 = rng.uniform(0.0, 6.28)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.115)
    for v in bm.verts:
        p = v.co
        lobe = (1.0
                + 0.22 * math.sin(p.x * 24.0 + p1) * math.cos(p.y * 22.0 + p2)
                + 0.16 * math.cos(p.z * 26.0 - p.x * 18.0 + p2)
                + 0.08 * math.sin((p.x + p.y + p.z) * 34.0))
        v.co.x *= lobe * 1.24
        v.co.y *= lobe * 1.15
        v.co.z = (v.co.z * lobe * 0.72) + 0.025
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_pebble_mesh(name, seed=0):
    """Tiny chunky barangay asphalt/concrete gravel pebble (~1.6cm) popping off the stomp!"""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.014)
    sx = rng.uniform(0.75, 1.35)
    sy = rng.uniform(0.70, 1.25)
    sz = rng.uniform(0.55, 0.95)
    for v in bm.verts:
        jitter = rng.uniform(0.82, 1.18)
        v.co = Vector((v.co.x * sx * jitter, v.co.y * sy * jitter, v.co.z * sz * jitter))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    return me


def build_curved_wind_ribbon_mesh(name, radius=0.68, arc_deg=72.0, width=0.075, rise_z=0.14):
    """
    Graceful Pixar/Overwatch tapered curved wind-gust ribbon swirling organically outward
    around Karding's stomp & cape (zero straight toothpick spears!).
    """
    bm = bmesh.new()
    steps = 18
    rings = []
    arc_rad = math.radians(arc_deg)
    for i in range(steps + 1):
        u = i / float(steps)
        ang = (u - 0.5) * arc_rad
        # Taper smoothly to razor-fine natural wind wisps at both head and tail!
        w_local = width * (math.sin(u * math.pi) ** 0.85)
        r_local = radius + math.sin(u * math.pi) * 0.10
        z_local = rise_z * u + math.sin(u * math.pi * 2.0) * 0.022
        cx = math.cos(ang) * r_local
        cy = math.sin(ang) * r_local
        # Ribbon tilted gracefully outward like a rolling air curl
        rx = math.cos(ang) * (w_local * 0.45)
        ry = math.sin(ang) * (w_local * 0.45)
        rz = w_local * 0.55
        v_top = bm.verts.new((cx + rx * 0.35, cy + ry * 0.35, z_local + rz))
        v_bot = bm.verts.new((cx - rx * 0.35, cy - ry * 0.35, z_local - rz))
        rings.append((v_top, v_bot))

    for i in range(steps):
        t0, b0 = rings[i]
        t1, b1 = rings[i + 1]
        bm.faces.new((b0, b1, t1, t0))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_organic_wave_dome_mesh(name, radius=1.0):
    """Slightly undulating organic atmospheric wave shell (NOT a sterile CAD sphere!)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=radius)
    del_verts = [v for v in bm.verts if v.co.z < -0.06]
    bmesh.ops.delete(bm, geom=del_verts, context="VERTS")
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        # Subtle organic wind-pressure undulation along the expanding acoustic front!
        ripple = 1.0 + 0.032 * math.sin(ang * 5.0 + v.co.z * 4.5) + 0.018 * math.cos(ang * 9.0 - v.co.z * 6.0)
        v.co.x *= ripple
        v.co.y *= ripple
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_feathered_ground_ring_mesh(name, radius=1.0):
    """Concentric ground disk spanning r=0.08..1.20 so noise-perturbed radial alpha fades to 0.0 strictly INSIDE the mesh!"""
    bm = bmesh.new()
    segs = 48
    rings = []
    for r in (0.08, 0.32, 0.56, 0.78, 0.96, 1.20):
        rings.append([bm.verts.new((math.cos(2.0 * math.pi * i / segs) * r * radius,
                                    math.sin(2.0 * math.pi * i / segs) * r * radius, 0.0)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_organic_echo_arcs_mesh(name, inner_r=0.19, arc_deg=54.0):
    """Two subtle organic curved sound-echo wisps flanking the chalk Superhero Mask (replaces boxy cyan L-brackets!)."""
    import build_buwan_lantern_props as bp
    bm = bmesh.new()
    for sx in (-1.0, 1.0):
        pts = []
        steps = 10
        for i in range(steps + 1):
            u = i / float(steps)
            a = math.radians(-arc_deg * 0.5 + arc_deg * u)
            px = sx * (inner_r * math.cos(a))
            pz = inner_r * math.sin(a)
            pts.append(Vector((px, 0.0, pz)))
        bp.add_tube_polyline(bm, pts, 0.0085, segs=8, cap_ends=True, taper_tips=0.35)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


# ---------------------------------------------------------------------------
# 2. Natural, Noise-Modulated Grounded Shaders (Zero Plastic Neon!)
# ---------------------------------------------------------------------------

def make_natural_dust_mat(name):
    """
    Physically grounded warm concrete-dust cloud shader:
    Soft backlit dusk-earth hue + smooth procedural cloud turbulence breaking up the silhouette +
    feathered (1 - Facing)^1.9 edge dissolve -> reads like genuine street dust kicked up by sandals!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.96

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.65

    # Natural concrete-earth dusk palette (warm limestone shadow -> sunlit dust highlight!)
    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.25
    ramp_c.color_ramp.elements[0].color = (0.48, 0.45, 0.42, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.78
    ramp_c.color_ramp.elements[1].color = (0.86, 0.78, 0.68, 1.0)

    # Soft Fresnel cloud-edge feathering modulated by wispy noise!
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.52
    inv_f = nt.nodes.new("ShaderNodeMath")
    inv_f.operation = "SUBTRACT"
    inv_f.inputs[0].default_value = 1.0
    pow_f = nt.nodes.new("ShaderNodeMath")
    pow_f.operation = "POWER"
    pow_f.inputs[1].default_value = 2.0

    map_n = nt.nodes.new("ShaderNodeMapRange")
    map_n.inputs["From Min"].default_value = 0.28
    map_n.inputs["From Max"].default_value = 0.78
    map_n.inputs["To Min"].default_value = 0.35
    map_n.inputs["To Max"].default_value = 1.0

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Emission Color"].default_value = (0.95, 0.68, 0.38, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.14  # whisper-soft dusk bounce only!

    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])
    nt.links.new(inv_f.outputs["Value"], pow_f.inputs[0])
    nt.links.new(noise.outputs["Fac"], map_n.inputs["Value"])
    nt.links.new(pow_f.outputs["Value"], mul1.inputs[0])
    nt.links.new(map_n.outputs["Result"], mul1.inputs[1])
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul2.inputs[1])
    nt.links.new(mul2.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_pebble_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.34, 0.32, 0.30, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
    return mat


def make_wispy_wind_ribbon_mat(name):
    """Organic translucent dusk air-swipe / dust-streak ribbon (noise-streaked, soft golden-silver breeze!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.85

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 3.0

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.25
    ramp_c.color_ramp.elements[0].color = (0.62, 0.78, 0.92, 1.0)  # cool natural dusk air mist
    ramp_c.color_ramp.elements[1].position = 0.75
    ramp_c.color_ramp.elements[1].color = (1.0, 0.72, 0.34, 1.0)   # warm golden dusk rim!

    ramp_a = nt.nodes.new("ShaderNodeValToRGB")
    ramp_a.color_ramp.elements[0].position = 0.22
    ramp_a.color_ramp.elements[0].color = (0.12, 0.12, 0.12, 1.0)
    ramp_a.color_ramp.elements[1].position = 0.75
    ramp_a.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(noise.outputs["Fac"], ramp_a.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], emit.inputs["Color"])
    nt.links.new(ramp_a.outputs["Color"], mul.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_natural_ground_eddy_mat(name, warm_rgb, mist_rgb, emit_str=1.9, is_pulse=False):
    """
    Organic, noise-broken wispy ground acoustic ripple / chalk-dust eddy!
    NO hard mathematical neon rings — procedural turbulent noise dissolves & feathers the ring edges naturally!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = emit_str

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Procedural turbulence to perturb radius & alpha so the ground ripple feels smoky/chalky & organic!
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 4.2 if not is_pulse else 3.2
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.62
    noise.inputs["W"].default_value = 0.0

    vlen = nt.nodes.new("ShaderNodeVectorMath")
    vlen.operation = "LENGTH"

    # Perturb radial coordinate subtly by noise (+/- 0.09) so circle edge is organic, never sterile CAD!
    sub_n = nt.nodes.new("ShaderNodeMath")
    sub_n.operation = "SUBTRACT"
    sub_n.inputs[1].default_value = 0.5
    mul_n = nt.nodes.new("ShaderNodeMath")
    mul_n.operation = "MULTIPLY"
    mul_n.inputs[1].default_value = 0.16
    add_r = nt.nodes.new("ShaderNodeMath")
    add_r.operation = "ADD"

    # Silky feathered radial band peaking around r=0.80
    ramp_a = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp_a.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.36
    cr.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = cr.elements.new(0.76)
    e1.color = (0.82, 0.82, 0.82, 1.0)
    cr.elements[2].position = 0.98
    cr.elements[2].color = (0.0, 0.0, 0.0, 1.0)

    # Wispy noise breakup on alpha so it reads like chalk-dust / wind mist on concrete!
    map_na = nt.nodes.new("ShaderNodeMapRange")
    map_na.inputs["From Min"].default_value = 0.25
    map_na.inputs["From Max"].default_value = 0.82
    map_na.inputs["To Min"].default_value = 0.22
    map_na.inputs["To Max"].default_value = 1.0

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.45
    ramp_c.color_ramp.elements[0].color = (*warm_rgb, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.90
    ramp_c.color_ramp.elements[1].color = (*mist_rgb, 1.0)

    mul_a1 = nt.nodes.new("ShaderNodeMath")
    mul_a1.operation = "MULTIPLY"
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul_a2 = nt.nodes.new("ShaderNodeMath")
    mul_a2.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vlen.inputs[0])
    nt.links.new(noise.outputs["Fac"], sub_n.inputs[0])
    nt.links.new(sub_n.outputs["Value"], mul_n.inputs[0])
    nt.links.new(vlen.outputs["Value"], add_r.inputs[0])
    nt.links.new(mul_n.outputs["Value"], add_r.inputs[1])

    nt.links.new(add_r.outputs["Value"], ramp_a.inputs["Fac"])
    nt.links.new(add_r.outputs["Value"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], emit.inputs["Color"])

    nt.links.new(noise.outputs["Fac"], map_na.inputs["Value"])
    nt.links.new(ramp_a.outputs["Color"], mul_a1.inputs[0])
    nt.links.new(map_na.outputs["Result"], mul_a1.inputs[1])
    nt.links.new(mul_a1.outputs["Value"], mul_a2.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul_a2.inputs[1])
    nt.links.new(mul_a2.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat, noise.inputs["W"]


def make_natural_mist_wave_dome_mat(name):
    """
    Organic Atmospheric Wind-Mist & Sound-Pressure Wave Shell:
    Modulates a very thin Fresnel rim (`Facing^4.6`) with billowing 4D turbulence noise so the
    expanding wave looks like real rippling dusk air & acoustic mist, NOT a rigid glass hemisphere!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 2.0

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    pow_r = nt.nodes.new("ShaderNodeMath")
    pow_r.operation = "POWER"
    pow_r.inputs[1].default_value = 4.6

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 3.8
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.60

    # Organic misty breakup along the rim (subtle cool-dusk mist -> warm amber breeze edge!)
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs[6].default_value = (0.36, 0.64, 0.88, 1.0)  # natural twilight air mist
    mix_c.inputs[7].default_value = (1.0, 0.66, 0.24, 1.0)   # warm golden sunset catch!

    map_na = nt.nodes.new("ShaderNodeMapRange")
    map_na.inputs["From Min"].default_value = 0.26
    map_na.inputs["From Max"].default_value = 0.76
    map_na.inputs["To Min"].default_value = 0.14
    map_na.inputs["To Max"].default_value = 0.82

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], emit.inputs["Color"])

    nt.links.new(lw.outputs["Facing"], pow_r.inputs[0])
    nt.links.new(noise.outputs["Fac"], map_na.inputs["Value"])
    nt.links.new(pow_r.outputs["Value"], mul1.inputs[0])
    nt.links.new(map_na.outputs["Result"], mul1.inputs[1])
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul2.inputs[1])
    nt.links.new(mul2.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat, noise.inputs["W"]


def make_natural_heat_echo_silhouette_mat(name):
    """
    Natural Living Through-Wall Heat-Sense / Dusk-Aura Silhouette (ZERO mechanical CRT scanlines!):
    Smooth rising 3D organic heat-shimmer turbulence across rich Sunset-Amber -> Golden-Honey rim!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    pow_r = nt.nodes.new("ShaderNodeMath")
    pow_r.operation = "POWER"
    pow_r.inputs[1].default_value = 1.65

    # Soft rising heat-shimmer noise (feels organic & warm, never digital CRT!)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 5.2
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = 0.55

    map_shimmer = nt.nodes.new("ShaderNodeMapRange")
    map_shimmer.inputs["From Min"].default_value = 0.25
    map_shimmer.inputs["From Max"].default_value = 0.78
    map_shimmer.inputs["To Min"].default_value = 0.78
    map_shimmer.inputs["To Max"].default_value = 1.22

    # Warm living sunset-amber body -> luminous honey-gold rim!
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs[6].default_value = (1.0, 0.26, 0.02, 1.0)
    mix_c.inputs[7].default_value = (1.0, 0.74, 0.14, 1.0)

    map_a = nt.nodes.new("ShaderNodeMapRange")
    map_a.inputs["To Min"].default_value = 0.46
    map_a.inputs["To Max"].default_value = 0.96

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    val_str = nt.nodes.new("ShaderNodeValue")
    val_str.name = "FX_Strength"
    val_str.outputs[0].default_value = 2.3

    mul_str = nt.nodes.new("ShaderNodeMath")
    mul_str.operation = "MULTIPLY"
    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], map_shimmer.inputs["Value"])

    nt.links.new(lw.outputs["Facing"], pow_r.inputs[0])
    nt.links.new(pow_r.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], emit.inputs["Color"])

    nt.links.new(val_str.outputs["Value"], mul_str.inputs[0])
    nt.links.new(map_shimmer.outputs["Result"], mul_str.inputs[1])
    nt.links.new(mul_str.outputs["Value"], emit.inputs["Strength"])

    nt.links.new(pow_r.outputs["Value"], map_a.inputs["Value"])
    nt.links.new(map_a.outputs["Result"], mul_a.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat, noise.inputs["W"]


def make_dappled_dusk_shaft_mat(name):
    """Natural dappled atmospheric dusk light-shaft (warm golden sunlight-through-trees dust shimmer!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.0, 0.64, 0.20, 1.0)
    emit.inputs["Strength"].default_value = 1.45

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv_f = nt.nodes.new("ShaderNodeMath")
    inv_f.operation = "SUBTRACT"
    inv_f.inputs[0].default_value = 1.0
    pow_e = nt.nodes.new("ShaderNodeMath")
    pow_e.operation = "POWER"
    pow_e.inputs[1].default_value = 2.6

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = 0.0
    map_z.inputs["From Max"].default_value = 2.9
    ramp_z = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp_z.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.12, 0.12, 0.12, 1.0)
    e1 = cr.elements.new(0.24)
    e1.color = (0.38, 0.38, 0.38, 1.0)
    cr.elements[2].position = 1.0
    cr.elements[2].color = (0.0, 0.0, 0.0, 1.0)

    # Subtle drifting atmospheric dust noise breaking up the vertical shaft naturally!
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 3.0
    map_n = nt.nodes.new("ShaderNodeMapRange")
    map_n.inputs["From Min"].default_value = 0.25
    map_n.inputs["From Max"].default_value = 0.78
    map_n.inputs["To Min"].default_value = 0.55
    map_n.inputs["To Max"].default_value = 1.0

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul3 = nt.nodes.new("ShaderNodeMath")
    mul3.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])
    nt.links.new(inv_f.outputs["Value"], pow_e.inputs[0])
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], map_n.inputs["Value"])
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])
    nt.links.new(map_z.outputs["Result"], ramp_z.inputs["Fac"])

    nt.links.new(pow_e.outputs["Value"], mul1.inputs[0])
    nt.links.new(ramp_z.outputs["Color"], mul1.inputs[1])
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(map_n.outputs["Result"], mul2.inputs[1])
    nt.links.new(mul2.outputs["Value"], mul3.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul3.inputs[1])
    nt.links.new(mul3.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, rgb=(1.0, 0.62, 0.14), emit_str=2.3):
    """Natural powdery street-chalk shader (procedural grain breaking up solid plastic gloss!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*rgb, 1.0)
    emit.inputs["Strength"].default_value = emit_str

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.72
    map_n = nt.nodes.new("ShaderNodeMapRange")
    map_n.inputs["From Min"].default_value = 0.25
    map_n.inputs["From Max"].default_value = 0.75
    map_n.inputs["To Min"].default_value = 0.62
    map_n.inputs["To Max"].default_value = 1.0

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.92
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], map_n.inputs["Value"])
    nt.links.new(map_n.outputs["Result"], mul.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# 3. Main Natural VFX Overhaul Runner
# ---------------------------------------------------------------------------

def polish_natural_ult_vfx():
    import build_karding_ult_seekers_count as base

    bpy.ops.wm.open_mainfile(filepath=ULT_BLEND)
    scene = bpy.context.scene
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    kik_arm = bpy.data.objects["C07_Kikay_Armature"]
    col_ult = bpy.data.collections["COL_Ult_SeekersCount"]
    col_reveal = bpy.data.collections["COL_Ult_MoonlightReveal"]

    # 1. Strip ALL rigid/sci-fi FX meshes (compass ticks, spears, L-brackets, hula-hoops, old dust/waves/beams!)
    strip_keys = (
        "RadarBaseRing", "RadarCompassTicks", "StompDust_", "KineticStreak_",
        "HeroicReconDome_", "HeroicReconGround_", "LockBeam_", "TargetScanRing_",
        "TargetBrackets_", "NaturalDust_", "StompPebble_", "WindRibbon_",
        "NaturalWaveDome_", "NaturalGroundWave_", "GroundEddy", "DuskShaft_",
        "GroundEcho_", "MaskEchoArcs_",
    )
    for ob in list(bpy.data.objects):
        if any(k in ob.name for k in strip_keys):
            bpy.data.objects.remove(ob, do_unlink=True)

    # Restyle Chalk 3, 2, 1 with natural powdery street-chalk texture (zero flat plastic emission!)
    mat_chalk_nat = make_powdery_chalk_mat("MAT_Ult_NaturalChalk", rgb=(1.0, 0.64, 0.16), emit_str=2.35)
    for cname in ("SM_Prop_ChalkNum_3", "SM_Prop_ChalkNum_2", "SM_Prop_ChalkNum_1"):
        ob = bpy.data.objects.get(cname)
        if ob:
            ob.data.materials.clear()
            ob.data.materials.append(mat_chalk_nat)

    # Natural warm dusk sky + softer balanced lighting (authentic Philippine late-dusk golden hour!)
    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.10, 0.13, 0.22, 1.0)
            bg.inputs[1].default_value = 0.78

    # Soften stomp point flash into a realistic warm dusk kick bounce
    l_stomp = bpy.data.objects.get("LGT_Ult_StompFlash")
    if l_stomp and l_stomp.data:
        l_stomp.data.color = (1.0, 0.68, 0.30)
        if l_stomp.data.animation_data:
            l_stomp.data.animation_data_clear()
        for f in range(1, FRAME_END + 1):
            flash = 0.0
            for pf, peak in ((100, 120.0), (146, 55.0), (192, 48.0)):
                if pf <= f <= pf + 12:
                    flash += math.sin(((f - pf) / 12.0) * math.pi) * peak
            l_stomp.data.energy = flash
            l_stomp.data.keyframe_insert("energy", frame=f)

    # 2. SYSTEM 1 — ORGANIC SWIRLING CHALK-DUST & BREEZE EDDY ON THE CONCRETE (Replaces plastic radar clock!)
    mat_eddy, eddy_w = make_natural_ground_eddy_mat("MAT_Ult_NaturalGroundEddy", (0.95, 0.56, 0.16), (0.62, 0.76, 0.90), emit_str=1.65, is_pulse=False)
    eddy = bpy.data.objects.new("FX_Ult_GroundEddy", build_feathered_ground_ring_mesh("ME_Ult_GroundEddy", 1.0))
    eddy.data.materials.append(mat_eddy)
    eddy.location = (0.0, -0.06, 0.014)
    col_ult.objects.link(eddy)
    v_eddy_op = mat_eddy.node_tree.nodes["FX_Opacity"].outputs[0]

    for f in range(1, FRAME_END + 1):
        t = (f - 1) / float(FPS)
        eddy_w.default_value = t * 0.55
        eddy_w.keyframe_insert("default_value", frame=f)
        if f < 12 or f > 240:
            sc, op = 0.0001, 0.0
        elif f <= 26:
            u = smoothstep((f - 12) / 14.0)
            sc, op = lerp(0.45, 0.90, u), u * 0.55
        elif f <= 98:
            pulse = sum(math.sin(((f - bf) / 10.0) * math.pi) * 0.09 for bf in (24, 48, 72) if bf <= f <= bf + 10)
            sc, op = 0.90 + pulse, 0.50 + pulse * 1.4
        elif f <= 226:
            p_k = sum(math.sin(((f - pf) / 14.0) * math.pi) for pf in (100, 146, 192) if pf <= f <= pf + 14)
            sc, op = 0.96 + 0.22 * p_k, 0.40 + 0.34 * p_k
        else:
            u = smoothstep((f - 226) / 14.0)
            sc, op = lerp(0.96, 0.55, u), lerp(0.40, 0.0, u)
        eddy.scale = (sc, sc, 1.0)
        eddy.rotation_euler = (0.0, 0.0, t * 0.55)
        eddy.keyframe_insert("scale", frame=f)
        eddy.keyframe_insert("rotation_euler", frame=f)
        v_eddy_op.default_value = op
        v_eddy_op.keyframe_insert("default_value", frame=f)

    # 3. SYSTEM 2 — REAL-WORLD HERO STOMP DUST PLUMES (14 Organic Rolling Clouds) + 18 BOUNCING GRAVEL PEBBLES + 6 CURVED WIND RIBBONS!
    mat_dust = make_natural_dust_mat("MAT_Ult_NaturalConcreteDust")
    v_dust_op = mat_dust.node_tree.nodes["FX_Opacity"].outputs[0]
    stomp_pt = Vector((-0.10, -0.22, 0.03))
    rng = random.Random(42)

    dust_items = []
    for i in range(14):
        d_me = build_organic_dust_cloud_mesh(f"ME_Ult_NatDust_{i:02d}", seed=100 + i)
        ob = bpy.data.objects.new(f"FX_Ult_NaturalDust_{i:02d}", d_me)
        ob.data.materials.append(mat_dust)
        col_ult.objects.link(ob)
        ang = (2.0 * math.pi * i) / 14.0 + rng.uniform(-0.16, 0.16)
        r_max = rng.uniform(0.55, 0.96)
        z_max = rng.uniform(0.11, 0.24)
        sz = rng.uniform(0.65, 1.12)
        delay = rng.uniform(0.0, 2.0)
        dust_items.append((ob, ang, r_max, z_max, sz, delay))

    for f in range(1, FRAME_END + 1):
        if 100 <= f <= 116:
            u_glob = (f - 100) / 16.0
            op = smoothstep(min(1.0, u_glob / 0.16)) * (1.0 - smoothstep((u_glob - 0.28) / 0.72)) * 0.78
            v_dust_op.default_value = op
            for ob, ang, r_max, z_max, sz, delay in dust_items:
                ul = max(0.0, min(1.0, (f - 100 - delay) / 14.0))
                if ul <= 0.01:
                    ob.scale = (0.0001, 0.0001, 0.0001)
                else:
                    # Fluid exponential drag deceleration!
                    drag = 1.0 - (1.0 - ul) ** 2.4
                    rad = lerp(0.10, r_max, drag)
                    z_l = lerp(0.02, z_max, ul ** 0.75)
                    sc = lerp(0.38, 1.08, smoothstep(ul)) * sz
                    ob.location = stomp_pt + Vector((math.cos(ang) * rad, math.sin(ang) * rad, z_l))
                    # Natural rolling tumble outward!
                    ob.rotation_euler = (math.sin(ang) * ul * 1.1, -math.cos(ang) * ul * 1.1, ang)
                    ob.scale = (sc, sc, sc * 0.68)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.keyframe_insert("scale", frame=f)
        else:
            v_dust_op.default_value = 0.0
            for ob, *_ in dust_items:
                ob.scale = (0.0001, 0.0001, 0.0001)
                ob.keyframe_insert("scale", frame=f)
        v_dust_op.keyframe_insert("default_value", frame=f)

    # 18 Tiny Real-Gravity Bouncing Barangay Gravel Pebbles popping off Karding's stomping sandal (F100-F134)!
    mat_peb = make_pebble_mat("MAT_Ult_StompPebble")
    pebbles = []
    for i in range(18):
        p_me = build_pebble_mesh(f"ME_Ult_Pebble_{i:02d}", seed=300 + i)
        ob = bpy.data.objects.new(f"FX_Ult_StompPebble_{i:02d}", p_me)
        ob.data.materials.append(mat_peb)
        col_ult.objects.link(ob)
        ang = rng.uniform(0.0, 2.0 * math.pi)
        v_rad = rng.uniform(0.65, 1.85)
        v_z = rng.uniform(1.35, 2.75)
        spin = Vector((rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(-12, 12)))
        sc = rng.uniform(0.65, 1.25)
        pebbles.append((ob, ang, v_rad, v_z, spin, sc))

    for f in range(1, FRAME_END + 1):
        if 100 <= f <= 136:
            dt = (f - 100) / float(FPS)
            for ob, ang, v_rad, v_z, spin, sc in pebbles:
                # Real ballistic arc + 1 realistic elastic bounce on concrete Z=0.012!
                t_hit1 = (2.0 * v_z) / GRAVITY
                if dt <= t_hit1:
                    z = 0.012 + v_z * dt - 0.5 * GRAVITY * dt * dt
                    r = 0.10 + v_rad * dt
                else:
                    dt2 = dt - t_hit1
                    vz2 = v_z * 0.38
                    z = max(0.012, 0.012 + vz2 * dt2 - 0.5 * GRAVITY * dt2 * dt2)
                    r = 0.10 + v_rad * t_hit1 + v_rad * 0.45 * min(dt2, 0.35)
                fade_sc = sc * (1.0 - smoothstep((f - 124) / 12.0))
                ob.location = Vector((-0.10 + math.cos(ang) * r, -0.22 + math.sin(ang) * r, z))
                ob.rotation_euler = (spin.x * dt, spin.y * dt, spin.z * dt)
                ob.scale = (fade_sc, fade_sc, fade_sc)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.keyframe_insert("scale", frame=f)
        else:
            for ob, *_ in pebbles:
                ob.scale = (0.0001, 0.0001, 0.0001)
                ob.keyframe_insert("scale", frame=f)

    # 6 Graceful Curved Wind-Gust Swipe Ribbons whipping outward around the stomp (zero rigid spears!)
    mat_wind = make_wispy_wind_ribbon_mat("MAT_Ult_NaturalWindRibbon")
    v_wind_op = mat_wind.node_tree.nodes["FX_Opacity"].outputs[0]
    wind_ribbons = []
    for i in range(6):
        w_me = build_curved_wind_ribbon_mesh(f"ME_Ult_WindRibbon_{i:02d}", radius=0.45 + (i % 2) * 0.14,
                                             arc_deg=68.0 + (i % 3) * 14.0, width=0.055, rise_z=0.10)
        ob = bpy.data.objects.new(f"FX_Ult_WindRibbon_{i:02d}", w_me)
        ob.data.materials.append(mat_wind)
        col_ult.objects.link(ob)
        wind_ribbons.append((ob, (2.0 * math.pi * i) / 6.0, 0.08 + (i % 3) * 0.18))

    for f in range(1, FRAME_END + 1):
        u_w = None
        for pf in (100, 146, 192):
            if pf <= f <= pf + 15:
                u_w = (f - pf) / 15.0
                break
        if u_w is not None:
            op = smoothstep(min(1.0, u_w / 0.18)) * (1.0 - smoothstep((u_w - 0.35) / 0.65)) * 0.72
            v_wind_op.default_value = op
            for idx, (ob, ang0, z0) in enumerate(wind_ribbons):
                sc_r = lerp(0.85, 2.85, 1.0 - (1.0 - u_w) ** 2.0) * (0.95 if f < 130 else 0.75)
                ob.location = (-0.08, -0.18, z0 + u_w * 0.24)
                ob.rotation_euler = (math.radians(6.0 * (1 if idx % 2 else -1)), 0.0, ang0 + u_w * 0.75)
                ob.scale = (sc_r, sc_r, lerp(1.0, 0.45, u_w))
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.keyframe_insert("scale", frame=f)
        else:
            v_wind_op.default_value = 0.0
            for ob, _, _ in wind_ribbons:
                ob.scale = (0.0001, 0.0001, 0.0001)
                ob.keyframe_insert("scale", frame=f)
        v_wind_op.keyframe_insert("default_value", frame=f)

    # 4. SYSTEM 3 — 3x ORGANIC ATMOSPHERIC MIST & ACOUSTIC-WIND RECON WAVES (F100 / F146 / F192)!
    dome_mesh = build_organic_wave_dome_mesh("ME_Ult_NaturalWaveDome", 1.0)
    gwave_mesh = build_feathered_ground_ring_mesh("ME_Ult_NaturalGroundWave", 1.0)

    for idx, pf in enumerate((100, 146, 192)):
        mat_d, dw = make_natural_mist_wave_dome_mat(f"MAT_Ult_NaturalWaveDome_{idx}")
        dome = bpy.data.objects.new(f"FX_Ult_NaturalWaveDome_{idx}", dome_mesh)
        dome.data.materials.append(mat_d)
        dome.location = (-0.08, -0.18, 0.0)
        col_ult.objects.link(dome)
        v_dop = mat_d.node_tree.nodes["FX_Opacity"].outputs[0]

        mat_g, gw_w = make_natural_ground_eddy_mat(f"MAT_Ult_NaturalGroundWave_{idx}",
                                                   (1.0, 0.50, 0.10), (0.64, 0.80, 0.94), emit_str=2.3, is_pulse=True)
        gw = bpy.data.objects.new(f"FX_Ult_NaturalGroundWave_{idx}", gwave_mesh)
        gw.data.materials.append(mat_g)
        gw.location = (-0.08, -0.18, 0.020 + idx * 0.002)
        col_ult.objects.link(gw)
        v_gop = mat_g.node_tree.nodes["FX_Opacity"].outputs[0]

        dur = 34
        for f in range(1, FRAME_END + 1):
            t = (f - 1) / float(FPS)
            dw.default_value = t * 0.8 + idx * 2.1
            dw.keyframe_insert("default_value", frame=f)
            gw_w.default_value = t * 0.9 + idx * 1.7
            gw_w.keyframe_insert("default_value", frame=f)

            if pf <= f <= pf + dur:
                u = (f - pf) / float(dur)
                r_now = lerp(0.55, 7.20, 1.0 - (1.0 - u) ** 2.1)
                fade = smoothstep(min(1.0, u / 0.10)) * (1.0 - smoothstep((u - 0.45) / 0.55))
                dome.scale = (r_now, r_now, r_now * 0.72)
                dome.rotation_euler = (0.0, 0.0, u * 0.35)
                gw.scale = (r_now, r_now, 1.0)
                gw.rotation_euler = (0.0, 0.0, u * 0.45)
                v_dop.default_value = fade * 0.78
                v_gop.default_value = fade * 0.84
            else:
                dome.scale = (0.0001, 0.0001, 0.0001)
                gw.scale = (0.0001, 0.0001, 0.0001)
                v_dop.default_value = 0.0
                v_gop.default_value = 0.0
            dome.keyframe_insert("scale", frame=f)
            dome.keyframe_insert("rotation_euler", frame=f)
            gw.keyframe_insert("scale", frame=f)
            gw.keyframe_insert("rotation_euler", frame=f)
            v_dop.keyframe_insert("default_value", frame=f)
            v_gop.keyframe_insert("default_value", frame=f)

    # 5. SYSTEM 4 — NATURAL LIVING THROUGH-WALL REVEAL (Heat-Shimmer Silhouettes + Dappled Dusk Shafts + Soft Acoustic Ground Echo + Chalk Mask & Wind-Echo Arcs!)
    shaft_mesh = base.create_spotlight_cone_mesh("ME_Ult_DuskShaft", r_bot=0.46, r_top=0.22, height=2.9)
    echo_arcs_mesh = build_organic_echo_arcs_mesh("ME_Ult_MaskEchoArcs", inner_r=0.20, arc_deg=56.0)
    mat_mask_chalk = make_powdery_chalk_mat("MAT_Ult_MaskChalkNat", rgb=(1.0, 0.54, 0.08), emit_str=2.7)
    mat_arc_chalk = make_powdery_chalk_mat("MAT_Ult_ArcChalkNat", rgb=(1.0, 0.76, 0.34), emit_str=2.2)

    for idx, (ename, e_arm, h1, h2, h3) in enumerate((
        ("Jumong", j_arm,   110, 156, 202),
        ("Kikay",  kik_arm, 114, 160, 206),
    )):
        # A. Natural Living Heat-Shimmer Silhouette (ZERO CRT scanlines!)
        ov = bpy.data.objects[f"FX_Ult_MoonReveal_{ename}"]
        mat_sil, sil_w = make_natural_heat_echo_silhouette_mat(f"MAT_Ult_NatHeatSil_{ename}")
        ov.data.materials.clear()
        ov.data.materials.append(mat_sil)
        ov.show_in_front = True
        v_sil_op = mat_sil.node_tree.nodes["FX_Opacity"].outputs[0]
        v_sil_str = mat_sil.node_tree.nodes["FX_Strength"].outputs[0]

        # B. Dappled Warm Atmospheric Dusk Light-Shaft
        mat_shaft = make_dappled_dusk_shaft_mat(f"MAT_Ult_DuskShaft_{ename}")
        shaft = bpy.data.objects.new(f"FX_Ult_DuskShaft_{ename}", shaft_mesh)
        shaft.data.materials.append(mat_shaft)
        shaft.location = (e_arm.location.x, e_arm.location.y, 0.0)
        shaft.show_in_front = True
        shaft.visible_shadow = False
        col_reveal.objects.link(shaft)
        v_shaft_op = mat_shaft.node_tree.nodes["FX_Opacity"].outputs[0]

        # C. Soft Acoustic Ground-Echo Ripple pinging under enemy's feet (replaces rigid plastic cyan hula-hoop!)
        mat_echo, echo_w = make_natural_ground_eddy_mat(f"MAT_Ult_GroundEcho_{ename}",
                                                        (1.0, 0.56, 0.12), (1.0, 0.80, 0.36), emit_str=2.1, is_pulse=True)
        echo_g = bpy.data.objects.new(f"FX_Ult_GroundEcho_{ename}", build_feathered_ground_ring_mesh(f"ME_Ult_Echo_{ename}", 1.0))
        echo_g.data.materials.append(mat_echo)
        echo_g.location = (e_arm.location.x, e_arm.location.y, 0.022)
        echo_g.show_in_front = True
        echo_g.visible_shadow = False
        col_reveal.objects.link(echo_g)
        v_echo_op = mat_echo.node_tree.nodes["FX_Opacity"].outputs[0]

        # D. Compact Powdery-Chalk Superhero Domino Mask + Gentle Breathing Wind-Echo Arcs (NO sci-fi L-brackets!)
        m_icon = bpy.data.objects[f"FX_Ult_MaskLockIcon_{ename}"]
        m_icon.data.materials.clear()
        m_icon.data.materials.append(mat_mask_chalk)

        arcs = bpy.data.objects.new(f"FX_Ult_MaskEchoArcs_{ename}", echo_arcs_mesh)
        arcs.data.materials.append(mat_arc_chalk)
        arcs.show_in_front = True
        arcs.visible_shadow = False
        col_reveal.objects.link(arcs)

        yaw_face = math.radians(-16.0 if idx == 0 else 18.0)

        for f in range(1, FRAME_END + 1):
            t = (f - 1) / float(FPS)
            sil_w.default_value = t * 1.1 + idx * 1.5
            sil_w.keyframe_insert("default_value", frame=f)
            echo_w.default_value = t * 0.9 + idx * 1.1
            echo_w.keyframe_insert("default_value", frame=f)

            if f < h1 or f > 246:
                op, str_m = 0.0, 0.0
                s_sc, i_sc, a_sc, e_sc, e_op = 0.0001, 0.0001, 0.0001, 0.0001, 0.0
            elif f <= 230:
                fi = smoothstep((f - h1) / 4.5)
                ping = sum(math.sin(((f - hf) / 14.0) * math.pi) for hf in (h1, h2, h3) if hf <= f <= hf + 14)
                op = fi * (0.86 + 0.14 * ping)
                str_m = 2.0 + 1.1 * ping
                s_sc = fi * (1.0 + 0.08 * ping)
                i_sc = snap_pop(min(1.0, (f - h1) / 8.0)) * (0.82 + 0.12 * ping)
                # Breathing organic wind-echo arcs expanding subtly on every pulse!
                a_sc = i_sc * (1.0 + 0.24 * ping + 0.05 * math.sin(t * 4.0))
                # Soft ground acoustic echo expands cleanly out from enemy's feet on each wave hit!
                eu = ((f - h1) % 46) / 22.0
                if eu <= 1.0:
                    e_sc = lerp(0.45, 1.35, 1.0 - (1.0 - eu) ** 1.8)
                    e_op = smoothstep(min(1.0, eu / 0.15)) * (1.0 - smoothstep((eu - 0.35) / 0.65)) * 0.72
                else:
                    e_sc, e_op = 0.0001, 0.0
            else:
                uo = smoothstep((f - 230) / 16.0)
                op = lerp(0.86, 0.0, uo)
                str_m = lerp(2.0, 0.0, uo)
                s_sc = lerp(1.0, 0.0001, uo)
                i_sc = lerp(0.82, 0.0001, uo)
                a_sc = lerp(0.82, 0.0001, uo)
                e_sc, e_op = 0.0001, 0.0

            v_sil_op.default_value = op
            v_sil_op.keyframe_insert("default_value", frame=f)
            v_sil_str.default_value = str_m
            v_sil_str.keyframe_insert("default_value", frame=f)

            v_shaft_op.default_value = op * 0.52
            v_shaft_op.keyframe_insert("default_value", frame=f)
            shaft.scale = (s_sc, s_sc, 1.0)
            shaft.keyframe_insert("scale", frame=f)

            echo_g.scale = (e_sc * 0.72, e_sc * 0.72, 1.0)
            echo_g.rotation_euler = (0.0, 0.0, t * 0.4)
            echo_g.keyframe_insert("scale", frame=f)
            echo_g.keyframe_insert("rotation_euler", frame=f)
            v_echo_op.default_value = e_op
            v_echo_op.keyframe_insert("default_value", frame=f)

            hud_z = 1.18 + math.sin(t * 3.8 + idx) * 0.024
            m_icon.location = (e_arm.location.x, e_arm.location.y, hud_z)
            m_icon.rotation_euler = (0.0, 0.0, yaw_face)
            m_icon.scale = (i_sc, i_sc, i_sc)
            m_icon.keyframe_insert("location", frame=f)
            m_icon.keyframe_insert("rotation_euler", frame=f)
            m_icon.keyframe_insert("scale", frame=f)

            arcs.location = (e_arm.location.x, e_arm.location.y, hud_z)
            arcs.rotation_euler = (0.0, 0.0, yaw_face)
            arcs.scale = (a_sc, a_sc, a_sc)
            arcs.keyframe_insert("location", frame=f)
            arcs.keyframe_insert("rotation_euler", frame=f)
            arcs.keyframe_insert("scale", frame=f)

    # 6. RENDER 6 NATURAL VFX QA SHOTS (Ensuring clean 2-View-Layer Compositor separation during render!)
    vl_main = scene.view_layers["ViewLayer"]
    vl_rev = scene.view_layers["VL_MoonlightReveal"]
    for lc in vl_main.layer_collection.children:
        lc.exclude = (lc.collection == col_reveal)
    for lc in vl_rev.layer_collection.children:
        lc.exclude = (lc.collection != col_reveal)

    c_hero = bpy.data.objects["CAM_Ult_Hero"]
    c_wall = bpy.data.objects["CAM_Ult_ThroughWall"]
    c_close = bpy.data.objects["CAM_Ult_CountCloseup"]

    os.makedirs(OUT_QA_DIR, exist_ok=True)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("n03_f101_stomp_impact.png",   c_hero,  101),  # HERO STOMP — rolling concrete dust, bouncing gravel pebbles, curved wind ribbons, misty wave!
        ("n04_f105_stomp_roll.png",     c_hero,  105),  # 4 frames later — dust rolling out, pebbles mid-air, acoustic wave expanding past walls!
        ("n05_f116_natural_reveal.png", c_hero,  116),  # Natural living heat-shimmer silhouettes, dappled dusk shafts, soft ground echo & chalk mask!
        ("n06_f118_wall_tactical.png",  c_wall,  118),  # Tactical Through-Wall check!
    ]
    for fname, cam, frame in shots:
        scene.camera = cam
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(OUT_QA_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Restore COL_Ult_MoonlightReveal in ViewLayer for live interactive Material Preview X-Ray playback!
    for lc in vl_main.layer_collection.children:
        if lc.collection == col_reveal:
            lc.exclude = False

    scene.camera = c_hero
    scene.frame_set(101)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=ULT_BLEND)
    print("NATURAL_GROUNDED_ULT_VFX_SAVED:", ULT_BLEND)


if __name__ == "__main__":
    polish_natural_ult_vfx()
