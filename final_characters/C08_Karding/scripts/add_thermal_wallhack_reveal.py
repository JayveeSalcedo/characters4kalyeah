"""
Add True Thermal See-Through-Wall Reveal Pass to C08_Karding_Skill1_Salagubang.blend (Blender 5.3).

Features:
1. Skinned thermal overlay shell (`C02_Jumong_ThermalOverlay`) bound 1:1 to `C02_Jumong_Armature`
   with Pixar x Overwatch Thermal Heat-Vision shader (infrared crimson-coral -> vibrant tangerine ->
   blazing sunlit gold Fresnel rim + animated horizontal infrared scanlines pulsing on all 3 sonar
   beats: F199, F217, F235!).
2. True See-Through-Wall rendering in BOTH:
   - Final EEVEE Render: Dedicated `VL_ThermalReveal` View Layer + Blender 5.3 `CompositorNodeTree`
     (`NodeGroupOutput`, `CompositorNodeGlare` Fog Glow thermal bloom, `CompositorNodeAlphaOver`)
     rendering Jumong's glowing thermal silhouette & Salagubang Wing Crest directly THROUGH the solid
     concrete Barangay Corner Wall while keeping the sunny sky intact via Environment pass!
   - Live 3D Viewport: `show_in_front = True` on thermal silhouette + Tag Crest so the user sees
     the thermal wall-reveal LIVE at 60 FPS while scrubbing/orbiting in Blender!
3. Dedicated `CAM_Thermal_ThroughWall` camera behind Karding's shoulder looking straight through the
   solid Barangay Corner Wall, rendering Before (F175, 100% occluded) vs After (F202 & F222, blazing
   thermal reveal through wall!) plus `CAM_Showcase_Hero` verification.
"""

import math
import os
import bpy
from mathutils import Vector

OUT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_salagubang_thermal"


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def build_thermal_material():
    """
    Pixar x Overwatch Warm Infrared Thermal Heat Shader (AgX calibrated):
    - Core heat body: deep glowing crimson-red -> hot tangerine-orange -> blazing golden-yellow Fresnel silhouette rim!
    - Crisp animated horizontal thermal scanlines sweeping upward across Jumong's silhouette.
    - Translucent center (~0.66) + luminous rim (~0.96) so wall texture ghosts subtly through thermal heat!
    """
    old = bpy.data.materials.get("MAT_FX_V2_ThermalHeat")
    if old:
        bpy.data.materials.remove(old, do_unlink=True)

    mat = bpy.data.materials.new("MAT_FX_V2_ThermalHeat")
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    # 1. LayerWeight Facing drives hot-core -> blazing-yellow Fresnel rim!
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42

    # 2. Object Z drives subtle head/chest hottest zone vs cooler ankles + animated infrared scanlines!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Horizontal infrared scanlines along Z
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 22.0
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    # Combine Facing + subtle scanline ripple into Thermal Heat Color Ramp!
    scan_scale = nt.nodes.new("ShaderNodeMath")
    scan_scale.operation = "MULTIPLY"
    scan_scale.inputs[1].default_value = 0.16
    nt.links.new(wave.outputs["Fac"], scan_scale.inputs[0])

    heat_fac = nt.nodes.new("ShaderNodeMath")
    heat_fac.operation = "ADD"
    nt.links.new(lw.outputs["Facing"], heat_fac.inputs[0])
    nt.links.new(scan_scale.outputs["Value"], heat_fac.inputs[1])

    # Fiery AgX-calibrated Thermal Heat-Vision Ramp (deep infrared red -> vivid thermal orange -> blazing golden rim!)
    cr_heat = nt.nodes.new("ShaderNodeValToRGB")
    cr_heat.color_ramp.elements[0].position = 0.08
    cr_heat.color_ramp.elements[0].color = (0.68, 0.01, 0.04, 1.0)    # deep infrared crimson core shadow
    e1 = cr_heat.color_ramp.elements.new(0.38)
    e1.color = (1.0, 0.14, 0.005, 1.0)                                 # intense fiery thermal red-orange
    e2 = cr_heat.color_ramp.elements.new(0.70)
    e2.color = (1.0, 0.48, 0.005, 1.0)                                 # vibrant glowing amber-orange torso
    cr_heat.color_ramp.elements[3].position = 0.92
    cr_heat.color_ramp.elements[3].color = (1.0, 0.88, 0.08, 1.0)     # blazing thermal yellow-gold Fresnel silhouette edge!
    nt.links.new(heat_fac.outputs["Value"], cr_heat.inputs["Fac"])

    nt.links.new(cr_heat.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(cr_heat.outputs["Color"], bsdf.inputs["Emission Color"])

    # Alpha: semi-translucent inside (0.58) -> crisp bright rim (0.95) + scanline bands!
    cr_alpha = nt.nodes.new("ShaderNodeValToRGB")
    cr_alpha.color_ramp.elements[0].position = 0.0
    cr_alpha.color_ramp.elements[0].color = (0.56, 0.56, 0.56, 1.0)
    cr_alpha.color_ramp.elements[1].position = 0.85
    cr_alpha.color_ramp.elements[1].color = (0.96, 0.96, 0.96, 1.0)
    nt.links.new(heat_fac.outputs["Value"], cr_alpha.inputs["Fac"])

    # Master visibility multiplier node (`ThermalMasterAlpha`) keyframed to 0.0 before F198 & pulsing on sonar beats!
    val_alpha = nt.nodes.new("ShaderNodeValue")
    val_alpha.name = "ThermalMasterAlpha"
    val_alpha.outputs[0].default_value = 1.0

    mul_alpha = nt.nodes.new("ShaderNodeMath")
    mul_alpha.operation = "MULTIPLY"
    nt.links.new(cr_alpha.outputs["Color"], mul_alpha.inputs[0])
    nt.links.new(val_alpha.outputs[0], mul_alpha.inputs[1])
    nt.links.new(mul_alpha.outputs["Value"], bsdf.inputs["Alpha"])

    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Strength"].default_value = 2.4
    return mat, bsdf, val_alpha, wave


def setup_compositor_thermal_pass(scene, vl_main, vl_thermal):
    """
    Build Blender 5.3 native CompositorNodeTree compositing:
    1. ViewLayer Environment (sunny sky) + ViewLayer Image (solid scene & wall),
    2. VL_ThermalReveal (unoccluded glowing thermal Jumong + Salagubang Wing Crest) -> Soft Fog Glow Bloom,
    3. AlphaOver (Factor 0.84) cleanly on top of the solid wall -> true See-Through-Wall Thermal Reveal!
    """
    scene.render.film_transparent = True
    vl_main.use_pass_environment = True
    vl_thermal.use_pass_environment = False

    # Remove old compositor node group if re-running
    old_ng = bpy.data.node_groups.get("COMP_Salagubang_ThermalReveal")
    if old_ng:
        bpy.data.node_groups.remove(old_ng, do_unlink=True)

    ng = bpy.data.node_groups.new("COMP_Salagubang_ThermalReveal", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng

    rl_main = ng.nodes.new("CompositorNodeRLayers")
    rl_main.scene = scene
    rl_main.layer = vl_main.name
    rl_main.location = (-520, 180)

    rl_therm = ng.nodes.new("CompositorNodeRLayers")
    rl_therm.scene = scene
    rl_therm.layer = vl_thermal.name
    rl_therm.location = (-520, -180)

    # Restore sunny sky behind main ViewLayer using Environment pass
    sky_over = ng.nodes.new("CompositorNodeAlphaOver")
    sky_over.location = (-220, 180)
    sky_over.inputs["Factor"].default_value = 1.0
    if "Env" in rl_main.outputs:
        ng.links.new(rl_main.outputs["Env"], sky_over.inputs["Background"])
    else:
        sky_over.inputs["Background"].default_value = (0.45, 0.62, 0.78, 1.0)
    ng.links.new(rl_main.outputs["Image"], sky_over.inputs["Foreground"])

    # Soft luminous thermal heat glow on the unoccluded thermal pass!
    glare = ng.nodes.new("CompositorNodeGlare")
    glare.location = (-220, -180)
    glare.inputs["Type"].default_value = "Fog Glow"
    glare.inputs["Quality"].default_value = "Medium"
    glare.inputs["Threshold"].default_value = 0.45
    glare.inputs["Strength"].default_value = 0.55
    glare.inputs["Size"].default_value = 0.65
    ng.links.new(rl_therm.outputs["Image"], glare.inputs["Image"])

    # Composite Thermal Reveal cleanly OVER the solid scene & Barangay Corner Wall!
    therm_over = ng.nodes.new("CompositorNodeAlphaOver")
    therm_over.location = (110, 40)
    therm_over.inputs["Factor"].default_value = 0.86
    ng.links.new(sky_over.outputs["Image"], therm_over.inputs["Background"])
    ng.links.new(glare.outputs["Image"], therm_over.inputs["Foreground"])

    out_n = ng.nodes.new("NodeGroupOutput")
    out_n.location = (380, 40)
    ng.links.new(therm_over.outputs["Image"], out_n.inputs[0])


def set_collection_exclude_recursive(layer_col, keep_names):
    """Enable only collections in keep_names (and their parents) on VL_ThermalReveal."""
    def contains_kept(lc):
        if lc.collection.name in keep_names:
            return True
        return any(contains_kept(ch) for ch in lc.children)

    def apply(lc, ancestor_kept=False):
        in_keep = ancestor_kept or (lc.collection.name in keep_names)
        if in_keep:
            lc.exclude = False
            for ch in lc.children:
                apply(ch, True)
        elif contains_kept(lc):
            lc.exclude = False
            for ch in lc.children:
                apply(ch, False)
        else:
            lc.exclude = True

    for ch in layer_col.children:
        apply(ch, False)


def add_thermal_reveal():
    scene = bpy.context.scene
    col_thermal = ensure_collection("COL_Thermal_Reveal_Pass")
    col_cam = ensure_collection("COL_CAM_Skill1")

    # Remove previous thermal overlay if re-running
    old_ov = bpy.data.objects.get("C02_Jumong_ThermalOverlay")
    if old_ov:
        bpy.data.objects.remove(old_ov, do_unlink=True)

    j_mesh = bpy.data.objects["C02_Jumong_LOD0"]
    j_arm = bpy.data.objects["C02_Jumong_Armature"]

    # 1. Create clean 1:1 rigged Thermal Heat Overlay mesh following EVERY pose of C02 Jumong!
    t_obj = j_mesh.copy()
    t_obj.data = j_mesh.data.copy()
    t_obj.name = "C02_Jumong_ThermalOverlay"
    t_obj.data.name = "C02_Jumong_ThermalOverlay_Mesh"
    t_obj.parent = j_arm
    t_obj.matrix_parent_inverse = j_mesh.matrix_parent_inverse.copy()
    t_obj.visible_shadow = False
    # Live 3D Viewport See-Through-Wall X-Ray draw!
    t_obj.show_in_front = True

    # Ensure Armature modifier points to C02_Jumong_Armature + add subtle 4.5mm outward displace so zero Z-fighting!
    for m in list(t_obj.modifiers):
        if m.type == "ARMATURE":
            m.object = j_arm
        elif m.type == "DISPLACE":
            t_obj.modifiers.remove(m)
    disp = t_obj.modifiers.new("ThermalInflate", "DISPLACE")
    disp.mid_level = 0.0
    disp.strength = 0.0055

    mat_therm, bsdf_t, val_alpha, wave_n = build_thermal_material()
    t_obj.data.materials.clear()
    t_obj.data.materials.append(mat_therm)

    # Link Thermal Overlay into COL_Thermal_Reveal_Pass ONLY (so ViewLayer doesn't double-draw it under the wall,
    # wait: linking it to COL_Thermal_Reveal_Pass keeps it visible on BOTH ViewLayer (for live 3D viewport show_in_front!)
    # AND on VL_ThermalReveal (for unoccluded EEVEE wall-hack compositing!))
    for c in list(t_obj.users_collection):
        c.objects.unlink(t_obj)
    col_thermal.objects.link(t_obj)

    # Also link Tag Crest + Halo Arcs into COL_Thermal_Reveal_Pass & set show_in_front=True so the Salagubang Crest
    # ALSO sees cleanly through the solid Barangay Corner Wall!
    for crest_name in ("FX_V2_SalagubangTagCrest", "FX_V2_TagCrestHalo_0", "FX_V2_TagCrestHalo_1"):
        co = bpy.data.objects.get(crest_name)
        if co:
            co.show_in_front = True
            if co.name not in col_thermal.objects:
                col_thermal.objects.link(co)

    # Keyframe Thermal Reveal visibility, pulsing sonar-synced emission, and upward-scrolling infrared scanlines!
    ping_starts = (199, 217, 235)
    key_frames = sorted(set(list(range(1, 301, 2)) + list(range(196, 260)) + [1, 197, 198, 199, 217, 235, 258, 300]))

    for f in key_frames:
        if f < 198 or f > 258:
            t_obj.hide_viewport = True
            t_obj.hide_render = True
            t_obj.keyframe_insert("hide_viewport", frame=f)
            t_obj.keyframe_insert("hide_render", frame=f)
            val_alpha.outputs[0].default_value = 0.0
            val_alpha.outputs[0].keyframe_insert("default_value", frame=f)
            bsdf_t.inputs["Emission Strength"].default_value = 0.0
            bsdf_t.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        else:
            t_obj.hide_viewport = False
            t_obj.hide_render = False
            t_obj.keyframe_insert("hide_viewport", frame=f)
            t_obj.keyframe_insert("hide_render", frame=f)

            # Fast crisp ignite at F198 -> 3 rhythmic thermal sonar heartbeat surges -> clean flicker-out F250-F258!
            ignite = smoothstep((f - 197) / 3.0)
            fade_out = 1.0 - smoothstep((f - 248) / 10.0)
            # Compute sonar pulse boost on F199, F217, F235
            pulse = 0.0
            for ps in ping_starts:
                if ps <= f <= ps + 16:
                    pt = (f - ps) / 16.0
                    pulse = max(pulse, (1.0 - pt) ** 1.6)
            flicker = 1.0 if f < 252 else (0.35 + 0.65 * abs(math.sin(f * 2.4)))

            alpha_v = max(0.0, min(1.0, (0.82 + 0.18 * pulse) * ignite * fade_out * flicker))
            emit_v = (1.35 + 1.25 * pulse) * ignite * fade_out * flicker

            val_alpha.outputs[0].default_value = alpha_v
            val_alpha.outputs[0].keyframe_insert("default_value", frame=f)
            bsdf_t.inputs["Emission Strength"].default_value = emit_v
            bsdf_t.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

            # Smooth upward-scrolling infrared scanlines!
            wave_n.inputs["Phase Offset"].default_value = -(f - 198) * 0.42
            wave_n.inputs["Phase Offset"].keyframe_insert("default_value", frame=f)

    # 2. Setup 2-View-Layer True See-Through-Wall Compositor Pass (Blender 5.3)
    vl_main = scene.view_layers[0]
    vl_thermal = scene.view_layers.get("VL_ThermalReveal")
    if vl_thermal is None:
        vl_thermal = scene.view_layers.new(name="VL_ThermalReveal")

    # On Main ViewLayer: enable everything cleanly (hide COL_Thermal_Reveal_Pass from main render? No—keeping
    # C02_Jumong_ThermalOverlay excluded from vl_main ONLY via indirect/holdout? Even better:
    # Keep C02_Jumong_ThermalOverlay visible on vl_main (so live viewport show_in_front works AND open-air glow shows!),
    # while VL_ThermalReveal renders ONLY COL_Thermal_Reveal_Pass with zero wall occlusion!)
    set_collection_exclude_recursive(vl_thermal.layer_collection, {"COL_Thermal_Reveal_Pass"})
    # Make sure main ViewLayer stays active for the user's live 3D viewport!
    for win in bpy.context.window_manager.windows:
        win.view_layer = vl_main

    setup_compositor_thermal_pass(scene, vl_main, vl_thermal)

    # 3. Create dedicated CAM_Thermal_ThroughWall behind Karding's crouched shoulder looking straight THROUGH
    #    the solid concrete Barangay Corner Wall toward hidden C02 Jumong + peeking Salagubang!
    old_tc = bpy.data.objects.get("CAM_Thermal_ThroughWall")
    if old_tc:
        bpy.data.objects.remove(old_tc, do_unlink=True)
    cd = bpy.data.cameras.new("CAM_Thermal_ThroughWall")
    cd.lens = 32.0
    cd.clip_start = 0.02
    cam_wall = bpy.data.objects.new("CAM_Thermal_ThroughWall", cd)
    # Zero-overlap framing:
    # - Right foreground: Karding crouched working wooden karete spool behind cover
    # - Center-left open edge: Glossy black Salagubang peeking around corner post on taut sinulid string
    # - Center-left SOLID CONCRETE TEAL/CREAM WALL: C02 Jumong's blazing Thermal Silhouette + Wing Crest seen straight through the wall!
    cam_loc = Vector((-1.05, 0.95, 0.96))
    cam_tgt = Vector((0.52, -1.55, 0.60))
    cam_wall.location = cam_loc
    cam_wall.rotation_euler = (cam_tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()
    for c in list(cam_wall.users_collection):
        c.objects.unlink(cam_wall)
    col_cam.objects.link(cam_wall)

    # Also aim viewport to CAM_Thermal_ThroughWall at F202 with MATERIAL + live Compositor so user immediately sees
    # Karding seeing Jumong's blazing thermal heat silhouette right through the solid concrete wall!
    scene.camera = cam_wall
    scene.frame_set(202)
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"
                        space.shading.use_compositor = "ALWAYS"
                        space.region_3d.view_perspective = "CAMERA"

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    # 4. Render 4 proof frames: BEFORE tag (F175 behind solid wall -> hidden!) vs AFTER tag (F202 & F222 thermal
    #    glowing straight through solid wall!) + wide Hero view (F202)!
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    orig_rx, orig_ry = scene.render.resolution_x, scene.render.resolution_y
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("t01_f175_before_tag_hidden.png",    175, "CAM_Thermal_ThroughWall"),
        ("t02_f202_thermal_through_wall.png", 202, "CAM_Thermal_ThroughWall"),
        ("t03_f222_thermal_swat_wall.png",    222, "CAM_Thermal_ThroughWall"),
        ("t04_f202_thermal_hero_wide.png",    202, "CAM_Showcase_Hero"),
    ]
    for fname, frame, cname in shots:
        scene.frame_set(frame)
        scene.camera = bpy.data.objects[cname]
        scene.render.filepath = os.path.join(OUT_RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Leave user viewing CAM_Thermal_ThroughWall @ F202 so they immediately see the see-through-wall thermal reveal!
    scene.camera = cam_wall
    scene.frame_set(202)
    scene.render.resolution_x = orig_rx
    scene.render.resolution_y = orig_ry
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("THERMAL_WALLHACK_COMPLETE: saved", OUT_BLEND)


if __name__ == "__main__":
    add_thermal_reveal()
