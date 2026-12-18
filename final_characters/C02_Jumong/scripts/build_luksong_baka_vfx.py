"""
C02_Jumong — Ultimate: Leapfrog Slam (Luksong Baka — STREET-CHALK & SWIRLING LEAVES / PALAY BREEZE!)
Blender 5.3 EEVEE / AgX — 100% Natural + Magical Filipino Street Childhood Identity (ZERO sci-fi cyan, ZERO sharp polygons!):

Unifies Jumong's entire 3-skill kit (Skill 1 Burlap/Palay + Skill 2 Abaca/Chalk + Ult Chalk/Leaves/Earth):
  1. Hand-Drawn Street-Chalk Cow-Horn Vault & Swirling Leaf-Breeze Takeoff (f1..34 @ Y=0.0):
       - Powdery grainy Barangay street-chalk launch circle + chalk Carabao horn sketch
       - 4 silky warm ivory-gold wind currents + 8 sunlit dust puffs + 14 swirling tropical leaves & palay blades!
  2. Crisp Street-Chalk 5.0m Radius (10.0m Wide!) Aim Circle (f18..58):
       - Powdery cream-chalk outer 5.0m ring + warm gold-chalk inner ring + subtle sunlit ground wash!
  3. Silky Sunlit Wind-Veil & Swirling Leaf-Wake Dive (f46..63):
       - Translucent warm ivory & afternoon-gold wind-veil trailing strictly behind Jumong + 18 trailing leaves & sun-motes!
  4. Organic Fractured Earth + Chalk Court Ripples + Swirling Leaf/Palay Vortex Crater (5.0m Radius, f58..144):
       - Procedural Noise-Warped Voronoi Fractured Manila Earth bleeding soft warm sunlit-gold & powdery chalk magic!
       - Powdery warm street-chalk shock ripples + whisper-soft sunlit air-shimmer dome!
       - 6 flowing ivory-gold breeze ribbons carrying 36 swirling tropical green leaves & golden palay straw blades!
       - 28 billowing Fresnel sunlit Manila dust clouds + naturally clustered smooth pebbles + 28 warm golden sun-dust motes!
  5. Warm Chalk-Gold Dizzy Stun Halos + Glowing Golden Alitaptap Orbs over BOTH Jopay & Karding!
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

FPS = 30
END_FRAME = 144
SLAM_Y = -12.50
CRATER_R = 5.00
APEX_Z = 4.55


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


def ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def clear_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        return ensure_collection(name)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def key_tr(obj, f, loc, rot_deg, scale):
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    obj.scale = Vector(scale)
    obj.keyframe_insert("location", frame=f)
    obj.keyframe_insert("rotation_euler", frame=f)
    obj.keyframe_insert("scale", frame=f)


def make_fx_obj(col, name, mesh, mat, parent=None, cast_shadow=False):
    o = bpy.data.objects.new(name, mesh)
    col.objects.link(o)
    if parent is not None:
        o.parent = parent
    if not o.data.materials:
        o.data.materials.append(mat)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = cast_shadow
    return o


# ---------------------------------------------------------------------------
# Natural Sunlit Manila Street-Chalk, Breeze, Organic Earth & Leaf Materials
# ---------------------------------------------------------------------------
def make_chalk_ring_mat(name, col_rgb=(0.97, 0.94, 0.85), emit_strength=0.45, max_alpha=0.82, u_taper=False):
    """Authentic powdery hand-drawn Barangay street-chalk shader (organic grainy texture + B-spline soft edges!)."""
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
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (400, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-860, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-640, -140)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    # Authentic 3D-meter powdery street-chalk grain + subtle hand-drawn pressure variation!
    noise_fine = nt.nodes.new("ShaderNodeTexNoise"); noise_fine.location = (-640, 260)
    noise_fine.inputs["Scale"].default_value = 18.0; noise_fine.inputs["Detail"].default_value = 8.0; noise_fine.inputs["Roughness"].default_value = 0.82
    nt.links.new(uv.outputs["Object"], noise_fine.inputs["Vector"])

    noise_stroke = nt.nodes.new("ShaderNodeTexNoise"); noise_stroke.location = (-640, 40)
    noise_stroke.inputs["Scale"].default_value = 1.8; noise_stroke.inputs["Detail"].default_value = 3.0; noise_stroke.inputs["Roughness"].default_value = 0.60
    nt.links.new(uv.outputs["Object"], noise_stroke.inputs["Vector"])

    n_mix = nt.nodes.new("ShaderNodeMath"); n_mix.operation = 'MULTIPLY'; n_mix.location = (-460, 160)
    nt.links.new(noise_fine.outputs["Fac"], n_mix.inputs[0]); nt.links.new(noise_stroke.outputs["Fac"], n_mix.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-280, 160)
    n_map.inputs["From Min"].default_value = 0.10; n_map.inputs["From Max"].default_value = 0.44
    n_map.inputs["To Min"].default_value = 0.22; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mix.outputs["Value"], n_map.inputs["Value"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -260)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.50; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    if u_taper:
        ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-360, -60)
        ru.color_ramp.interpolation = 'B_SPLINE'
        ue = ru.color_ramp.elements
        ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
        ue[1].position = 0.16; ue[1].color = (1, 1, 1, 1)
        u2 = ru.color_ramp.elements.new(0.84); u2.color = (1, 1, 1, 1)
        u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
        nt.links.new(sep.outputs["X"], ru.inputs["Fac"])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -140)
        nt.links.new(ru.outputs["Color"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
        base_a = m1.outputs["Value"]
    else:
        base_a = rv.outputs["Color"]

    mg = nt.nodes.new("ShaderNodeMath"); mg.operation = 'MULTIPLY'; mg.location = (100, -80)
    nt.links.new(base_a, mg.inputs[0]); nt.links.new(n_map.outputs["Result"], mg.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(mg.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sunlit_breeze_mat(name, edge_rgb=(0.98, 0.88, 0.62), core_rgb=(1.00, 0.97, 0.88), emit_strength=0.82, max_alpha=0.52, u_taper=True):
    """Airy translucent sunlit afternoon wind-wisp ribbon (feels like real sunlit breeze & chalk mist!)."""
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
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (660, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (360, 0)
    bsdf.inputs["Roughness"].default_value = 0.65
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-820, -100)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-600, -100)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-600, 180)
    noise.inputs["Scale"].default_value = 6.5; noise.inputs["Detail"].default_value = 4.0; noise.inputs["Distortion"].default_value = 1.4
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-260, 220)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.05; ce[0].color = (*edge_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr.color_ramp.elements.new(0.95); c2.color = (*edge_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-320, -280)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.50; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-320, 40)
    n_map.inputs["From Min"].default_value = 0.22; n_map.inputs["From Max"].default_value = 0.80
    n_map.inputs["To Min"].default_value = 0.45; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    if u_taper:
        ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-320, -100)
        ru.color_ramp.interpolation = 'B_SPLINE'
        ue = ru.color_ramp.elements
        ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
        ue[1].position = 0.18; ue[1].color = (1, 1, 1, 1)
        u2 = ru.color_ramp.elements.new(0.82); u2.color = (1, 1, 1, 1)
        u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
        nt.links.new(sep.outputs["X"], ru.inputs["Fac"])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-40, -140)
        nt.links.new(ru.outputs["Color"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
        base_a = m1.outputs["Value"]
    else:
        base_a = rv.outputs["Color"]

    m_wisp = nt.nodes.new("ShaderNodeMath"); m_wisp.operation = 'MULTIPLY'; m_wisp.location = (90, -100)
    nt.links.new(base_a, m_wisp.inputs[0]); nt.links.new(n_map.outputs["Result"], m_wisp.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (220, -120)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m_wisp.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_organic_earth_chalk_rift_mat(name):
    """
    NATURAL + MAGICAL BARANGAY EARTH & CHALK-GOLD FRACTURE SHADER (ZERO cyan, ZERO sharp edges!):
    Noise-warped Voronoi DISTANCE_TO_EDGE creates authentic broken Manila asphalt & dark damp earth cracks
    out to r=5.0m, softly dusted with powdery street chalk & warm afternoon sunlit-gold dust rising from the cracks!
    """
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (980, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (680, 0)
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.05

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-1160, 0)
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'; sub.location = (-940, 260)
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(uv.outputs["UV"], sub.inputs[0])
    r_len = nt.nodes.new("ShaderNodeVectorMath"); r_len.operation = 'LENGTH'; r_len.location = (-740, 260)
    nt.links.new(sub.outputs["Vector"], r_len.inputs[0])

    warp_n = nt.nodes.new("ShaderNodeTexNoise"); warp_n.location = (-940, -100)
    warp_n.inputs["Scale"].default_value = 7.5; warp_n.inputs["Detail"].default_value = 6.0; warp_n.inputs["Roughness"].default_value = 0.65
    nt.links.new(uv.outputs["UV"], warp_n.inputs["Vector"])

    warp_mix = nt.nodes.new("ShaderNodeMix"); warp_mix.data_type = 'VECTOR'; warp_mix.location = (-720, -60)
    warp_mix.inputs["Factor"].default_value = 0.14
    nt.links.new(uv.outputs["UV"], warp_mix.inputs["A"])
    nt.links.new(warp_n.outputs["Color"], warp_mix.inputs["B"])

    vor1 = nt.nodes.new("ShaderNodeTexVoronoi"); vor1.location = (-500, 40)
    vor1.feature = 'DISTANCE_TO_EDGE'; vor1.inputs["Scale"].default_value = 5.4; vor1.inputs["Randomness"].default_value = 0.94
    nt.links.new(warp_mix.outputs["Result"], vor1.inputs["Vector"])

    vor2 = nt.nodes.new("ShaderNodeTexVoronoi"); vor2.location = (-500, -240)
    vor2.feature = 'DISTANCE_TO_EDGE'; vor2.inputs["Scale"].default_value = 12.2; vor2.inputs["Randomness"].default_value = 0.96
    nt.links.new(warp_mix.outputs["Result"], vor2.inputs["Vector"])

    v2_off = nt.nodes.new("ShaderNodeMath"); v2_off.operation = 'ADD'; v2_off.location = (-360, -240)
    v2_off.inputs[1].default_value = 0.018
    nt.links.new(vor2.outputs["Distance"], v2_off.inputs[0])
    vor_min = nt.nodes.new("ShaderNodeMath"); vor_min.operation = 'MINIMUM'; vor_min.location = (-260, -80)
    nt.links.new(vor1.outputs["Distance"], vor_min.inputs[0]); nt.links.new(v2_off.outputs["Value"], vor_min.inputs[1])

    r_fade = nt.nodes.new("ShaderNodeValToRGB"); r_fade.location = (-480, 320)
    r_fade.color_ramp.interpolation = 'B_SPLINE'
    rfe = r_fade.color_ramp.elements
    rfe[0].position = 0.00; rfe[0].color = (1.0, 1.0, 1.0, 1)
    rfe[1].position = 0.30; rfe[1].color = (0.82, 0.82, 0.82, 1)
    rf2 = r_fade.color_ramp.elements.new(0.47); rf2.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(r_len.outputs["Value"], r_fade.inputs["Fac"])

    # Gentle radial widening near impact center (never blowing cracks into foamy puddles!)
    c_boost = nt.nodes.new("ShaderNodeMath"); c_boost.operation = 'MULTIPLY'; c_boost.location = (-260, 180)
    c_boost.inputs[1].default_value = 0.012
    nt.links.new(r_fade.outputs["Color"], c_boost.inputs[0])
    crack_val = nt.nodes.new("ShaderNodeMath"); crack_val.operation = 'SUBTRACT'; crack_val.location = (-100, -40)
    nt.links.new(vor_min.outputs["Value"], crack_val.inputs[0]); nt.links.new(c_boost.outputs["Value"], crack_val.inputs[1])

    # Layer 1: Rich Dark Broken Asphalt & Earth Fissure Bed (crisp high-contrast grounded crater!)
    dark_mask = nt.nodes.new("ShaderNodeValToRGB"); dark_mask.location = (80, -200)
    dark_mask.color_ramp.interpolation = 'B_SPLINE'
    dme = dark_mask.color_ramp.elements
    dme[0].position = 0.00; dme[0].color = (1.0, 1.0, 1.0, 1)
    dme[1].position = 0.044; dme[1].color = (0.84, 0.84, 0.84, 1)
    dm2 = dark_mask.color_ramp.elements.new(0.098); dm2.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(crack_val.outputs["Value"], dark_mask.inputs["Fac"])

    # Layer 2: Delicate Grainy Street-Chalk Dusting along crack shoulders (never solid sea-foam!)
    grain_n = nt.nodes.new("ShaderNodeTexNoise"); grain_n.location = (-100, -340)
    grain_n.inputs["Scale"].default_value = 85.0; grain_n.inputs["Detail"].default_value = 6.0; grain_n.inputs["Roughness"].default_value = 0.78
    nt.links.new(uv.outputs["UV"], grain_n.inputs["Vector"])

    chalk_band = nt.nodes.new("ShaderNodeValToRGB"); chalk_band.location = (80, -380)
    chalk_band.color_ramp.interpolation = 'B_SPLINE'
    cbe = chalk_band.color_ramp.elements
    cbe[0].position = 0.008; cbe[0].color = (0.0, 0.0, 0.0, 1)
    cbe[1].position = 0.032; cbe[1].color = (0.48, 0.48, 0.48, 1)
    cb2 = chalk_band.color_ramp.elements.new(0.072); cb2.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(crack_val.outputs["Value"], chalk_band.inputs["Fac"])

    chalk_dust = nt.nodes.new("ShaderNodeMath"); chalk_dust.operation = 'MULTIPLY'; chalk_dust.location = (260, -340)
    nt.links.new(chalk_band.outputs["Color"], chalk_dust.inputs[0]); nt.links.new(grain_n.outputs["Fac"], chalk_dust.inputs[1])

    # Layer 3: Hairline Warm Sunlit Honey-Gold Magic Filament deep inside each crack core!
    glow_mask = nt.nodes.new("ShaderNodeValToRGB"); glow_mask.location = (80, 60)
    glow_mask.color_ramp.interpolation = 'B_SPLINE'
    gme = glow_mask.color_ramp.elements
    gme[0].position = 0.000; gme[0].color = (1.0, 1.0, 1.0, 1)
    gme[1].position = 0.009; gme[1].color = (0.48, 0.48, 0.48, 1)
    gm2 = glow_mask.color_ramp.elements.new(0.023); gm2.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(crack_val.outputs["Value"], glow_mask.inputs["Fac"])

    # Warm Honey-Gold Impact Core -> Warm Amber-Chalk -> Sunlit Earth Rim (ZERO sci-fi blue!)
    r_col = nt.nodes.new("ShaderNodeValToRGB"); r_col.location = (-140, 340)
    r_col.color_ramp.interpolation = 'B_SPLINE'
    rce = r_col.color_ramp.elements
    rce[0].position = 0.00; rce[0].color = (1.00, 0.72, 0.16, 1.0)    # rich warm Manila honey-gold!
    rce[1].position = 0.22; rce[1].color = (0.98, 0.84, 0.42, 1.0)    # warm sunlit chalk-gold
    rc2 = r_col.color_ramp.elements.new(0.44); rc2.color = (0.90, 0.76, 0.48, 1.0)  # warm sand-chalk edge
    nt.links.new(r_len.outputs["Value"], r_col.inputs["Fac"])

    # Mix Dark Cracked Asphalt -> Subtle Powdery Chalk Rim -> Bright Warm Honey-Gold Hairline Core!
    mix_cd = nt.nodes.new("ShaderNodeMix"); mix_cd.data_type = 'RGBA'; mix_cd.location = (300, 260)
    mix_cd.inputs["A"].default_value = (0.075, 0.062, 0.052, 1.0)     # grounded dark cracked Manila asphalt!
    mix_cd.inputs["B"].default_value = (0.86, 0.80, 0.66, 1.0)        # powdery scuffed street-chalk dust
    nt.links.new(chalk_dust.outputs["Value"], mix_cd.inputs["Factor"])

    mix_bc = nt.nodes.new("ShaderNodeMix"); mix_bc.data_type = 'RGBA'; mix_bc.location = (470, 240)
    nt.links.new(glow_mask.outputs["Color"], mix_bc.inputs["Factor"])
    nt.links.new(mix_cd.outputs["Result"], mix_bc.inputs["A"])
    nt.links.new(r_col.outputs["Color"], mix_bc.inputs["B"])
    nt.links.new(mix_bc.outputs["Result"], bsdf.inputs["Base Color"])

    em_mul = nt.nodes.new("ShaderNodeMath"); em_mul.operation = 'MULTIPLY'; em_mul.location = (380, 40)
    nt.links.new(glow_mask.outputs["Color"], em_mul.inputs[0]); nt.links.new(r_fade.outputs["Color"], em_mul.inputs[1])
    em_str = nt.nodes.new("ShaderNodeMath"); em_str.operation = 'MULTIPLY'; em_str.location = (520, 40)
    em_str.inputs[1].default_value = 1.65
    nt.links.new(em_mul.outputs["Value"], em_str.inputs[0])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(r_col.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        nt.links.new(em_str.outputs["Value"], bsdf.inputs["Emission Strength"])

    center_soft = nt.nodes.new("ShaderNodeValToRGB"); center_soft.location = (-140, -520)
    center_soft.color_ramp.interpolation = 'B_SPLINE'
    cse = center_soft.color_ramp.elements
    cse[0].position = 0.00; cse[0].color = (0.72, 0.72, 0.72, 1)
    cse[1].position = 0.12; cse[1].color = (0.34, 0.34, 0.34, 1)
    cs2 = center_soft.color_ramp.elements.new(0.24); cs2.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(r_len.outputs["Value"], center_soft.inputs["Fac"])

    a_comb = nt.nodes.new("ShaderNodeMath"); a_comb.operation = 'MAXIMUM'; a_comb.location = (360, -200)
    nt.links.new(dark_mask.outputs["Color"], a_comb.inputs[0]); nt.links.new(center_soft.outputs["Color"], a_comb.inputs[1])
    a_final = nt.nodes.new("ShaderNodeMath"); a_final.operation = 'MULTIPLY'; a_final.location = (520, -200)
    nt.links.new(a_comb.outputs["Value"], a_final.inputs[0]); nt.links.new(r_fade.outputs["Color"], a_final.inputs[1])
    nt.links.new(a_final.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_soft_mote_mat(name, col_rgb=(1.00, 0.84, 0.36), emit_strength=1.35, max_alpha=0.88):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (560, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (260, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs: bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-440, -140); lw.inputs["Blend"].default_value = 0.40
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.location = (-240, -140); inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.location = (-80, -140); pw.inputs[1].default_value = 1.65
    nt.links.new(inv.outputs["Value"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.location = (80, -140); mul.inputs[1].default_value = max_alpha
    nt.links.new(pw.outputs["Value"], mul.inputs[0]); nt.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_fresnel_sunbeam_dome_mat(name, rim_warm=(1.00, 0.88, 0.56), rim_chalk=(0.98, 0.96, 0.90), emit_strength=0.85, max_alpha=0.28):
    """Whisper-soft sunlit afternoon air-shimmer dome (natural atmospheric wave, zero sci-fi neon!)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (340, 0)
    bsdf.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-460, 120); lw.inputs["Blend"].default_value = 0.30
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-160, 180); cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.15; ce[0].color = (*rim_chalk, 1.0)
    ce[1].position = 0.85; ce[1].color = (*rim_warm, 1.0)
    nt.links.new(lw.outputs["Facing"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs: nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-660, -220)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-460, -220)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-220, -220); rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1); ve[1].position = 0.24; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(0.84); v2.color = (0.75, 0.75, 0.75, 1)
    v3 = rv.color_ramp.elements.new(1.00); v3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.location = (-200, -20); pw.inputs[1].default_value = 2.8
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (20, -100)
    nt.links.new(pw.outputs["Value"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (180, -100); m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_soft_dust_mat(name, col_rgb=(0.86, 0.74, 0.56), max_alpha=0.34):
    """Wispy 3D-noise-eroded warm Manila afternoon dust cloud (zero spherical blob edges!)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (340, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0); bsdf.inputs["Roughness"].default_value = 0.96
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs: bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = 0.26

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-560, -160); lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.location = (-360, -160); inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.location = (-180, -160); pw.inputs[1].default_value = 2.35
    nt.links.new(inv.outputs["Value"], pw.inputs[0])

    # 3D wispy turbulence breaks up puff outlines into swirling street-dust curls!
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-560, 140)
    dn = nt.nodes.new("ShaderNodeTexNoise"); dn.location = (-360, 140)
    dn.inputs["Scale"].default_value = 2.4; dn.inputs["Detail"].default_value = 5.0; dn.inputs["Roughness"].default_value = 0.68
    nt.links.new(tc.outputs["Object"], dn.inputs["Vector"])
    dm = nt.nodes.new("ShaderNodeMapRange"); dm.location = (-160, 140)
    dm.inputs["From Min"].default_value = 0.30; dm.inputs["From Max"].default_value = 0.74
    dm.inputs["To Min"].default_value = 0.0; dm.inputs["To Max"].default_value = 1.0
    nt.links.new(dn.outputs["Fac"], dm.inputs["Value"])

    m_w = nt.nodes.new("ShaderNodeMath"); m_w.operation = 'MULTIPLY'; m_w.location = (20, -60)
    nt.links.new(pw.outputs["Value"], m_w.inputs[0]); nt.links.new(dm.outputs["Result"], m_w.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.location = (180, -100); mul.inputs[1].default_value = max_alpha
    nt.links.new(m_w.outputs["Value"], mul.inputs[0]); nt.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_flowing_mist_mat(name, inner_rgb=(1.00, 0.80, 0.38), outer_rgb=(0.80, 0.88, 0.96), emit_strength=0.58, max_alpha=0.30, hollow_center=True):
    """Silky low-hugging atmospheric ground mist: center-clear so cracked earth & Jumong stay crisp, dreamy golden-to-cool mist swirling around the 2m-5.5m perimeter!"""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (860, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (560, 0)
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-980, 0)
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'; sub.location = (-760, 240)
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(uv.outputs["UV"], sub.inputs[0])
    r_len = nt.nodes.new("ShaderNodeVectorMath"); r_len.operation = 'LENGTH'; r_len.location = (-560, 240)
    nt.links.new(sub.outputs["Vector"], r_len.inputs[0])

    # Warm golden aura inner mist -> dreamy cool afternoon vapor outer mist!
    col_ramp = nt.nodes.new("ShaderNodeValToRGB"); col_ramp.location = (-260, 320)
    col_ramp.color_ramp.interpolation = 'B_SPLINE'
    ce = col_ramp.color_ramp.elements
    ce[0].position = 0.14; ce[0].color = (*inner_rgb, 1.0)
    ce[1].position = 0.42; ce[1].color = (*outer_rgb, 1.0)
    nt.links.new(r_len.outputs["Value"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs: nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength

    # High-contrast swirling wisps (true carved mist tendrils, NEVER uniform milky sheet!)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-760, -60)
    n1.inputs["Scale"].default_value = 4.6; n1.inputs["Detail"].default_value = 6.0
    n1.inputs["Roughness"].default_value = 0.65; n1.inputs["Distortion"].default_value = 2.1
    nt.links.new(uv.outputs["UV"], n1.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-460, -60)
    n_map.inputs["From Min"].default_value = 0.40; n_map.inputs["From Max"].default_value = 0.80
    n_map.inputs["To Min"].default_value = 0.00; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n1.outputs["Fac"], n_map.inputs["Value"])

    # Truly center-clear envelope so Jumong & dark broken asphalt fissures stay razor-crisp!
    rad_mask = nt.nodes.new("ShaderNodeValToRGB"); rad_mask.location = (-260, -240)
    rad_mask.color_ramp.interpolation = 'B_SPLINE'
    re = rad_mask.color_ramp.elements
    if hollow_center:
        re[0].position = 0.00; re[0].color = (0.00, 0.00, 0.00, 1)
        re[1].position = 0.13; re[1].color = (0.04, 0.04, 0.04, 1)
        r2 = rad_mask.color_ramp.elements.new(0.28); r2.color = (0.95, 0.95, 0.95, 1)
        r3 = rad_mask.color_ramp.elements.new(0.40); r3.color = (0.80, 0.80, 0.80, 1)
        r4 = rad_mask.color_ramp.elements.new(0.49); r4.color = (0.00, 0.00, 0.00, 1)
    else:
        re[0].position = 0.00; re[0].color = (0.80, 0.80, 0.80, 1)
        re[1].position = 0.28; re[1].color = (0.65, 0.65, 0.65, 1)
        r2 = rad_mask.color_ramp.elements.new(0.49); r2.color = (0.00, 0.00, 0.00, 1)
    nt.links.new(r_len.outputs["Value"], rad_mask.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (80, -140)
    nt.links.new(n_map.outputs["Result"], m1.inputs[0]); nt.links.new(rad_mask.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (280, -140)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_aura_veil_mat(name, bot_rgb=(1.00, 0.72, 0.18), top_rgb=(1.00, 0.94, 0.72), emit_strength=1.45, max_alpha=0.22):
    """Feathered volumetric-feeling golden-hour aura sunbeams: INVERTED Fresnel (zero hard cone edges!) + exponential vertical fade (zero top cutoff!)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"): mat.use_backface_culling = False
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (860, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (560, 0)
    bsdf.inputs["Roughness"].default_value = 0.50
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-900, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-680, -120)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-260, 280)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.06; ce[0].color = (*bot_rgb, 1.0)
    ce[1].position = 0.65; ce[1].color = (*top_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs: nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength

    # Soft wispy vertical sunbeam shafts (varying softly around the ring so it feels like real magical light rays!)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-680, 120)
    mp.inputs["Scale"].default_value = (14.0, 1.1, 1.0)
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.location = (-460, 120)
    ns.inputs["Scale"].default_value = 1.8; ns.inputs["Detail"].default_value = 3.0; ns.inputs["Distortion"].default_value = 0.45
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nm = nt.nodes.new("ShaderNodeMapRange"); nm.location = (-240, 60)
    nm.inputs["From Min"].default_value = 0.34; nm.inputs["From Max"].default_value = 0.78
    nm.inputs["To Min"].default_value = 0.04; nm.inputs["To Max"].default_value = 1.00
    nt.links.new(ns.outputs["Fac"], nm.inputs["Value"])

    # Steep vertical fade: glowing warmly just above the cracked court, vanishing completely well below v=0.88 (ZERO top line!)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-260, -220)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0.00, 0.00, 0.00, 1)
    ve[1].position = 0.12; ve[1].color = (1.00, 1.00, 1.00, 1)
    v2 = rv.color_ramp.elements.new(0.42); v2.color = (0.28, 0.28, 0.28, 1)
    v3 = rv.color_ramp.elements.new(0.84); v3.color = (0.00, 0.00, 0.00, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    # INVERTED Fresnel (1 - Facing)^2.35 so left/right silhouette edges dissolve smoothly to 0.0 (ZERO lampshade cone edges!)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-660, -400); lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.location = (-460, -400); inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    fr_pw = nt.nodes.new("ShaderNodeMath"); fr_pw.operation = 'POWER'; fr_pw.location = (-260, -400); fr_pw.inputs[1].default_value = 2.35
    nt.links.new(inv.outputs["Value"], fr_pw.inputs[0])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (20, -80)
    nt.links.new(nm.outputs["Result"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (180, -140)
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(fr_pw.outputs["Value"], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.location = (360, -140)
    m3.inputs[1].default_value = max_alpha
    nt.links.new(m2.outputs["Value"], m3.inputs[0])
    nt.links.new(m3.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_body_aura_mat(name, col_rgb=(1.00, 0.80, 0.28), emit_strength=1.70, max_alpha=0.22):
    """Feathered radial sunlit aura glow (smooth (1 - Facing)^3.4 falloff -> ZERO hard bubble or polygon edge!)."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (340, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0); bsdf.inputs["Roughness"].default_value = 0.4
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs: bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-440, -120); lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.location = (-240, -120); inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.location = (-60, -120); pw.inputs[1].default_value = 3.4
    nt.links.new(inv.outputs["Value"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.location = (140, -120)
    mul.inputs[1].default_value = max_alpha
    nt.links.new(pw.outputs["Value"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ground_aura_glow_mat(name, core_rgb=(1.00, 0.72, 0.16), rim_rgb=(1.00, 0.86, 0.44), emit_strength=1.35, max_alpha=0.26):
    """Soft golden radial floor aura glow illuminating the fractured crater from below without washing out dark cracks!"""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (660, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (360, 0)
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = 0.0
    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-740, 0)
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'; sub.location = (-540, 0)
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(uv.outputs["UV"], sub.inputs[0])
    r_len = nt.nodes.new("ShaderNodeVectorMath"); r_len.operation = 'LENGTH'; r_len.location = (-340, 0)
    nt.links.new(sub.outputs["Vector"], r_len.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-100, 180); cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (*core_rgb, 1.0)
    ce[1].position = 0.42; ce[1].color = (*rim_rgb, 1.0)
    nt.links.new(r_len.outputs["Value"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs: nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength
    ar = nt.nodes.new("ShaderNodeValToRGB"); ar.location = (-100, -140); ar.color_ramp.interpolation = 'B_SPLINE'
    ae = ar.color_ramp.elements
    ae[0].position = 0.00; ae[0].color = (1.0, 1.0, 1.0, 1)
    ae[1].position = 0.22; ae[1].color = (0.45, 0.45, 0.45, 1)
    a2 = ar.color_ramp.elements.new(0.48); a2.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(r_len.outputs["Value"], ar.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.location = (160, -140)
    mul.inputs[1].default_value = max_alpha
    nt.links.new(ar.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_solid_mat(name, col_rgb, rough=0.72, emit_rgb=None, emit_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if alpha < 0.99 and hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"): mat.use_backface_culling = False
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (380, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (100, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0); bsdf.inputs["Roughness"].default_value = rough
    if "Emission Color" in bsdf.inputs:
        ec = emit_rgb if emit_rgb else col_rgb
        bsdf.inputs["Emission Color"].default_value = (*ec, 1.0)
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emit_strength
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Organic Smooth Meshes (Tropical Mango/Narra Leaf, Curved Palay Blade, Chalk Rings, Wind Curls!)
# ---------------------------------------------------------------------------
def build_tropical_leaf_mesh(name, length=0.26, width=0.11):
    """Soft, gently cupped rounded Filipino mango/narra tropical leaf (ZERO jagged spikes!)."""
    bm = bmesh.new()
    segs = 6
    rings = []
    for i in range(segs + 1):
        u = i / segs
        y = (u - 0.5) * length
        # Smooth organic oval teardrop contour
        hw = width * 0.5 * (math.sin(u * math.pi) ** 0.75)
        cup = 0.018 * math.sin(u * math.pi)
        arch = 0.022 * math.sin(u * math.pi)
        if i == 0 or i == segs:
            v = bm.verts.new(Vector((0.0, y, arch * 0.4)))
            rings.append((v, v, v))
        else:
            vl = bm.verts.new(Vector((-hw, y, arch + cup)))
            vm = bm.verts.new(Vector(( 0.0, y, arch)))
            vr = bm.verts.new(Vector(( hw, y, arch + cup)))
            rings.append((vl, vm, vr))
    for i in range(segs):
        a = rings[i]; b = rings[i + 1]
        if i == 0:
            f1 = bm.faces.new((a[1], b[1], b[0])); f2 = bm.faces.new((a[1], b[2], b[1]))
            f1.smooth = True; f2.smooth = True
        elif i == segs - 1:
            f1 = bm.faces.new((a[0], a[1], b[1])); f2 = bm.faces.new((a[1], a[2], b[1]))
            f1.smooth = True; f2.smooth = True
        else:
            f1 = bm.faces.new((a[0], a[1], b[1], b[0])); f2 = bm.faces.new((a[1], a[2], b[2], b[1]))
            f1.smooth = True; f2.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_palay_blade_mesh(name, length=0.30, width=0.042):
    """Curved golden rice-straw / palay blade matching Jumong's Skill 1 identity!"""
    bm = bmesh.new()
    segs = 6
    rings = []
    for i in range(segs + 1):
        u = i / segs
        y = (u - 0.5) * length
        hw = width * 0.5 * (0.25 + 0.75 * math.sin(u * math.pi))
        z = 0.035 * math.sin(u * math.pi)
        x_s = 0.024 * math.sin(u * math.pi * 1.6)
        rings.append((bm.verts.new(Vector((-hw + x_s, y, z))), bm.verts.new(Vector((hw + x_s, y, z)))))
    for i in range(segs):
        a0, a1 = rings[i]; b0, b1 = rings[i + 1]
        f = bm.faces.new((a0, a1, b1, b0)); f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_smooth_ring_mesh(name, r_in, r_out, segs=64, z=0.018):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    ri, ro = [], []
    for i in range(segs):
        th = (i / segs) * 2.0 * math.pi
        ri.append(bm.verts.new(Vector((math.cos(th) * r_in,  math.sin(th) * r_in,  z))))
        ro.append(bm.verts.new(Vector((math.cos(th) * r_out, math.sin(th) * r_out, z))))
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((ri[i], ro[i], ro[inext], ri[inext])); f.smooth = True
        f.loops[0][uv_layer].uv = (i / segs, 0.0); f.loops[1][uv_layer].uv = (i / segs, 1.0)
        f.loops[2][uv_layer].uv = ((i + 1) / segs, 1.0); f.loops[3][uv_layer].uv = ((i + 1) / segs, 0.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_uv_quad_plane(name, half_size=5.40, z=0.015):
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    v0 = bm.verts.new(Vector((-half_size, -half_size, z))); v1 = bm.verts.new(Vector((half_size, -half_size, z)))
    v2 = bm.verts.new(Vector(( half_size,  half_size, z))); v3 = bm.verts.new(Vector((-half_size, half_size, z)))
    f = bm.faces.new((v0, v1, v2, v3))
    f.loops[0][uv_layer].uv = (0, 0); f.loops[1][uv_layer].uv = (1, 0)
    f.loops[2][uv_layer].uv = (1, 1); f.loops[3][uv_layer].uv = (0, 1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_uv_disc_mesh(name, radius=5.0, segs=48, z=0.013):
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    vc = bm.verts.new(Vector((0, 0, z)))
    ring = [bm.verts.new(Vector((math.cos(i / segs * 2 * math.pi) * radius, math.sin(i / segs * 2 * math.pi) * radius, z))) for i in range(segs)]
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((vc, ring[i], ring[inext]))
        a0, a1 = (i / segs) * 2 * math.pi, (inext / segs) * 2 * math.pi
        f.loops[0][uv_layer].uv = (0.5, 0.5)
        f.loops[1][uv_layer].uv = (0.5 + 0.5 * math.cos(a0), 0.5 + 0.5 * math.sin(a0))
        f.loops[2][uv_layer].uv = (0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_hemisphere_dome_mesh(name, radius=1.0, u_segs=40, v_segs=16):
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    rings = []
    for j in range(v_segs + 1):
        v = j / v_segs; phi = v * (math.pi * 0.48)
        r = math.cos(phi) * radius; z = math.sin(phi) * radius * 0.58 + 0.02
        ring = [bm.verts.new(Vector((math.cos(i / u_segs * 2 * math.pi) * r, math.sin(i / u_segs * 2 * math.pi) * r, z))) for i in range(u_segs)]
        rings.append((ring, v))
    for j in range(v_segs):
        r0, v0 = rings[j]; r1, v1 = rings[j + 1]
        for i in range(u_segs):
            inext = (i + 1) % u_segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i])); f.smooth = True
            f.loops[0][uv_layer].uv = (i / u_segs, v0); f.loops[1][uv_layer].uv = ((i + 1) / u_segs, v0)
            f.loops[2][uv_layer].uv = ((i + 1) / u_segs, v1); f.loops[3][uv_layer].uv = (i / u_segs, v1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_flowing_wind_curl(name, r_bot=0.85, r_top=2.35, height=2.2, turns=0.72, width=0.38):
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32; rings = []
    for i in range(segs + 1):
        u = i / segs; th = u * turns * 2.0 * math.pi
        r = lerp(r_bot, r_top, u ** 0.72)
        z = 0.04 + height * (u ** 0.85) + 0.14 * math.sin(u * math.pi * 2.0)
        w = width * math.sin(u * math.pi)
        cx, cy = math.cos(th) * r, math.sin(th) * r
        rings.append((bm.verts.new(Vector((cx, cy, z - w * 0.5))), bm.verts.new(Vector((cx, cy, z + w * 0.5))), u))
    for i in range(segs):
        a0, a1, u0 = rings[i]; b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1)); f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0); f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0); f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_cow_horn_emblem_mesh(name, scale=0.86, z=0.020):
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    pts = [Vector(((i / 20.0 * 2 - 1) * 0.78 * scale, -((-0.18 + 0.52 * ((i / 20.0 * 2 - 1) ** 2)) * scale - 0.14 * scale), 0.0)) for i in range(21)]
    rings = []; n = len(pts)
    for i, p in enumerate(pts):
        u = i / max(1, n - 1)
        tang = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        perp = Vector((-tang.y, tang.x, 0.0))
        w = 0.095 * scale * math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.55
        rings.append((bm.verts.new(Vector((p.x - perp.x * w, p.y - perp.y * w, z))), bm.verts.new(Vector((p.x + perp.x * w, p.y + perp.y * w, z))), u))
    for i in range(n - 1):
        a0, a1, u0 = rings[i]; b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1)); f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0); f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0); f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_soft_comet_veil_mesh(name, length=3.8, width_head=1.05, width_tail=0.22):
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 24
    for rot_ang, wave_ph in [(0.0, 0.0), (58.0, 1.8), (-58.0, 3.6)]:
        rm = Matrix.Rotation(math.radians(rot_ang), 3, 'Y')
        rings = []
        for i in range(segs + 1):
            u = i / segs; y = u * length
            w = lerp(width_head, width_tail, u ** 0.65) * math.sin(clamp(u * 1.03, 0.04, 0.99) * math.pi) ** 0.45
            sway = 0.09 * math.sin(u * math.pi * 2.5 + wave_ph) * u
            rings.append((bm.verts.new(rm @ Vector((-w * 0.5 + sway, y, 0.0))), bm.verts.new(rm @ Vector((w * 0.5 + sway, y, 0.0))), u))
        for i in range(segs):
            a0, a1, u0 = rings[i]; b0, b1, u1 = rings[i + 1]
            f = bm.faces.new((a0, b0, b1, a1)); f.smooth = True
            f.loops[0][uv_layer].uv = (u0, 0.0); f.loops[1][uv_layer].uv = (u1, 0.0)
            f.loops[2][uv_layer].uv = (u1, 1.0); f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_soft_orb_mesh(name, radius=0.068):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_smooth_pebble_mesh(name, radius=0.085, seed=77):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    rng = random.Random(seed)
    sx, sy, sz = rng.uniform(0.85, 1.30), rng.uniform(0.80, 1.25), rng.uniform(0.45, 0.78)
    for v in bm.verts:
        lump = 1.0 + 0.14 * math.sin(v.co.x * 22.0 + seed) + 0.10 * math.cos(v.co.y * 19.0 - seed)
        v.co.x *= sx * lump; v.co.y *= sy * lump; v.co.z *= sz * lump
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_soft_puff_mesh(name, radius=0.62):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    for v in bm.verts:
        lump = 1.0 + 0.12 * math.sin(v.co.x * 6.5 + v.co.y * 5.8) + 0.08 * math.cos(v.co.z * 7.2)
        v.co *= lump; v.co.z *= 0.78
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_mist_saucer_mesh(name, radius=5.8, rings=10, segs=40, wave_amp=0.14, seed=11):
    """Gently undulating organic ground-mist blanket (zero flat plane feel, full 0..1 UVs)."""
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    vc = bm.verts.new(Vector((0.0, 0.0, 0.0)))
    ring_verts = []
    for r_i in range(1, rings + 1):
        rf = r_i / rings
        rad = rf * radius
        rv = []
        for s_i in range(segs):
            th = (s_i / segs) * 2.0 * math.pi
            x, y = math.cos(th) * rad, math.sin(th) * rad
            z = wave_amp * (math.sin(th * 3.0 + seed) * 0.55 + math.cos(rf * math.pi * 2.0 + seed) * 0.45) * math.sin(rf * math.pi)
            rv.append(bm.verts.new(Vector((x, y, z))))
        ring_verts.append((rv, rf))
    r0, rf0 = ring_verts[0]
    for s_i in range(segs):
        sn = (s_i + 1) % segs
        f = bm.faces.new((vc, r0[s_i], r0[sn])); f.smooth = True
        a0, a1 = (s_i / segs) * 2 * math.pi, (sn / segs) * 2 * math.pi
        f.loops[0][uv_layer].uv = (0.5, 0.5)
        f.loops[1][uv_layer].uv = (0.5 + 0.5 * rf0 * math.cos(a0), 0.5 + 0.5 * rf0 * math.sin(a0))
        f.loops[2][uv_layer].uv = (0.5 + 0.5 * rf0 * math.cos(a1), 0.5 + 0.5 * rf0 * math.sin(a1))
    for k in range(len(ring_verts) - 1):
        ra, rfa = ring_verts[k]; rb, rfb = ring_verts[k + 1]
        for s_i in range(segs):
            sn = (s_i + 1) % segs
            f = bm.faces.new((ra[s_i], rb[s_i], rb[sn], ra[sn])); f.smooth = True
            a0, a1 = (s_i / segs) * 2 * math.pi, (sn / segs) * 2 * math.pi
            f.loops[0][uv_layer].uv = (0.5 + 0.5 * rfa * math.cos(a0), 0.5 + 0.5 * rfa * math.sin(a0))
            f.loops[1][uv_layer].uv = (0.5 + 0.5 * rfb * math.cos(a0), 0.5 + 0.5 * rfb * math.sin(a0))
            f.loops[2][uv_layer].uv = (0.5 + 0.5 * rfb * math.cos(a1), 0.5 + 0.5 * rfb * math.sin(a1))
            f.loops[3][uv_layer].uv = (0.5 + 0.5 * rfa * math.cos(a1), 0.5 + 0.5 * rfa * math.sin(a1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_aura_curtain_mesh(name, r_bot=2.8, r_top=3.9, height=3.2, u_segs=48, v_segs=10):
    """Flared silky vertical sunlit aura-light curtain rising smoothly from the cracked court!"""
    bm = bmesh.new(); uv_layer = bm.loops.layers.uv.new("UVMap")
    rings = []
    for j in range(v_segs + 1):
        v = j / v_segs
        r = lerp(r_bot, r_top, v ** 1.15)
        z = 0.02 + v * height
        rv = []
        for i in range(u_segs):
            th = (i / u_segs) * 2.0 * math.pi
            wob = 1.0 + 0.04 * math.sin(th * 5.0 + v * 3.0)
            rv.append(bm.verts.new(Vector((math.cos(th) * r * wob, math.sin(th) * r * wob, z))))
        rings.append((rv, v))
    for j in range(v_segs):
        ra, va = rings[j]; rb, vb = rings[j + 1]
        for i in range(u_segs):
            inext = (i + 1) % u_segs
            f = bm.faces.new((ra[i], ra[inext], rb[inext], rb[i])); f.smooth = True
            f.loops[0][uv_layer].uv = (i / u_segs, va); f.loops[1][uv_layer].uv = ((i + 1) / u_segs, va)
            f.loops[2][uv_layer].uv = ((i + 1) / u_segs, vb); f.loops[3][uv_layer].uv = (i / u_segs, vb)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def make_anim_point_light(col, name, color_rgb, radius=1.2):
    ld = bpy.data.lights.new(name, type='POINT')
    ld.color = color_rgb
    ld.energy = 0.0
    if hasattr(ld, "shadow_soft_size"):
        ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    return lo, ld


def key_light(lo, ld, f, loc, energy):
    lo.location = Vector(loc)
    lo.keyframe_insert("location", frame=f)
    ld.energy = energy
    ld.keyframe_insert("energy", frame=f)


def make_chalk_baka_silhouette_mat(name):
    """
    Playful Magical Street-Chalk Crouching Baka Silhouette Shader (Single Seamless Shell -> ZERO inner overlap!):
    - Translucent warm golden-honey interior mist so it pops cleanly against sunlit Manila concrete & shadows
    - Crisp luminous powdery cream-chalk & warm sunlit-gold Fresnel rim outline!
    """
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (780, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (460, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 160)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-640, -140)
    lw.inputs["Blend"].default_value = 0.36

    # Powdery 3D street-chalk grain
    n_grain = nt.nodes.new("ShaderNodeTexNoise"); n_grain.location = (-600, 220)
    n_grain.inputs["Scale"].default_value = 22.0
    n_grain.inputs["Detail"].default_value = 6.0
    n_grain.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], n_grain.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-360, 220)
    n_map.inputs["From Min"].default_value = 0.18; n_map.inputs["From Max"].default_value = 0.80
    n_map.inputs["To Min"].default_value = 0.68; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_grain.outputs["Fac"], n_map.inputs["Value"])

    # Warm sunlit honey-gold body -> luminous powdery chalk-cream silhouette outline!
    cr_col = nt.nodes.new("ShaderNodeValToRGB"); cr_col.location = (-220, 60)
    cr_col.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_col.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (0.96, 0.62, 0.14, 1.0)
    ce[1].position = 0.48; ce[1].color = (1.00, 0.80, 0.32, 1.0)
    c2 = cr_col.color_ramp.elements.new(0.82); c2.color = (1.00, 0.96, 0.86, 1.0)
    nt.links.new(lw.outputs["Facing"], cr_col.inputs["Fac"])

    nt.links.new(cr_col.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr_col.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.65

    # Clean Fresnel outline: airy golden mist inside (0.22) -> bold powdery chalk silhouette rim (0.94)!
    cr_a = nt.nodes.new("ShaderNodeValToRGB"); cr_a.location = (-220, -180)
    cr_a.color_ramp.interpolation = 'B_SPLINE'
    ae = cr_a.color_ramp.elements
    ae[0].position = 0.00; ae[0].color = (0.22, 0.22, 0.22, 1.0)
    ae[1].position = 0.42; ae[1].color = (0.48, 0.48, 0.48, 1.0)
    a2 = cr_a.color_ramp.elements.new(0.76); a2.color = (0.94, 0.94, 0.94, 1.0)
    nt.links.new(lw.outputs["Facing"], cr_a.inputs["Fac"])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (140, -80)
    nt.links.new(cr_a.outputs["Color"], ma.inputs[0])
    nt.links.new(n_map.outputs["Result"], ma.inputs[1])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _loft_closed_tube(bm, uv_layer, stations, rad_segs=18):
    """Smooth closed organic tube loft along 3D spine stations."""
    rings = []
    for c, right, up, rx, rz, u in stations:
        ring = []
        for s in range(rad_segs):
            th = (s / rad_segs) * 2.0 * math.pi
            pt = c + right * (math.cos(th) * rx) + up * (math.sin(th) * rz)
            ring.append(bm.verts.new(pt))
        rings.append((ring, u))

    for i in range(len(rings) - 1):
        r0, u0 = rings[i]
        r1, u1 = rings[i + 1]
        for s in range(rad_segs):
            sn = (s + 1) % rad_segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.smooth = True
            v0, v1 = s / rad_segs, (s + 1) / rad_segs
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u0, v1)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u1, v0)

    c_start, _, _, _, _, u_start = stations[0]
    c_end, _, _, _, _, u_end = stations[-1]
    v_s = bm.verts.new(c_start)
    v_e = bm.verts.new(c_end)
    r_first, _ = rings[0]
    r_last, _ = rings[-1]
    for s in range(rad_segs):
        sn = (s + 1) % rad_segs
        f0 = bm.faces.new((v_s, r_first[sn], r_first[s])); f0.smooth = True
        for lp in f0.loops: lp[uv_layer].uv = (u_start, 0.5)
        f1 = bm.faces.new((v_e, r_last[s], r_last[sn])); f1.smooth = True
        for lp in f1.loops: lp[uv_layer].uv = (u_end, 0.5)


def build_chalk_baka_silhouette_mesh(name="ME_FX_Baka_ChalkSilhouette"):
    """
    SINGLE UNIFIED WATER-TIGHT SCULPTED PLAYFUL FILIPINO CROUCHING 'BAKA' (CARABAO) SILHOUETTE!
    Uses Blender Voxel Remesh + Laplacian Smooth + Decimate to fuse body, cute carabao head/muzzle,
    sweeping kalabaw crescent horns, floppy cow ears, tucked crouching legs, and curled tail into
    ONE SEAMLESS HOLLOW OUTER SHELL -> ZERO internal overlapping alpha artifacts, silky smooth form!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    X_AX = Vector((1.0, 0.0, 0.0))
    Z_AX = Vector((0.0, 0.0, 1.0))

    # 1. Plump, Bouncy Crouching Carabao Torso & Broad Arched Back (crests at Z=0.55m for Jumong's palms!)
    body_profile = [
        ( 0.38, 0.25, 0.08, 0.08),
        ( 0.32, 0.30, 0.22, 0.19),
        ( 0.20, 0.33, 0.26, 0.22),
        ( 0.02, 0.34, 0.27, 0.22),  # broad inviting arched back (top Z ~ 0.56m!)
        (-0.15, 0.34, 0.26, 0.22),  # strong rounded shoulders
        (-0.28, 0.31, 0.21, 0.18),  # thick stylized carabao neck
        (-0.35, 0.31, 0.14, 0.14),
    ]
    body_stations = []
    n_b = len(body_profile)
    for i, (y, zc, rx, rz) in enumerate(body_profile):
        y0, z0 = body_profile[max(0, i - 1)][0], body_profile[max(0, i - 1)][1]
        y1, z1 = body_profile[min(n_b - 1, i + 1)][0], body_profile[min(n_b - 1, i + 1)][1]
        tang = Vector((0.0, y1 - y0, z1 - z0)).normalized()
        up = X_AX.cross(tang).normalized()
        if up.z < 0: up = -up
        body_stations.append((Vector((0.0, y, zc)), X_AX, up, rx, rz, i / (n_b - 1)))
    _loft_closed_tube(bm, uv_layer, body_stations, rad_segs=20)

    # 2. Cute Distinct Carabao Head & Broad Bovine Muzzle (tucked slightly down so Jumong vaults cleanly!)
    head_profile = [
        (-0.30, 0.36, 0.15, 0.14),  # crown / poll (where horns & ears sprout!)
        (-0.40, 0.38, 0.15, 0.14),  # broad friendly brow
        (-0.49, 0.34, 0.13, 0.12),  # bridge of nose
        (-0.58, 0.28, 0.145, 0.11), # wide rounded cute cow/carabao snout!
        (-0.63, 0.26, 0.08, 0.07),
    ]
    h_stations = []
    nhp = len(head_profile)
    for i, (y, zc, rx, rz) in enumerate(head_profile):
        y0, z0 = head_profile[max(0, i - 1)][0], head_profile[max(0, i - 1)][1]
        y1, z1 = head_profile[min(nhp - 1, i + 1)][0], head_profile[min(nhp - 1, i + 1)][1]
        tang = Vector((0.0, y1 - y0, z1 - z0)).normalized()
        up = X_AX.cross(tang).normalized()
        if up.z < 0: up = -up
        h_stations.append((Vector((0.0, y, zc)), X_AX, up, rx, rz, i / (nhp - 1)))
    _loft_closed_tube(bm, uv_layer, h_stations, rad_segs=18)

    # 3. Iconic Sweeping Filipino Kalabaw (Carabao) Crescent Horns + Cute Floppy Ears + Tucked Crouching Legs!
    for side in (1.0, -1.0):
        # Sweeping wide curved crescent horns (classic Filipino carabao silhouette!)
        horn_pts = [
            (side * 0.08, -0.38, 0.47, 0.048),
            (side * 0.17, -0.39, 0.49, 0.045),
            (side * 0.27, -0.42, 0.51, 0.038),
            (side * 0.36, -0.45, 0.56, 0.030),
            (side * 0.42, -0.46, 0.63, 0.022),
            (side * 0.41, -0.45, 0.69, 0.014),
        ]
        h_st = []
        nh = len(horn_pts)
        for i, (hx, hy, hz, hr) in enumerate(horn_pts):
            p0 = Vector(horn_pts[max(0, i - 1)][:3])
            p1 = Vector(horn_pts[min(nh - 1, i + 1)][:3])
            tang = (p1 - p0).normalized()
            ref = Z_AX if abs(tang.dot(Z_AX)) < 0.9 else Vector((0.0, 1.0, 0.0))
            u_ax = tang.cross(ref).normalized()
            v_ax = u_ax.cross(tang).normalized()
            h_st.append((Vector((hx, hy, hz)), u_ax, v_ax, hr, hr * 0.92, i / (nh - 1)))
        _loft_closed_tube(bm, uv_layer, h_st, rad_segs=14)

        # Cute wide leaf-shaped calf ears right under the horns!
        ear_pts = [
            (side * 0.11, -0.36, 0.41, 0.032, 0.024),
            (side * 0.20, -0.35, 0.40, 0.046, 0.024),
            (side * 0.28, -0.35, 0.38, 0.036, 0.018),
            (side * 0.32, -0.36, 0.36, 0.016, 0.012),
        ]
        e_st = []
        ne = len(ear_pts)
        for i, (ex, ey, ez, erx, erz) in enumerate(ear_pts):
            p0 = Vector(ear_pts[max(0, i - 1)][:3])
            p1 = Vector(ear_pts[min(ne - 1, i + 1)][:3])
            tang = (p1 - p0).normalized()
            u_ax = tang.cross(Z_AX).normalized()
            v_ax = u_ax.cross(tang).normalized()
            e_st.append((Vector((ex, ey, ez)), u_ax, v_ax, erx, erz, i / (ne - 1)))
        _loft_closed_tube(bm, uv_layer, e_st, rad_segs=12)

        # Grounded crouched folded haunches & front knees (seamlessly fused into the crouching body!)
        for leg_pts in [
            # Front folded crouching leg
            [
                (side * 0.17, -0.15, 0.22, 0.085),
                (side * 0.19, -0.26, 0.10, 0.072),
                (side * 0.17, -0.18, 0.05, 0.064),
                (side * 0.14, -0.06, 0.04, 0.056),
            ],
            # Rear folded crouching haunch
            [
                (side * 0.19,  0.22, 0.24, 0.095),
                (side * 0.21,  0.28, 0.11, 0.076),
                (side * 0.18,  0.15, 0.05, 0.066),
                (side * 0.15,  0.03, 0.04, 0.056),
            ],
        ]:
            l_st = []
            nl = len(leg_pts)
            for i, (lx, ly, lz, lr) in enumerate(leg_pts):
                p0 = Vector(leg_pts[max(0, i - 1)][:3])
                p1 = Vector(leg_pts[min(nl - 1, i + 1)][:3])
                tang = (p1 - p0).normalized()
                ref = X_AX if abs(tang.dot(X_AX)) < 0.9 else Z_AX
                u_ax = tang.cross(ref).normalized()
                v_ax = u_ax.cross(tang).normalized()
                l_st.append((Vector((lx, ly, lz)), u_ax, v_ax, lr, lr * 0.92, i / (nl - 1)))
            _loft_closed_tube(bm, uv_layer, l_st, rad_segs=12)

    # 4. Playful Curled Tail with Soft Tuft at Rear Rump
    tail_pts = [
        (0.00, 0.34, 0.34, 0.036),
        (0.00, 0.43, 0.30, 0.026),
        (0.03, 0.47, 0.22, 0.024),
        (0.05, 0.44, 0.15, 0.034),
        (0.05, 0.43, 0.12, 0.018),
    ]
    t_st = []
    nt_len = len(tail_pts)
    for i, (tx, ty, tz, tr) in enumerate(tail_pts):
        p0 = Vector(tail_pts[max(0, i - 1)][:3])
        p1 = Vector(tail_pts[min(nt_len - 1, i + 1)][:3])
        tang = (p1 - p0).normalized()
        u_ax = tang.cross(X_AX).normalized()
        v_ax = u_ax.cross(tang).normalized()
        t_st.append((Vector((tx, ty, tz)), u_ax, v_ax, tr, tr, i / (nt_len - 1)))
    _loft_closed_tube(bm, uv_layer, t_st, rad_segs=10)

    # Fuse ALL sub-parts into ONE seamless, watertight, silky-smooth outer shell (ZERO internal alpha patches!)
    tmp_me = bpy.data.meshes.new(name + "_raw")
    bm.to_mesh(tmp_me)
    bm.free()

    tmp_obj = bpy.data.objects.new(name + "_tmp", tmp_me)
    bpy.context.scene.collection.objects.link(tmp_obj)

    m_rem = tmp_obj.modifiers.new("VoxelFuse", 'REMESH')
    m_rem.mode = 'VOXEL'
    m_rem.voxel_size = 0.015
    m_rem.adaptivity = 0.0
    m_rem.use_smooth_shade = True

    m_sm = tmp_obj.modifiers.new("SmoothShell", 'SMOOTH')
    m_sm.factor = 0.50
    m_sm.iterations = 10

    m_dec = tmp_obj.modifiers.new("CleanBudget", 'DECIMATE')
    m_dec.decimate_type = 'COLLAPSE'
    m_dec.ratio = 0.10

    dg = bpy.context.evaluated_depsgraph_get()
    ev_obj = tmp_obj.evaluated_get(dg)
    ev_mesh = ev_obj.to_mesh()

    bm_out = bmesh.new()
    bm_out.from_mesh(ev_mesh)
    ev_obj.to_mesh_clear()

    # Ground flush to Z=0.000m, smooth shade, clean UVs & outward normals
    min_z = min(v.co.z for v in bm_out.verts)
    for v in bm_out.verts:
        v.co.z -= min_z
    bmesh.ops.recalc_face_normals(bm_out, faces=bm_out.faces)
    uv_out = bm_out.loops.layers.uv.verify()
    for f in bm_out.faces:
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co
            lp[uv_out].uv = (clamp(co.x + 0.5), clamp((co.y + 0.65) / 1.15))

    me = bpy.data.meshes.new(name)
    bm_out.to_mesh(me)
    bm_out.free()

    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.meshes.remove(tmp_me, do_unlink=True)
    return me


def eval_jumong_world_pos(f):
    if f <= 6:
        return Vector((0.0, lerp(0.85, 0.02, (f - 1) / 5.0), 0.0))
    elif f <= 10:
        t = smoothstep((f - 6) / 4.0)
        return Vector((0.0, lerp(0.02, -0.14, t), lerp(0.0, 0.08, t)))
    elif f <= 22:
        t = ease_out_cubic((f - 10) / 12.0)
        return Vector((0.0, lerp(-0.14, -2.20, t), lerp(0.08, APEX_Z * 0.92, t)))
    elif f <= 46:
        t = (f - 22) / 24.0
        return Vector((0.0, lerp(-2.20, -3.15, t), APEX_Z * 0.92 + 0.36 * math.sin(t * math.pi)))
    elif f <= 58:
        t = (f - 46) / 12.0
        return Vector((0.0, lerp(-3.15, SLAM_Y, t ** 1.35), max(0.0, lerp(APEX_Z * 0.92, 0.0, t ** 1.55) + 0.45 * math.sin(t * math.pi))))
    return Vector((0.0, SLAM_Y, 0.0))


# ---------------------------------------------------------------------------
# Build Street-Chalk & Swirling Leaves / Palay Breeze VFX (ZERO Sci-Fi Cyan!)
# ---------------------------------------------------------------------------
def build_vfx():
    col_fx   = clear_collection("COL_FX_LuksongBaka_Ult")
    col_stun = clear_collection("COL_FX_Shared_StunHalos")

    mat_chalk_w  = make_chalk_ring_mat("MAT_FX_Baka_ChalkWhite",  (0.97, 0.94, 0.86), emit_strength=0.42, max_alpha=0.84, u_taper=False)
    mat_chalk_g  = make_chalk_ring_mat("MAT_FX_Baka_ChalkGold",   (1.00, 0.80, 0.34), emit_strength=0.58, max_alpha=0.80, u_taper=False)
    mat_chalk_gt = make_chalk_ring_mat("MAT_FX_Baka_ChalkGlyph",  (0.98, 0.92, 0.76), emit_strength=0.52, max_alpha=0.82, u_taper=True)
    mat_breeze_w = make_sunlit_breeze_mat("MAT_FX_Baka_BreezeIvory", (0.98, 0.88, 0.64), (1.00, 0.97, 0.86), emit_strength=0.68, max_alpha=0.42, u_taper=True)
    mat_breeze_g = make_sunlit_breeze_mat("MAT_FX_Baka_BreezeGold",  (0.98, 0.70, 0.20), (1.00, 0.90, 0.56), emit_strength=0.82, max_alpha=0.46, u_taper=True)
    mat_breeze_r = make_sunlit_breeze_mat("MAT_FX_Baka_DiveRing",    (0.98, 0.86, 0.58), (1.00, 0.97, 0.88), emit_strength=0.65, max_alpha=0.38, u_taper=False)
    mat_earth    = make_organic_earth_chalk_rift_mat("MAT_FX_Baka_EarthChalkRift")
    mat_dome     = make_fresnel_sunbeam_dome_mat("MAT_FX_Baka_SunbeamDome", max_alpha=0.22)
    mat_mote_g   = make_soft_mote_mat("MAT_FX_Baka_SunMoteGold",  (1.00, 0.82, 0.28), emit_strength=1.50, max_alpha=0.92)
    mat_mote_w   = make_soft_mote_mat("MAT_FX_Baka_SunMoteIvory", (1.00, 0.95, 0.76), emit_strength=1.28, max_alpha=0.86)
    mat_fill     = make_solid_mat("MAT_FX_Baka_AimWash",          (1.00, 0.90, 0.64), rough=0.8, emit_rgb=(1.00, 0.88, 0.58), emit_strength=0.32, alpha=0.07)
    mat_dust     = make_soft_dust_mat("MAT_FX_Baka_ManilaDust",   (0.85, 0.72, 0.54), max_alpha=0.34)
    mat_clod     = make_solid_mat("MAT_FX_Baka_EarthClod",        (0.28, 0.25, 0.22), rough=0.92)
    # Natural Tropical Barangay Leaves (Mango Green + Talisay Amber + Dry Terracotta) + Golden Palay Straw!
    mat_leaf_grn = make_solid_mat("MAT_FX_Baka_LeafGreen",        (0.22, 0.58, 0.14), rough=0.55, emit_rgb=(0.28, 0.66, 0.16), emit_strength=0.18)
    mat_leaf_dry = make_solid_mat("MAT_FX_Baka_LeafTalisay",      (0.86, 0.52, 0.12), rough=0.62, emit_rgb=(0.94, 0.60, 0.14), emit_strength=0.20)
    mat_leaf_ter = make_solid_mat("MAT_FX_Baka_LeafTerracotta",   (0.74, 0.30, 0.12), rough=0.65, emit_rgb=(0.82, 0.36, 0.14), emit_strength=0.16)
    mat_palay    = make_solid_mat("MAT_FX_Baka_PalayGold",        (0.96, 0.78, 0.26), rough=0.60, emit_rgb=(1.00, 0.82, 0.30), emit_strength=0.24)
    # Silky Atmospheric Mist + Warm Golden-Hour Aura Light Materials!
    mat_mist_low = make_flowing_mist_mat("MAT_FX_Baka_GroundMistLow",  (1.00, 0.80, 0.38), (0.80, 0.88, 0.96), emit_strength=0.62, max_alpha=0.34, hollow_center=True)
    mat_mist_hi  = make_flowing_mist_mat("MAT_FX_Baka_GroundMistHigh", (1.00, 0.88, 0.54), (0.84, 0.90, 0.97), emit_strength=0.52, max_alpha=0.22, hollow_center=True)
    mat_mist_lch = make_flowing_mist_mat("MAT_FX_Baka_LaunchMist",     (1.00, 0.86, 0.52), (0.86, 0.90, 0.95), emit_strength=0.58, max_alpha=0.30, hollow_center=False)
    mat_aura_in  = make_aura_veil_mat("MAT_FX_Baka_SunAuraVeilInner",  (1.00, 0.70, 0.14), (1.00, 0.94, 0.68), emit_strength=1.60, max_alpha=0.28)
    mat_aura_out = make_aura_veil_mat("MAT_FX_Baka_SunAuraVeilOuter",  (1.00, 0.80, 0.32), (0.86, 0.92, 0.98), emit_strength=1.15, max_alpha=0.22)
    mat_gnd_aur  = make_ground_aura_glow_mat("MAT_FX_Baka_GroundAuraHalo", (1.00, 0.64, 0.10), (1.00, 0.82, 0.34), emit_strength=1.45, max_alpha=0.18)
    mat_mist_wsp = make_soft_dust_mat("MAT_FX_Baka_MistWisp",          (0.92, 0.92, 0.90), max_alpha=0.26)

    me_puff  = build_soft_puff_mesh("ME_FX_Baka_DustPlume", radius=0.64)
    me_orb   = build_soft_orb_mesh("ME_FX_Baka_SunMoteOrb", radius=0.066)
    me_leaf  = build_tropical_leaf_mesh("ME_FX_Baka_TropicalLeaf", length=0.26, width=0.115)
    me_palay = build_palay_blade_mesh("ME_FX_Baka_PalayBlade", length=0.32, width=0.044)
    rng = random.Random(20322)

    # -----------------------------------------------------------------------
    # 1. STREET-CHALK CROUCHING BAKA SILHOUETTE & SWIRLING LEAF-BREEZE TAKEOFF (f1..34 @ Y=-0.42)
    # -----------------------------------------------------------------------
    mat_baka_sil = make_chalk_baka_silhouette_mat("MAT_FX_Baka_ChalkSilhouette")
    me_baka_sil  = build_chalk_baka_silhouette_mesh("ME_FX_Baka_ChalkSilhouette")
    baka_sil     = make_fx_obj(col_fx, "FX_Baka_ChalkSilhouette", me_baka_sil, mat_baka_sil)

    # Brief playful crouching chalk baka silhouette right ahead of takeoff (Y=-0.42):
    # Materializes f2..6 -> squashes springily under Jumong's palm slap f8..10 -> rebounds & poofs into chalk dust f11..16!
    BAKA_Y = -0.42
    key_tr(baka_sil,  1, (0.0, BAKA_Y, 0.0), (0, 0, 0), (0.001, 0.001, 0.001))
    key_tr(baka_sil,  3, (0.0, BAKA_Y, 0.0), (0, 0, 0), (0.88,  0.88,  0.96))
    key_tr(baka_sil,  6, (0.0, BAKA_Y, 0.0), (0, 0, 0), (1.02,  1.00,  1.00))
    key_tr(baka_sil,  8, (0.0, BAKA_Y, 0.0), (0, 0, 0), (1.10,  1.06,  0.88))  # palms make first contact!
    key_tr(baka_sil, 10, (0.0, BAKA_Y, 0.0), (0, 0, 0), (1.22,  1.14,  0.74))  # peak springboard squash!
    key_tr(baka_sil, 12, (0.0, BAKA_Y, 0.08),(0, 0, 0), (1.16,  1.14,  1.22))  # springboard pop rebound!
    key_tr(baka_sil, 15, (0.0, BAKA_Y, 0.22),(0, 0, 0), (1.30,  1.26,  1.32))  # dissolving upward into chalk!
    key_tr(baka_sil, 17, (0.0, BAKA_Y, 0.34),(0, 0, 0), (0.001, 0.001, 0.001))

    # Crisp Palm-Slap Chalk Shock Ripple + 6 Chalk-Dust Burst Puffs right off the baka's back (Z=0.52m)!
    me_palm_pop = build_smooth_ring_mesh("ME_FX_Baka_PalmPopRing", 0.18, 0.48, segs=44, z=0.0)
    palm_pop = make_fx_obj(col_fx, "FX_Baka_PalmPopRing", me_palm_pop, mat_chalk_g)
    key_tr(palm_pop,  8, (0.0, BAKA_Y, 0.50), (0, 0,  0), (0.001, 0.001, 1))
    key_tr(palm_pop, 10, (0.0, BAKA_Y, 0.52), (0, 0, 18), (1.45,  1.45,  1))
    key_tr(palm_pop, 14, (0.0, BAKA_Y, 0.62), (0, 0, 52), (2.45,  2.45,  1))
    key_tr(palm_pop, 18, (0.0, BAKA_Y, 0.72), (0, 0, 74), (0.001, 0.001, 1))

    for bp_i in range(6):
        th_b = (bp_i / 6.0) * 2.0 * math.pi + 0.35
        bpf = make_fx_obj(col_fx, f"FX_Baka_SilhouettePoof_{bp_i:02d}", me_puff, mat_mist_wsp)
        key_tr(bpf, 10, (math.cos(th_b) * 0.24, BAKA_Y + math.sin(th_b) * 0.26, 0.34), (0, 0, bp_i * 60), (0.001, 0.001, 0.001))
        key_tr(bpf, 13, (math.cos(th_b) * 0.62, BAKA_Y + math.sin(th_b) * 0.65, 0.58), (16, -12, bp_i * 60 + 28), (0.56, 0.56, 0.46))
        key_tr(bpf, 20, (math.cos(th_b) * 1.12, BAKA_Y + math.sin(th_b) * 1.15, 0.92), (38, -24, bp_i * 60 + 72), (0.001, 0.001, 0.001))

    me_pad_ring = build_smooth_ring_mesh("ME_FX_Baka_LaunchChalkRing", 0.78, 1.34, segs=56, z=0.018)
    me_pad_boom = build_smooth_ring_mesh("ME_FX_Baka_LaunchGoldRip",   0.46, 0.96, segs=48, z=0.022)
    me_emblem   = build_cow_horn_emblem_mesh("ME_FX_Baka_CowChalkGlyph", scale=0.86, z=0.020)

    pad_ring = make_fx_obj(col_fx, "FX_Baka_LaunchChalkRing", me_pad_ring, mat_chalk_w)
    pad_boom = make_fx_obj(col_fx, "FX_Baka_LaunchGoldRipple", me_pad_boom, mat_chalk_g)
    emblem   = make_fx_obj(col_fx, "FX_Baka_LaunchCowChalk", me_emblem, mat_chalk_gt)

    key_tr(pad_ring, 1,  (0, BAKA_Y, 0), (0, 0,  0), (0.001, 0.001, 1))
    key_tr(pad_ring, 6,  (0, BAKA_Y, 0), (0, 0,  6), (1.04, 1.04, 1))
    key_tr(pad_ring, 12, (0, BAKA_Y, 0), (0, 0, 22), (1.28, 1.28, 1))
    key_tr(pad_ring, 26, (0, BAKA_Y, 0), (0, 0, 48), (1.04, 1.04, 1))
    key_tr(pad_ring, 35, (0, BAKA_Y, 0), (0, 0, 60), (0.001, 0.001, 1))

    key_tr(pad_boom, 8,  (0, BAKA_Y, 0.03), (0, 0,   0), (0.001, 0.001, 1))
    key_tr(pad_boom, 12, (0, BAKA_Y, 0.20), (0, 0, -25), (1.55, 1.55, 1))
    key_tr(pad_boom, 22, (0, BAKA_Y, 0.62), (0, 0, -68), (2.35, 2.35, 1))
    key_tr(pad_boom, 29, (0, BAKA_Y, 0.80), (0, 0, -90), (0.001, 0.001, 1))

    key_tr(emblem, 1,  (0, BAKA_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(emblem, 6,  (0, BAKA_Y, 0), (0, 0, 0), (1.00, 1.00, 1))
    key_tr(emblem, 13, (0, BAKA_Y, 0), (0, 0, 0), (1.18, 1.18, 1))
    key_tr(emblem, 28, (0, BAKA_Y, 0), (0, 0, 0), (1.00, 1.00, 1))
    key_tr(emblem, 35, (0, BAKA_Y, 0), (0, 0, 0), (0.001, 0.001, 1))

    # 4 Silky Ivory-Gold Launch Breeze Curls + 8 Dust Puffs + 14 Swirling Takeoff Leaves & Palay Blades!
    me_lcurl = build_flowing_wind_curl("ME_FX_Baka_LaunchBreeze", r_bot=0.72, r_top=1.55, height=2.25, turns=0.72, width=0.34)
    for v_i in range(4):
        ang0 = v_i * 90.0
        vo = make_fx_obj(col_fx, f"FX_Baka_LaunchBreeze_{v_i}", me_lcurl, mat_breeze_w if v_i % 2 == 0 else mat_breeze_g)
        key_tr(vo, 8,  (0, 0, 0.0),      (0, 0, ang0),       (0.001, 0.001, 0.001))
        key_tr(vo, 13, (0, 0, 0.0),      (0, 0, ang0 + 62),  (1.00, 1.00, 1.05))
        key_tr(vo, 22, (0, -0.35, 0.60), (0, 0, ang0 + 155), (1.18, 1.18, 1.15))
        key_tr(vo, 29, (0, -0.55, 1.10), (0, 0, ang0 + 215), (0.001, 0.001, 0.001))

    for d_i in range(8):
        th = (d_i / 8.0) * 2.0 * math.pi + 0.2
        pf = make_fx_obj(col_fx, f"FX_Baka_LaunchDust_{d_i:02d}", me_puff, mat_dust)
        key_tr(pf, 8,  (math.cos(th) * 0.35, math.sin(th) * 0.35, 0.08), (0, 0, d_i * 45), (0.001, 0.001, 0.001))
        key_tr(pf, 13, (math.cos(th) * 0.95, math.sin(th) * 0.95, 0.28), (18, -12, d_i * 45 + 30), (0.58, 0.58, 0.45))
        key_tr(pf, 24, (math.cos(th) * 1.55, math.sin(th) * 1.55, 0.48), (40, -25, d_i * 45 + 65), (0.001, 0.001, 0.001))

    for lf_i in range(14):
        th0 = (lf_i / 14.0) * 2.0 * math.pi + rng.uniform(-0.2, 0.2)
        is_palay = (lf_i % 3 == 0)
        mat_l = mat_palay if is_palay else (mat_leaf_grn if lf_i % 3 == 1 else mat_leaf_dry)
        lf = make_fx_obj(col_fx, f"FX_Baka_TakeoffLeaf_{lf_i:02d}", me_palay if is_palay else me_leaf, mat_l)
        sc = rng.uniform(0.75, 1.30)
        z_hi = rng.uniform(1.1, 2.3)
        key_tr(lf, 8,  (math.cos(th0) * 0.4, math.sin(th0) * 0.4, 0.06), (0, 0, lf_i * 40), (0.001, 0.001, 0.001))
        key_tr(lf, 15, (math.cos(th0 + 1.1) * 1.05, math.sin(th0 + 1.1) * 1.05 - 0.3, z_hi * 0.72), (120, 85, lf_i * 40 + 110), (sc, sc, sc))
        key_tr(lf, 26, (math.cos(th0 + 2.2) * 1.65, math.sin(th0 + 2.2) * 1.65 - 0.6, z_hi), (260, 190, lf_i * 40 + 240), (sc * 0.9, sc * 0.9, sc * 0.9))
        key_tr(lf, 33, (math.cos(th0 + 2.8) * 1.95, math.sin(th0 + 2.8) * 1.95 - 0.8, z_hi * 0.65), (340, 260, lf_i * 40 + 320), (0.001, 0.001, 0.001))

    # -----------------------------------------------------------------------
    # 2. HAND-DRAWN STREET-CHALK 5.0m RADIUS AIM CIRCLE (f18..58)
    # -----------------------------------------------------------------------
    me_aim_out = build_smooth_ring_mesh("ME_FX_Baka_AimChalk5m",   CRATER_R - 0.24, CRATER_R + 0.14, segs=64, z=0.018)
    me_aim_in  = build_smooth_ring_mesh("ME_FX_Baka_AimChalkGold", 2.44, 2.80, segs=56, z=0.019)
    me_aim_fil = build_uv_disc_mesh("ME_FX_Baka_AimSunWash",       CRATER_R - 0.08, segs=48, z=0.013)
    aim_root = bpy.data.objects.new("FX_Baka_AimReticle_Root", None)
    col_fx.objects.link(aim_root)
    make_fx_obj(col_fx, "FX_Baka_AimChalk_5m",    me_aim_out, mat_chalk_w, parent=aim_root)
    make_fx_obj(col_fx, "FX_Baka_AimChalk_Gold",  me_aim_in,  mat_chalk_g, parent=aim_root)
    make_fx_obj(col_fx, "FX_Baka_AimSunWash_5m",  me_aim_fil, mat_fill, parent=aim_root)
    make_fx_obj(col_fx, "FX_Baka_AimCowChalk",    me_emblem,  mat_chalk_gt, parent=aim_root)

    key_tr(aim_root, 16, (0, -7.40, 0), (0, 0,  0), (0.001, 0.001, 1))
    key_tr(aim_root, 22, (0, -7.80, 0), (0, 0, 12), (1.00, 1.00, 1))
    key_tr(aim_root, 46, (0, SLAM_Y, 0), (0, 0, 46), (1.00, 1.00, 1))
    key_tr(aim_root, 54, (0, SLAM_Y, 0), (0, 0, 68), (1.04, 1.04, 1))
    key_tr(aim_root, 58, (0, SLAM_Y, 0), (0, 0, 80), (0.96, 0.96, 1))
    key_tr(aim_root, 60, (0, SLAM_Y, 0), (0, 0, 84), (0.001, 0.001, 1))

    # -----------------------------------------------------------------------
    # 3. SILKY SUNLIT WIND-VEIL & SWIRLING LEAF-WAKE DIVE (f46..63)
    # -----------------------------------------------------------------------
    me_tail_w = build_soft_comet_veil_mesh("ME_FX_Baka_DiveWindIvory", length=3.9, width_head=1.08, width_tail=0.22)
    me_tail_g = build_soft_comet_veil_mesh("ME_FX_Baka_DiveWindGold",  length=3.2, width_head=0.62, width_tail=0.14)
    tail_w = make_fx_obj(col_fx, "FX_Baka_DiveWindVeil_Ivory", me_tail_w, mat_breeze_w)
    tail_g = make_fx_obj(col_fx, "FX_Baka_DiveWindVeil_Gold",  me_tail_g, mat_breeze_g)

    key_tr(tail_w, 45, eval_jumong_world_pos(46) + Vector((0, 0, 0.4)), (0, 0, 0), (0.001, 0.001, 0.001))
    key_tr(tail_g, 45, eval_jumong_world_pos(46) + Vector((0, 0, 0.4)), (0, 0, 0), (0.001, 0.001, 0.001))
    for f in range(47, 63):
        p_now = eval_jumong_world_pos(min(f, 58)) + Vector((0, 0, 0.38 if f <= 58 else 0.15))
        p_prv = eval_jumong_world_pos(max(46, min(f, 58) - 1)) + Vector((0, 0, 0.38))
        vel = (p_now - p_prv)
        pitch = math.degrees(math.atan2(vel.z, max(1e-4, -vel.y)))
        if f <= 58:
            sc_l = clamp((f - 46) / 4.5, 0.25, 1.16); sc_w = 1.0
        else:
            fade = max(0.001, 1.0 - (f - 58) / 4.0)
            sc_l = fade * 0.85; sc_w = fade
        spin = (f - 46) * 26.0
        e_w = (Matrix.Rotation(math.radians(-pitch), 3, 'X') @ Matrix.Rotation(math.radians( spin), 3, 'Y')).to_euler('XYZ')
        e_g = (Matrix.Rotation(math.radians(-pitch), 3, 'X') @ Matrix.Rotation(math.radians(-spin * 1.2), 3, 'Y')).to_euler('XYZ')
        key_tr(tail_w, f, p_now, tuple(math.degrees(a) for a in e_w), (sc_w, sc_l, sc_w))
        key_tr(tail_g, f, p_now, tuple(math.degrees(a) for a in e_g), (sc_w, sc_l * 0.92, sc_w))
    key_tr(tail_w, 63, (0, SLAM_Y, 0.1), (0, 0, 0), (0.001, 0.001, 0.001))
    key_tr(tail_g, 63, (0, SLAM_Y, 0.1), (0, 0, 0), (0.001, 0.001, 0.001))

    # 3 Soft Airy Sunlit Dive Breeze Rings (clearing completely by f60 so f61 impact pops!) + 24 Swirling Dive Leaves & Sun-Motes!
    me_spd = build_smooth_ring_mesh("ME_FX_Baka_DiveAirRing", 0.34, 0.66, segs=40, z=0.0)
    for s_i, f_spawn in enumerate([48, 51, 54]):
        sr = make_fx_obj(col_fx, f"FX_Baka_DiveAirRing_{s_i}", me_spd, mat_breeze_r)
        p_s = eval_jumong_world_pos(f_spawn) + Vector((0, 0, 0.40))
        f_end = min(60, f_spawn + 6)
        f_mid = min(f_end - 1, f_spawn + 3)
        key_tr(sr, f_spawn - 1, p_s, (-56, 0, 0), (0.001, 0.001, 0.001))
        key_tr(sr, f_spawn + 1, p_s, (-56, 0, 0), (1.02, 1.02, 1.02))
        key_tr(sr, f_mid,       p_s + Vector((0, 0.38, 0.26)), (-56, 0, 0), (1.85, 1.85, 1.0))
        key_tr(sr, f_end,       p_s + Vector((0, 0.62, 0.40)), (-56, 0, 0), (0.001, 0.001, 0.001))

    for dm in range(24):
        f_s = 47 + (dm % 10)
        p_s = eval_jumong_world_pos(f_s) + Vector((rng.uniform(-0.55, 0.55), rng.uniform(-0.2, 0.5), rng.uniform(0.25, 0.90)))
        if dm % 3 != 2:
            is_p = (dm % 4 == 0)
            l_mat = mat_palay if is_p else (mat_leaf_grn if dm % 3 == 0 else mat_leaf_dry)
            obj = make_fx_obj(col_fx, f"FX_Baka_DiveLeaf_{dm:02d}", me_palay if is_p else me_leaf, l_mat)
            sc = rng.uniform(0.75, 1.15)
        else:
            obj = make_fx_obj(col_fx, f"FX_Baka_DiveMote_{dm:02d}", me_orb, mat_mote_g)
            sc = rng.uniform(0.55, 1.05)
        key_tr(obj, f_s - 1, p_s, (0, 0, dm * 30), (0.001, 0.001, 0.001))
        key_tr(obj, f_s + 2, p_s + Vector((rng.uniform(-0.30, 0.30), 0.45, 0.28)), (95, 65, dm * 30 + 90), (sc, sc, sc))
        key_tr(obj, min(63, f_s + 11), p_s + Vector((rng.uniform(-0.65, 0.65), 1.05, 0.62)), (230, 175, dm * 30 + 210), (0.001, 0.001, 0.001))

    # -----------------------------------------------------------------------
    # 4. NATURAL FRACTURED EARTH + CHALK COURT RIPPLES + SWIRLING LEAF/PALAY VORTEX (5.0m Radius!)
    # -----------------------------------------------------------------------
    # 4A. Procedural Organic Voronoi Fractured Manila Earth + Soft Warm Chalk-Gold Dust Glow!
    me_earth = build_uv_quad_plane("ME_FX_Baka_EarthChalkRift", half_size=CRATER_R * 1.12, z=0.016)
    earth_rift = make_fx_obj(col_fx, "FX_Baka_OrganicEarthChalk_5m", me_earth, mat_earth)
    key_tr(earth_rift, 58,  (0, SLAM_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(earth_rift, 61,  (0, SLAM_Y, 0), (0, 0, 0), (1.03, 1.03, 1))
    key_tr(earth_rift, 128, (0, SLAM_Y, 0), (0, 0, 0), (1.00, 1.00, 1))
    key_tr(earth_rift, 144, (0, SLAM_Y, 0), (0, 0, 0), (0.001, 0.001, 1))

    # 4B. Naturally Clustered Smooth Street Pebbles & Earth Clods
    clod_meshes = [build_smooth_pebble_mesh(f"ME_FX_Baka_EarthClod_{i}", radius=0.11, seed=401 + i * 17) for i in range(4)]
    cluster_centers = [(rng.uniform(0, 2 * math.pi), rng.uniform(1.15, 3.65)) for _ in range(5)]
    for cl_i in range(16):
        c_ang, c_rad = cluster_centers[cl_i % len(cluster_centers)]
        cx = math.cos(c_ang) * c_rad + rng.uniform(-0.55, 0.55)
        cy = SLAM_Y + math.sin(c_ang) * c_rad + rng.uniform(-0.55, 0.55)
        sc = rng.uniform(0.45, 1.15)
        cl = make_fx_obj(col_fx, f"FX_Baka_EarthClod_{cl_i:02d}", clod_meshes[cl_i % 4], mat_clod, cast_shadow=True)
        rz = rng.uniform(0, 360)
        key_tr(cl, 58,  (cx, cy, -0.06), (0, 0, rz), (0.001, 0.001, 0.001))
        key_tr(cl, 62,  (cx, cy,  0.02), (rng.uniform(-14, 14), rng.uniform(-14, 14), rz), (sc, sc, sc * 0.58))
        key_tr(cl, 128, (cx, cy,  0.015),(rng.uniform(-10, 10), rng.uniform(-10, 10), rz), (sc, sc, sc * 0.54))
        key_tr(cl, 142, (cx, cy, -0.06), (0, 0, rz), (0.001, 0.001, 0.001))

    # 4C. Powdery Barangay Street-Chalk Impact Ripples + Crisp 5.0m Chalk Court Stun Perimeter!
    me_rip_w = build_smooth_ring_mesh("ME_FX_Baka_ChalkRippleOut",  0.82, 1.04, segs=64, z=0.022)
    me_rip_g = build_smooth_ring_mesh("ME_FX_Baka_ChalkRippleGold", 0.80, 1.04, segs=56, z=0.024)
    me_perim = build_smooth_ring_mesh("ME_FX_Baka_ChalkZonePerim",  CRATER_R - 0.22, CRATER_R + 0.10, segs=64, z=0.020)

    rip_w = make_fx_obj(col_fx, "FX_Baka_ChalkRipple_Outer", me_rip_w, mat_chalk_w)
    rip_g = make_fx_obj(col_fx, "FX_Baka_ChalkRipple_Gold",  me_rip_g, mat_chalk_g)
    perim = make_fx_obj(col_fx, "FX_Baka_ChalkZonePerim_5m", me_perim, mat_chalk_w)

    key_tr(rip_w, 58, (0, SLAM_Y, 0), (0, 0,  0), (0.001, 0.001, 1))
    key_tr(rip_w, 61, (0, SLAM_Y, 0), (0, 0, 12), (3.55, 3.55, 1))
    key_tr(rip_w, 68, (0, SLAM_Y, 0), (0, 0, 28), (CRATER_R * 1.02, CRATER_R * 1.02, 1))
    key_tr(rip_w, 77, (0, SLAM_Y, 0), (0, 0, 44), (CRATER_R * 1.10, CRATER_R * 1.10, 1))
    key_tr(rip_w, 83, (0, SLAM_Y, 0), (0, 0, 52), (0.001, 0.001, 1))

    key_tr(rip_g, 58, (0, SLAM_Y, 0), (0, 0,   0), (0.001, 0.001, 1))
    key_tr(rip_g, 61, (0, SLAM_Y, 0), (0, 0, -10), (2.10, 2.10, 1))
    key_tr(rip_g, 69, (0, SLAM_Y, 0), (0, 0, -24), (3.25, 3.25, 1))
    key_tr(rip_g, 80, (0, SLAM_Y, 0), (0, 0, -38), (3.55, 3.55, 1))
    key_tr(rip_g, 87, (0, SLAM_Y, 0), (0, 0, -46), (0.001, 0.001, 1))

    key_tr(perim, 58,  (0, SLAM_Y, 0), (0, 0,  0), (0.001, 0.001, 1))
    key_tr(perim, 65,  (0, SLAM_Y, 0), (0, 0,  8), (1.00, 1.00, 1))
    key_tr(perim, 120, (0, SLAM_Y, 0), (0, 0, 42), (1.00, 1.00, 1))
    key_tr(perim, 132, (0, SLAM_Y, 0), (0, 0, 50), (0.001, 0.001, 1))

    # 4D. Whisper-Soft Sunbeam Air-Shimmer Dome + 6 Flowing Ivory-Gold Breeze Ribbons!
    me_dome = build_hemisphere_dome_mesh("ME_FX_Baka_SunbeamDome", radius=1.0)
    dome = make_fx_obj(col_fx, "FX_Baka_SunbeamAirDome_5m", me_dome, mat_dome)
    key_tr(dome, 58, (0, SLAM_Y, 0), (0, 0,  0), (0.001, 0.001, 0.001))
    key_tr(dome, 61, (0, SLAM_Y, 0), (0, 0, 10), (2.95, 2.95, 2.40))
    key_tr(dome, 69, (0, SLAM_Y, 0), (0, 0, 24), (CRATER_R * 1.04, CRATER_R * 1.04, 3.00))
    key_tr(dome, 75, (0, SLAM_Y, 0), (0, 0, 32), (CRATER_R * 1.12, CRATER_R * 1.12, 0.001))

    me_curl = build_flowing_wind_curl("ME_FX_Baka_ImpactBreezeCurl", r_bot=1.10, r_top=3.65, height=2.55, turns=0.58, width=0.40)
    for c_i in range(6):
        ang0 = c_i * 60.0 + 18.0
        cy = make_fx_obj(col_fx, f"FX_Baka_BreezeCurl_{c_i}", me_curl, mat_breeze_w if c_i % 2 == 0 else mat_breeze_g)
        key_tr(cy, 58, (0, SLAM_Y, 0.0),  (0, 0, ang0),       (0.001, 0.001, 0.001))
        key_tr(cy, 62, (0, SLAM_Y, 0.0),  (0, 0, ang0 + 46),  (1.05, 1.05, 1.08))
        key_tr(cy, 72, (0, SLAM_Y, 0.28), (0, 0, ang0 + 115), (1.35, 1.35, 1.25))
        key_tr(cy, 79, (0, SLAM_Y, 0.55), (0, 0, ang0 + 150), (0.001, 0.001, 0.001))

    # 4E. 42 SWIRLING TROPICAL BARANGAY LEAVES (Mango Green + Talisay Gold + Dry Terracotta) & GOLDEN PALAY BLADES!
    leaf_mats = [mat_palay, mat_leaf_grn, mat_leaf_dry, mat_leaf_grn, mat_leaf_ter, mat_palay]
    for li in range(42):
        th0 = (li / 42.0) * 2.0 * math.pi + rng.uniform(-0.18, 0.18)
        r0 = rng.uniform(1.10, 2.55)
        r_mid = rng.uniform(2.75, 4.85)
        r_end = r_mid + rng.uniform(0.40, 1.05)
        z_peak = rng.uniform(0.95, 2.75)
        sc = rng.uniform(0.72, 1.18)
        mat_l = leaf_mats[li % len(leaf_mats)]
        me_l = me_palay if mat_l == mat_palay else me_leaf
        lf = make_fx_obj(col_fx, f"FX_Baka_SwirlLeaf_{li:02d}", me_l, mat_l)
        rot0 = (rng.uniform(0, 360), rng.uniform(0, 360), rng.uniform(0, 360))
        f_st = 59 + (li % 8)
        key_tr(lf, f_st - 1, (math.cos(th0) * r0, SLAM_Y + math.sin(th0) * r0, 0.06), rot0, (0.001, 0.001, 0.001))
        key_tr(lf, f_st + 7, (math.cos(th0 + 0.85) * r_mid, SLAM_Y + math.sin(th0 + 0.85) * r_mid, z_peak * 0.85), (rot0[0] + 155, rot0[1] + 110, rot0[2] + 140), (sc, sc, sc))
        key_tr(lf, f_st + 24, (math.cos(th0 + 1.85) * r_end, SLAM_Y + math.sin(th0 + 1.85) * r_end, z_peak), (rot0[0] + 340, rot0[1] + 250, rot0[2] + 320), (sc, sc, sc))
        # Flutter gently back down toward the street like real leaves!
        key_tr(lf, min(END_FRAME - 4, f_st + 52), (math.cos(th0 + 2.55) * (r_end + 0.35), SLAM_Y + math.sin(th0 + 2.55) * (r_end + 0.35), rng.uniform(0.18, 0.65)), (rot0[0] + 520, rot0[1] + 390, rot0[2] + 490), (sc * 0.85, sc * 0.85, sc * 0.85))
        key_tr(lf, min(END_FRAME, f_st + 64), (math.cos(th0 + 2.85) * (r_end + 0.45), SLAM_Y + math.sin(th0 + 2.85) * (r_end + 0.45), 0.05), (rot0[0] + 590, rot0[1] + 440, rot0[2] + 560), (0.001, 0.001, 0.001))

    # 4F. 28 Warm Golden Sun-Dust / Alitaptap Pollen Motes drifting lazily upward from the cracked earth!
    for mi in range(28):
        th = rng.uniform(0.0, 2.0 * math.pi)
        rad = rng.uniform(0.45, 4.40)
        mx, my = math.cos(th) * rad, SLAM_Y + math.sin(th) * rad
        f_st = 59 + (mi % 16) * 2
        z_top = rng.uniform(1.05, 2.45)
        dx, dy = rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45)
        sc = rng.uniform(0.50, 1.25)
        mote = make_fx_obj(col_fx, f"FX_Baka_SunMote_{mi:02d}", me_orb, mat_mote_g if mi % 2 == 0 else mat_mote_w)
        key_tr(mote, f_st - 1, (mx, my, 0.03), (0, 0, 0), (0.001, 0.001, 0.001))
        key_tr(mote, f_st + 5, (mx + dx * 0.3, my + dy * 0.3, 0.38), (0, 0, 0), (sc, sc, sc))
        key_tr(mote, min(END_FRAME - 4, f_st + 28), (mx + dx, my + dy, z_top), (0, 0, 0), (sc * 0.78, sc * 0.78, sc * 0.78))
        key_tr(mote, min(END_FRAME, f_st + 38), (mx + dx * 1.25, my + dy * 1.25, z_top + 0.32), (0, 0, 0), (0.001, 0.001, 0.001))

    # 4G. 28 Wispy Radial Sunlit Manila Dust Clouds (outer rim so Jumong stays hero-clear!) + 22 Smooth Street Pebbles!
    for idx in range(28):
        th = (idx / 28.0) * 2.0 * math.pi + rng.uniform(-0.14, 0.14)
        r0 = rng.uniform(1.65, 2.55); r1 = rng.uniform(4.15, 5.75)
        zh = rng.uniform(0.45, 1.20); sc = rng.uniform(0.80, 1.32)
        pf = make_fx_obj(col_fx, f"FX_Baka_SunlitDust_{idx:02d}", me_puff, mat_dust)
        key_tr(pf, 58, (math.cos(th) * r0, SLAM_Y + math.sin(th) * r0, 0.12), (0, 0, idx * 29), (0.001, 0.001, 0.001))
        key_tr(pf, 63, (math.cos(th) * lerp(r0, r1, 0.55), SLAM_Y + math.sin(th) * lerp(r0, r1, 0.55), zh * 0.65), (24, -18, idx * 29 + 35), (sc, sc, sc * 0.78))
        key_tr(pf, 77, (math.cos(th) * r1, SLAM_Y + math.sin(th) * r1, zh), (56, -40, idx * 29 + 85), (sc * 1.25, sc * 1.25, sc * 0.85))
        key_tr(pf, 90, (math.cos(th) * (r1 + 0.45), SLAM_Y + math.sin(th) * (r1 + 0.45), zh * 1.08), (82, -60, idx * 29 + 130), (0.001, 0.001, 0.001))

    # -----------------------------------------------------------------------
    # 4H. SILKY ATMOSPHERIC GROUND MIST + WARM GOLDEN AURA LIGHTS & VEILS!
    # -----------------------------------------------------------------------
    # Launch Mist Blanket (Y=0.0)
    me_mist_lch = build_mist_saucer_mesh("ME_FX_Baka_LaunchMist", radius=2.35, rings=8, segs=36, wave_amp=0.10, seed=3)
    lch_mist = make_fx_obj(col_fx, "FX_Baka_LaunchMist", me_mist_lch, mat_mist_lch)
    key_tr(lch_mist, 7,  (0, 0, 0.08), (0, 0,   0), (0.001, 0.001, 0.001))
    key_tr(lch_mist, 13, (0, 0, 0.16), (0, 0,  22), (1.05, 1.05, 1.00))
    key_tr(lch_mist, 25, (0, 0, 0.28), (0, 0,  58), (1.32, 1.32, 1.15))
    key_tr(lch_mist, 34, (0, 0, 0.36), (0, 0,  78), (0.001, 0.001, 0.001))

    # 2 Counter-Swirling Low-Hugging Ground Mist Sheets (center-clear so Jumong & dark fissures stay sharp!)
    for m_i, (rad_m, z0, z1, rot0, rot1, f_out, m_mat, sd) in enumerate([
        (6.10, 0.10, 0.24,   0.0,  36.0, 140, mat_mist_low, 11),
        (5.65, 0.28, 0.54,  52.0,  16.0, 132, mat_mist_hi,  23),
    ]):
        me_ms = build_mist_saucer_mesh(f"ME_FX_Baka_GroundMist_{m_i}", radius=rad_m, rings=10, segs=44, wave_amp=0.14, seed=sd)
        ms = make_fx_obj(col_fx, f"FX_Baka_GroundMist_{m_i}", me_ms, m_mat)
        key_tr(ms, 58,    (0, SLAM_Y, z0),         (0, 0, rot0), (0.001, 0.001, 0.001))
        key_tr(ms, 62,    (0, SLAM_Y, z0 + 0.03),  (0, 0, lerp(rot0, rot1, 0.18)), (0.92, 0.92, 1.0))
        key_tr(ms, 76,    (0, SLAM_Y, lerp(z0, z1, 0.55)), (0, 0, lerp(rot0, rot1, 0.48)), (1.06, 1.06, 1.08))
        key_tr(ms, 114,   (0, SLAM_Y, z1),         (0, 0, lerp(rot0, rot1, 0.85)), (1.12, 1.12, 1.12))
        key_tr(ms, f_out, (0, SLAM_Y, z1 + 0.14),  (0, 0, rot1), (0.001, 0.001, 0.001))

    # Warm Golden Floor Aura Halo tucked directly beneath the dark cracked earth (z=0.013 -> zero crack washout!)
    me_gnd_aur = build_uv_disc_mesh("ME_FX_Baka_GroundAuraHalo", radius=CRATER_R * 0.96, segs=48, z=0.013)
    gnd_aur = make_fx_obj(col_fx, "FX_Baka_GroundAuraHalo", me_gnd_aur, mat_gnd_aur)
    key_tr(gnd_aur, 58,  (0, SLAM_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(gnd_aur, 62,  (0, SLAM_Y, 0), (0, 0, 0), (1.08, 1.08, 1))
    key_tr(gnd_aur, 96,  (0, SLAM_Y, 0), (0, 0, 0), (1.00, 1.00, 1))
    key_tr(gnd_aur, 134, (0, SLAM_Y, 0), (0, 0, 0), (0.001, 0.001, 1))

    # 14 Soft Floating Perimeter Mist Wisps drifting lazily off the outer 2.6-5.5m court rim!
    for mw_i in range(14):
        th = (mw_i / 14.0) * 2.0 * math.pi + 0.22
        r_s = rng.uniform(2.7, 4.5); r_e = r_s + rng.uniform(0.9, 1.8)
        sc_w = rng.uniform(1.45, 2.25)
        mw = make_fx_obj(col_fx, f"FX_Baka_MistWisp_{mw_i:02d}", me_puff, mat_mist_wsp)
        key_tr(mw, 59,  (math.cos(th) * r_s, SLAM_Y + math.sin(th) * r_s, 0.16), (0, 0, mw_i * 26), (0.001, 0.001, 0.001))
        key_tr(mw, 68,  (math.cos(th + 0.24) * lerp(r_s, r_e, 0.45), SLAM_Y + math.sin(th + 0.24) * lerp(r_s, r_e, 0.45), 0.32), (10, -8, mw_i * 26 + 24), (sc_w, sc_w, sc_w * 0.34))
        key_tr(mw, 108, (math.cos(th + 0.65) * r_e, SLAM_Y + math.sin(th + 0.65) * r_e, 0.68), (18, -14, mw_i * 26 + 58), (sc_w * 1.28, sc_w * 1.28, sc_w * 0.42))
        key_tr(mw, 134, (math.cos(th + 0.82) * (r_e + 0.4), SLAM_Y + math.sin(th + 0.82) * (r_e + 0.4), 0.98), (22, -18, mw_i * 26 + 76), (0.001, 0.001, 0.001))

    # 2 Feathered Golden-Hour Aura Sunbeam Veils (ZERO straight cone edges, ZERO flat top cutoff!)
    me_aur_in  = build_aura_curtain_mesh("ME_FX_Baka_SunAuraVeil_In",  r_bot=2.10, r_top=2.85, height=3.80)
    me_aur_out = build_aura_curtain_mesh("ME_FX_Baka_SunAuraVeil_Out", r_bot=4.35, r_top=5.05, height=3.20)
    aur_in  = make_fx_obj(col_fx, "FX_Baka_SunAuraVeil_Inner", me_aur_in,  mat_aura_in)
    aur_out = make_fx_obj(col_fx, "FX_Baka_SunAuraVeil_Outer", me_aur_out, mat_aura_out)

    key_tr(aur_in,  58,  (0, SLAM_Y, 0.0), (0, 0,   0), (0.001, 0.001, 0.001))
    key_tr(aur_in,  62,  (0, SLAM_Y, 0.0), (0, 0,  18), (0.95, 0.95, 1.05))
    key_tr(aur_in,  78,  (0, SLAM_Y, 0.0), (0, 0,  55), (1.10, 1.10, 1.14))
    key_tr(aur_in,  106, (0, SLAM_Y, 0.0), (0, 0, 108), (1.14, 1.14, 0.90))
    key_tr(aur_in,  124, (0, SLAM_Y, 0.0), (0, 0, 132), (0.001, 0.001, 0.001))

    key_tr(aur_out, 59,  (0, SLAM_Y, 0.0), (0, 0,   0), (0.001, 0.001, 0.001))
    key_tr(aur_out, 64,  (0, SLAM_Y, 0.0), (0, 0, -14), (0.98, 0.98, 1.00))
    key_tr(aur_out, 86,  (0, SLAM_Y, 0.0), (0, 0, -48), (1.04, 1.04, 1.10))
    key_tr(aur_out, 118, (0, SLAM_Y, 0.0), (0, 0, -90), (1.06, 1.06, 0.85))
    key_tr(aur_out, 134, (0, SLAM_Y, 0.0), (0, 0, -110),(0.001, 0.001, 0.001))

    # 2 Silky Golden Aura Ribbons + 4 Orbiting Sun-Motes circling Jumong in mid-air (keeps his silhouette 100% crisp — zero orb fog!)
    me_j_aur = build_flowing_wind_curl("ME_FX_Baka_JumongAuraWisp", r_bot=0.46, r_top=0.68, height=0.88, turns=0.85, width=0.14)
    j_aur_root = bpy.data.objects.new("FX_Baka_JumongAirAura_Root", None)
    col_fx.objects.link(j_aur_root)
    ja0 = make_fx_obj(col_fx, "FX_Baka_JumongAuraWisp_0", me_j_aur, mat_breeze_g, parent=j_aur_root)
    ja1 = make_fx_obj(col_fx, "FX_Baka_JumongAuraWisp_1", me_j_aur, mat_breeze_w, parent=j_aur_root)
    ja1.rotation_euler = Euler((0.0, 0.0, math.pi), 'XYZ')
    j_motes = [make_fx_obj(col_fx, f"FX_Baka_JumongAuraMote_{i}", me_orb, mat_mote_g if i % 2 == 0 else mat_mote_w, parent=j_aur_root) for i in range(4)]

    key_tr(j_aur_root, 10, eval_jumong_world_pos(10) + Vector((0, 0, 0.12)), (0, 0, 0), (0.001, 0.001, 0.001))
    for f in range(12, 62, 2):
        jp = eval_jumong_world_pos(min(f, 58)) + Vector((0, 0, 0.14))
        if f < 18:
            sc_a = smoothstep((f - 10) / 8.0) * 0.95
        elif f <= 46:
            sc_a = 0.95 + 0.08 * math.sin((f - 18) * 0.45)
        elif f <= 58:
            sc_a = 1.08
        else:
            sc_a = max(0.001, (1.0 - (f - 58) / 3.0))
        key_tr(j_aur_root, f, jp, (0, 0, (f - 10) * 24.0), (sc_a, sc_a, sc_a))
        for i_m, jm in enumerate(j_motes):
            ang = math.radians((f - 10) * 22.0 + i_m * 90.0)
            key_tr(jm, f, (math.cos(ang) * 0.62, math.sin(ang) * 0.62, 0.25 + 0.42 * (i_m / 3.0) + 0.10 * math.sin(ang * 2.0)), (0, 0, 0), (0.72, 0.72, 0.72))
    key_tr(j_aur_root, 62, (0, SLAM_Y, 0.12), (0, 0, 0), (0.001, 0.001, 0.001))

    # Dynamic Real EEVEE Golden-Amber Aura Lights (rich warm magical glow without ever washing out the asphalt!)
    lgt_lch_o, lgt_lch = make_anim_point_light(col_fx, "LGT_FX_Baka_LaunchAura",    (1.00, 0.72, 0.18), radius=0.95)
    lgt_jmg_o, lgt_jmg = make_anim_point_light(col_fx, "LGT_FX_Baka_JumongAirAura", (1.00, 0.76, 0.22), radius=0.85)
    lgt_cor_o, lgt_cor = make_anim_point_light(col_fx, "LGT_FX_Baka_SlamCoreAura",  (1.00, 0.58, 0.08), radius=1.95)
    lgt_rim_o, lgt_rim = make_anim_point_light(col_fx, "LGT_FX_Baka_SlamMistGlow",  (1.00, 0.76, 0.28), radius=3.60)

    key_light(lgt_lch_o, lgt_lch,  6, (0,  0.0, 0.85),   0.0)
    key_light(lgt_lch_o, lgt_lch, 11, (0, -0.2, 1.05), 300.0)
    key_light(lgt_lch_o, lgt_lch, 20, (0, -0.4, 1.35), 150.0)
    key_light(lgt_lch_o, lgt_lch, 30, (0, -0.5, 1.50),   0.0)

    key_light(lgt_jmg_o, lgt_jmg, 10, (0, 0.0, 0.8), 0.0)
    for f in range(12, 62, 2):
        jp = eval_jumong_world_pos(min(f, 58)) + Vector((0, 0, 0.60))
        if f < 20:
            en = lerp(0.0, 200.0, (f - 10) / 10.0)
        elif f <= 46:
            en = 195.0 + 35.0 * math.sin((f - 20) * 0.4)
        elif f <= 58:
            en = lerp(220.0, 520.0, (f - 46) / 12.0)
        else:
            en = max(0.0, lerp(440.0, 0.0, (f - 58) / 4.0))
        key_light(lgt_jmg_o, lgt_jmg, f, jp, en)
    key_light(lgt_jmg_o, lgt_jmg, 63, (0, SLAM_Y, 0.6), 0.0)

    key_light(lgt_cor_o, lgt_cor,  58, (0, SLAM_Y, 0.90),   0.0)
    key_light(lgt_cor_o, lgt_cor,  61, (0, SLAM_Y, 1.15), 760.0)
    key_light(lgt_cor_o, lgt_cor,  70, (0, SLAM_Y, 1.05), 460.0)
    key_light(lgt_cor_o, lgt_cor, 104, (0, SLAM_Y, 0.95), 310.0)
    key_light(lgt_cor_o, lgt_cor, 138, (0, SLAM_Y, 0.80),   0.0)

    key_light(lgt_rim_o, lgt_rim,  58, (0, SLAM_Y, 2.35),   0.0)
    key_light(lgt_rim_o, lgt_rim,  62, (0, SLAM_Y, 2.55), 440.0)
    key_light(lgt_rim_o, lgt_rim,  82, (0, SLAM_Y, 2.65), 280.0)
    key_light(lgt_rim_o, lgt_rim, 120, (0, SLAM_Y, 2.50), 130.0)
    key_light(lgt_rim_o, lgt_rim, 140, (0, SLAM_Y, 2.40),   0.0)

    peb_meshes = [build_smooth_pebble_mesh(f"ME_FX_Baka_SmoothPebble_{i}", radius=0.056, seed=91 + i * 13) for i in range(3)]
    for g in range(22):
        th = (g / 22.0) * 2.0 * math.pi + rng.uniform(-0.18, 0.18)
        r_start = rng.uniform(0.6, 2.2); r_end = rng.uniform(2.8, 5.4)
        z_peak = rng.uniform(0.95, 2.20); sc = rng.uniform(0.60, 1.15)
        gr = make_fx_obj(col_fx, f"FX_Baka_StreetPebble_{g:02d}", peb_meshes[g % 3], mat_clod, cast_shadow=True)
        rot0 = (rng.uniform(0, 360), rng.uniform(0, 360), rng.uniform(0, 360))
        key_tr(gr, 58, (math.cos(th) * r_start, SLAM_Y + math.sin(th) * r_start, 0.05), rot0, (0.001, 0.001, 0.001))
        key_tr(gr, 64, (math.cos(th) * lerp(r_start, r_end, 0.45), SLAM_Y + math.sin(th) * lerp(r_start, r_end, 0.45), z_peak), (rot0[0] + 190, rot0[1] + 140, rot0[2]), (sc, sc, sc))
        key_tr(gr, 74, (math.cos(th) * r_end, SLAM_Y + math.sin(th) * r_end, 0.04), (rot0[0] + 410, rot0[1] + 310, rot0[2]), (sc, sc, sc))
        key_tr(gr, 84, (math.cos(th) * (r_end + 0.28), SLAM_Y + math.sin(th) * (r_end + 0.28), 0.03), (rot0[0] + 470, rot0[1] + 360, rot0[2]), (0.001, 0.001, 0.001))

    # -----------------------------------------------------------------------
    # 5. WARM CHALK-GOLD STUN HALOS & GLOWING ALITAPTAP ORBS ON JOPAY & KARDING!
    # -----------------------------------------------------------------------
    me_halo_g = build_smooth_ring_mesh("ME_FX_Shared_StunHaloGold",  0.15, 0.23, segs=36, z=0.0)
    me_halo_w = build_smooth_ring_mesh("ME_FX_Shared_StunHaloChalk", 0.10, 0.17, segs=32, z=0.0)
    me_tpop   = build_smooth_ring_mesh("ME_FX_Shared_StunPopChalk",  0.28, 0.64, segs=40, z=0.025)
    me_dorb   = build_soft_orb_mesh("ME_FX_Shared_DizzyMote", radius=0.044)

    for label, arm_name, start_f in [("Jopay", "C04_Jopay_Armature", 59), ("Karding", "C08_Karding_Armature", 61)]:
        t_arm = bpy.data.objects.get(arm_name)
        if t_arm is None:
            continue
        bpy.context.scene.frame_set(start_f); bpy.context.view_layer.update()
        t_pos = t_arm.location.copy()
        tpop = make_fx_obj(col_stun, f"FX_Shared_StunPopChalk_{label}", me_tpop, mat_chalk_g)
        key_tr(tpop, start_f - 1, (t_pos.x, t_pos.y, 0.02), (0, 0,  0), (0.001, 0.001, 1))
        key_tr(tpop, start_f + 2, (t_pos.x, t_pos.y, 0.02), (0, 0, 22), (1.35, 1.35, 1))
        key_tr(tpop, start_f + 9, (t_pos.x, t_pos.y, 0.02), (0, 0, 62), (2.25, 2.25, 1))
        key_tr(tpop, start_f + 13,(t_pos.x, t_pos.y, 0.02), (0, 0, 82), (0.001, 0.001, 1))

        hroot = bpy.data.objects.new(f"FX_Shared_StunHalo_Root_{label}", None)
        hroot.empty_display_type = 'PLAIN_AXES'; hroot.empty_display_size = 0.15
        col_stun.objects.link(hroot)
        halo_g = make_fx_obj(col_stun, f"FX_StunHalo_RingGold_{label}",  me_halo_g, mat_chalk_g, parent=hroot)
        halo_w = make_fx_obj(col_stun, f"FX_StunHalo_RingChalk_{label}", me_halo_w, mat_chalk_w, parent=hroot)
        orbs   = [make_fx_obj(col_stun, f"FX_StunHalo_Orb{i}_{label}",   me_dorb, mat_mote_g if i % 2 == 0 else mat_mote_w, parent=hroot) for i in range(4)]

        end_stun = start_f + 63
        for f in range(1, END_FRAME + 1):
            if f != 1 and (f < start_f - 1 or f > end_stun + 4):
                continue
            if f == 1 or (start_f - 1 <= f <= end_stun + 4 and (f - start_f) % 2 == 0) or f in (start_f - 1, start_f, start_f + 1, end_stun, end_stun + 3):
                bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
                head_w = t_arm.matrix_world @ t_arm.pose.bones["head"].head + Vector((0.0, 0.0, 0.28))
                if f < start_f or f > end_stun + 2:
                    sc = 0.001
                elif f <= start_f + 3:
                    sc = smoothstep((f - start_f) / 3.0)
                elif f >= end_stun - 2:
                    sc = max(0.001, 1.0 - (f - (end_stun - 2)) / 4.0)
                else:
                    sc = 1.0
                key_tr(hroot, f, head_w, (0, 0, 0), (sc, sc, sc))
                spin = (f - start_f) * 16.0
                key_tr(halo_g, f, (0, 0, 0.0), (14, 0,  spin), (1, 1, 1))
                key_tr(halo_w, f, (0, 0, 0.03), (-14, 0, -spin * 1.3), (1, 1, 1))
                for s_i, ob in enumerate(orbs):
                    ang = math.radians(spin * 1.2 + s_i * 90.0)
                    sc_o = 0.85 + 0.25 * math.sin(ang * 2.0)
                    key_tr(ob, f, Vector((math.cos(ang) * 0.20, math.sin(ang) * 0.20, 0.035 * math.sin(ang * 2.0))), (0, 0, 0), (sc_o, sc_o, sc_o))


def build_stage_and_camera():
    col = clear_collection("COL_Stage_LuksongBaka")
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=18.0)
    me_gnd = bpy.data.meshes.new("ME_Stage_BakaStreet"); bm.to_mesh(me_gnd); bm.free()
    gnd = bpy.data.objects.new("BG_Barangay_Baka_Street", me_gnd)
    gnd.location = Vector((0.0, -7.5, 0.0))
    gnd.data.materials.append(make_solid_mat("MAT_Stage_BakaStreet", (0.34, 0.32, 0.30), rough=0.86))
    col.objects.link(gnd)

    mat_line = make_solid_mat("MAT_Stage_StreetLine", (0.88, 0.85, 0.78), rough=0.90, emit_strength=0.08, alpha=0.70)
    for lname, lloc, ldim in [
        ("Lane_Edge_L",   ( 5.4, -7.5, 0.005), (0.10, 24.0, 0.002)),
        ("Lane_Edge_R",   (-5.4, -7.5, 0.005), (0.10, 24.0, 0.002)),
        ("Dist_Mark_0m",  ( 0.0,  0.0, 0.005), (2.2,  0.06, 0.002)),
        ("Dist_Mark_15m", ( 0.0,-15.0, 0.005), (2.6,  0.06, 0.002)),
    ]:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(ldim), verts=bm.verts)
        me = bpy.data.meshes.new(f"ME_{lname}"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(lname, me); o.location = Vector(lloc); o.data.materials.append(mat_line)
        if hasattr(o, "visible_shadow"): o.visible_shadow = False
        col.objects.link(o)

    def add_light(name, ltype, loc, rot_deg, color, energy, size=2.0):
        ld = bpy.data.lights.new(name, type=ltype); ld.color = color; ld.energy = energy
        if ltype == 'AREA': ld.size = size
        elif ltype == 'SUN': ld.angle = math.radians(2.5)
        lo = bpy.data.objects.new(name, ld); lo.location = Vector(loc)
        lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ'); col.objects.link(lo)

    add_light("LGT_Key_ManilaSun",  'SUN',  ( 8.0, -8.0, 12.0), (46, 12, 34),  (1.00, 0.88, 0.68), 3.3)
    add_light("LGT_Fill_SkyBounce", 'AREA', (-7.0, -8.0,  6.5), (58,  0, -56), (0.68, 0.82, 0.98), 165.0, size=6.0)
    add_light("LGT_Rim_WarmSun",    'AREA', ( 4.5, -2.0,  5.0), (62,  0, 148), (1.00, 0.82, 0.52), 145.0, size=5.0)

    world = bpy.context.scene.world or bpy.data.worlds.new("World_Barangay_Baka")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.24, 0.30, 0.40, 1.0)
        bg.inputs["Strength"].default_value = 0.54

    cam_data = bpy.data.cameras.new("CAM_LuksongBaka_Showcase")
    cam_data.lens = 30.0
    cam_obj = bpy.data.objects.new("CAM_LuksongBaka_Showcase", cam_data)
    col.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    tgt = bpy.data.objects.new("EMPTY_CamTarget_Baka", None)
    col.objects.link(tgt)
    tr = cam_obj.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'

    for f, tpos, cpos in [
        (  1, ( 0.0,  -0.10, 0.58), ( 2.55, -2.05, 1.38)),
        ( 13, ( 0.0,  -1.00, 2.35), ( 4.85, -1.15, 2.85)),
        ( 26, ( 0.0,  -6.20, 2.40), ( 6.95,  0.40, 5.45)),
        ( 46, ( 0.0,  -8.40, 2.10), ( 7.45, -1.80, 5.30)),
        ( 58, ( 0.0, -11.90, 0.90), ( 7.20, -4.60, 4.10)),
        ( 59, ( 0.14,-12.50, 0.65), ( 7.10, -4.75, 3.85)),
        ( 61, (-0.12,-12.50, 0.92), ( 7.35, -4.55, 4.18)),
        ( 63, ( 0.0, -12.50, 0.78), ( 7.20, -4.65, 3.95)),
        ( 86, ( 0.0, -12.30, 0.70), ( 5.85, -5.20, 3.15)),
        (144, ( 0.0, -12.30, 0.70), ( 5.35, -5.50, 2.90)),
    ]:
        tgt.location = Vector(tpos); tgt.keyframe_insert("location", frame=f)
        cam_obj.location = Vector(cpos); cam_obj.keyframe_insert("location", frame=f)

    bpy.context.scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(bpy.context.scene.view_settings, "view_transform"):
        bpy.context.scene.view_settings.view_transform = 'AgX'


def run():
    build_vfx()
    build_stage_and_camera()

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = END_FRAME
    bpy.context.scene.frame_set(67)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'MATERIAL'
                    space.overlay.show_bones = False
                    space.region_3d.view_perspective = 'CAMERA'

    bpy.ops.wm.save_mainfile()
    print("[STREET-CHALK + LEAVES/PALAY BREEZE VFX] Built Powdery Chalk Rings, Warm Earth Rifts, 36 Swirling Leaves/Palay & Golden Sun-Motes!")
    return {"end_frame": END_FRAME, "crater_radius_m": CRATER_R}


if __name__ == "__main__":
    run()
