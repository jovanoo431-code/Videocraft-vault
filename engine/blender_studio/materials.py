#!/usr/bin/env python3
"""
Dual-style Procedural Material & Ink Outline System for VideoCraft-Vault v5.0.
- `cel_comic`: 3-band crisp Shader-to-RGB cel shading with cool/warm shadows & rim highlight.
- `hybrid_textured`: procedural PBR presets (concrete, wood, brushed_metal, grass, asphalt, glass_pc, neon_emission).
- `add_ink_outline`: backface-culled Solidify ink outline (fast & artifact-free in EEVEE).
- `make_image_sequence_material`: animated screen displays & alpha-blended 2D face decals.
"""
from pathlib import Path
from typing import Optional, Tuple

import bpy  # type: ignore

from .blender_env import ensure_node_tree, set_material_blended, set_outline_culling


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    s = (hex_str or "#CCCCCC").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        s = "CCCCCC"
    r = _srgb_to_linear(int(s[0:2], 16) / 255.0)
    g = _srgb_to_linear(int(s[2:4], 16) / 255.0)
    b = _srgb_to_linear(int(s[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def _scale_rgba(rgba: Tuple[float, float, float, float], mult: Tuple[float, float, float]) -> Tuple[float, float, float, float]:
    return (
        max(0.0, min(1.0, rgba[0] * mult[0])),
        max(0.0, min(1.0, rgba[1] * mult[1])),
        max(0.0, min(1.0, rgba[2] * mult[2])),
        rgba[3],
    )


def _lerp_white(rgba: Tuple[float, float, float, float], t: float) -> Tuple[float, float, float, float]:
    return (
        rgba[0] + (1.0 - rgba[0]) * t,
        rgba[1] + (1.0 - rgba[1]) * t,
        rgba[2] + (1.0 - rgba[2]) * t,
        rgba[3],
    )


def get_outline_material(color_hex: str = "#0B0D10") -> bpy.types.Material:
    name = f"_VC_INK_OUTLINE_{color_hex.lstrip('#')}"
    existing = bpy.data.materials.get(name)
    if existing is not None:
        return existing
    mat = bpy.data.materials.new(name)
    nt = ensure_node_tree(mat)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_to_linear_rgba(color_hex, 1.0)
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    set_outline_culling(mat)
    return mat


def add_ink_outline(obj: bpy.types.Object, thickness: float = 0.008, color_hex: str = "#0B0D10") -> None:
    if obj.type != "MESH" or obj.data is None:
        return
    if any(m.type == "SOLIDIFY" and m.name == "_VC_Outline" for m in obj.modifiers):
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(make_material("_VC_Fallback", "#CCCCCC", "cel_comic"))
    out_mat = get_outline_material(color_hex)
    out_idx = len(obj.data.materials)
    obj.data.materials.append(out_mat)
    mod = obj.modifiers.new(name="_VC_Outline", type="SOLIDIFY")
    mod.thickness = float(thickness)
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.use_even_offset = True
    if hasattr(mod, "use_quality_normals"):
        mod.use_quality_normals = True
    mod.material_offset = out_idx


def make_material(
    name: str,
    base_hex: str,
    render_style: str = "hybrid_textured",
    mat_kind: str = "matte",
    roughness: float = 0.55,
    metallic: float = 0.0,
    emission_strength: float = 0.0,
    texture_path: Optional[str] = None,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    nt = ensure_node_tree(mat)
    nt.nodes.clear()
    links = nt.links

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    base_rgba = hex_to_linear_rgba(base_hex, 1.0)

    if mat_kind == "neon_emission":
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = base_rgba
        em.inputs["Strength"].default_value = max(1.5, float(emission_strength or 2.8))
        links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    if mat_kind == "glass_pc":
        set_material_blended(mat)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(base_hex or "#D8F0FF", 1.0)
        bsdf.inputs["Roughness"].default_value = 0.08
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = 0.1
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = 0.34
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    if render_style == "cel_comic":
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.15

        s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
        links.new(bsdf.outputs["BSDF"], s2rgb.inputs["Shader"])

        bw = nt.nodes.new("ShaderNodeRGBToBW")
        links.new(s2rgb.outputs["Color"], bw.inputs["Color"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        els = ramp.color_ramp.elements
        els[0].position = 0.0
        els[1].position = 0.24
        el2 = ramp.color_ramp.elements.new(0.74)

        if texture_path:
            # Quantize light luminance (shadow/mid/hi) and multiply with crisp UV texture
            els[0].color = (0.48, 0.52, 0.65, 1.0)
            els[1].color = (1.0, 1.0, 1.0, 1.0)
            el2.color = (1.18, 1.18, 1.18, 1.0)
            links.new(bw.outputs["Val"], ramp.inputs["Fac"])

            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(str(Path(texture_path).resolve()), check_existing=True)
            mix_tex = nt.nodes.new("ShaderNodeMix")
            mix_tex.data_type = "RGBA"
            mix_tex.blend_type = "MULTIPLY"
            mix_tex.inputs["Factor"].default_value = 1.0
            links.new(tex.outputs["Color"], mix_tex.inputs[6])
            links.new(ramp.outputs["Color"], mix_tex.inputs[7])
            lit_sock = mix_tex.outputs[2]
        else:
            shadow_col = _scale_rgba(base_rgba, (0.46, 0.50, 0.64))
            hi_col = _lerp_white(base_rgba, 0.28)
            els[0].color = shadow_col
            els[1].color = base_rgba
            el2.color = hi_col
            links.new(bw.outputs["Val"], ramp.inputs["Fac"])
            lit_sock = ramp.outputs["Color"]

        # Subtle cel rim highlight on grazing angle
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.22
        rim_ramp = nt.nodes.new("ShaderNodeValToRGB")
        rim_ramp.color_ramp.interpolation = "CONSTANT"
        rim_ramp.color_ramp.elements[0].position = 0.0
        rim_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        rim_ramp.color_ramp.elements[1].position = 0.68
        rim_ramp.color_ramp.elements[1].color = (0.20, 0.22, 0.26, 1.0)
        links.new(lw.outputs["Facing"], rim_ramp.inputs["Fac"])

        add_rim = nt.nodes.new("ShaderNodeMix")
        add_rim.data_type = "RGBA"
        add_rim.blend_type = "ADD"
        add_rim.inputs["Factor"].default_value = 1.0
        links.new(lit_sock, add_rim.inputs[6])
        links.new(rim_ramp.outputs["Color"], add_rim.inputs[7])

        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.0
        links.new(add_rim.outputs[2], em.inputs["Color"])
        links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    if render_style == "cartoon_diorama":
        if mat_kind == "ink_black":
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = hex_to_linear_rgba(base_hex or "#111318", 1.0)
            em.inputs["Strength"].default_value = 1.0
            links.new(em.outputs["Emission"], out.inputs["Surface"])
            return mat

        if mat_kind == "cartoon_fire":
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = base_rgba
            em.inputs["Strength"].default_value = max(2.2, float(emission_strength or 2.6))
            links.new(em.outputs["Emission"], out.inputs["Surface"])
            return mat

        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.86
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.08

        s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
        links.new(bsdf.outputs["BSDF"], s2rgb.inputs["Shader"])

        bw = nt.nodes.new("ShaderNodeRGBToBW")
        links.new(s2rgb.outputs["Color"], bw.inputs["Color"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "LINEAR"
        els = ramp.color_ramp.elements
        els[0].position = 0.0

        if mat_kind == "cloud_white":
            els[0].color = (0.88, 0.92, 0.98, 1.0)
            els[1].position = 0.55
            els[1].color = (1.0, 1.0, 1.0, 1.0)
            links.new(bw.outputs["Val"], ramp.inputs["Fac"])
            lit_sock = ramp.outputs["Color"]
        elif mat_kind == "gold_coin":
            gold_base = hex_to_linear_rgba(base_hex or "#FACC15", 1.0)
            gold_sh = hex_to_linear_rgba("#D97706", 1.0)
            gold_hi = hex_to_linear_rgba("#FEF08A", 1.0)
            els[0].color = gold_sh
            els[1].position = 0.42
            els[1].color = gold_base
            el2 = ramp.color_ramp.elements.new(0.85)
            el2.color = gold_hi
            links.new(bw.outputs["Val"], ramp.inputs["Fac"])
            lit_sock = ramp.outputs["Color"]
        elif texture_path:
            els[0].color = (0.68, 0.72, 0.80, 1.0)
            els[1].position = 0.52
            els[1].color = (1.0, 1.0, 1.0, 1.0)
            el2 = ramp.color_ramp.elements.new(0.92)
            el2.color = (1.08, 1.08, 1.08, 1.0)
            links.new(bw.outputs["Val"], ramp.inputs["Fac"])

            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(str(Path(texture_path).resolve()), check_existing=True)
            mix_tex = nt.nodes.new("ShaderNodeMix")
            mix_tex.data_type = "RGBA"
            mix_tex.blend_type = "MULTIPLY"
            mix_tex.inputs["Factor"].default_value = 1.0
            links.new(tex.outputs["Color"], mix_tex.inputs[6])
            links.new(ramp.outputs["Color"], mix_tex.inputs[7])
            lit_sock = mix_tex.outputs[2]
        else:
            els[0].color = _scale_rgba(base_rgba, (0.56, 0.60, 0.72))
            els[1].position = 0.34
            els[1].color = base_rgba
            el2 = ramp.color_ramp.elements.new(0.78)
            el2.color = base_rgba
            el3 = ramp.color_ramp.elements.new(0.98)
            el3.color = _scale_rgba(base_rgba, (1.10, 1.10, 1.10))
            links.new(bw.outputs["Val"], ramp.inputs["Fac"])
            lit_sock = ramp.outputs["Color"]

        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.0
        links.new(lit_sock, em.inputs["Color"])
        links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    # hybrid_textured PBR procedural system
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["Roughness"].default_value = float(roughness)

    if texture_path:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(Path(texture_path).resolve()), check_existing=True)
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
            links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = max(0.06, float(emission_strength))
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    tc = nt.nodes.new("ShaderNodeTexCoord")

    if mat_kind == "smooth_skin":
        # Clean, warm cartoon skin with zero procedural noise & soft subtle wrap light
        bsdf.inputs["Base Color"].default_value = base_rgba
        bsdf.inputs["Roughness"].default_value = 0.56
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.15
        if "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = base_rgba
            bsdf.inputs["Emission Strength"].default_value = max(0.14, float(emission_strength))

    elif mat_kind == "gold_coin":
        # Bright gleaming metallic gold (never dark brown in EEVEE)
        gold_rgba = hex_to_linear_rgba(base_hex or "#FFD43B", 1.0)
        bsdf.inputs["Base Color"].default_value = gold_rgba
        bsdf.inputs["Metallic"].default_value = 0.65
        bsdf.inputs["Roughness"].default_value = 0.22
        if "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = gold_rgba
            bsdf.inputs["Emission Strength"].default_value = 0.28

    elif mat_kind in ("concrete", "asphalt", "painted_plaster", "roof_tile"):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 42.0 if mat_kind == "asphalt" else (14.0 if mat_kind == "concrete" else 8.0)
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.65
        links.new(tc.outputs["Object"], noise.inputs["Vector"])

        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = _scale_rgba(base_rgba, (0.80, 0.80, 0.82))
        cr.color_ramp.elements[1].color = _lerp_white(base_rgba, 0.12)
        links.new(noise.outputs["Fac"], cr.inputs["Fac"])
        links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.22 if mat_kind in ("concrete", "asphalt") else 0.12
        bump.inputs["Distance"].default_value = 0.02
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = max(0.68, float(roughness)) if mat_kind == "concrete" else (0.86 if mat_kind == "asphalt" else 0.74)
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.18 if mat_kind in ("concrete", "asphalt") else 0.25

    elif mat_kind == "wood":
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "RINGS"
        wave.rings_direction = "X"
        wave.inputs["Scale"].default_value = 3.5
        wave.inputs["Distortion"].default_value = 4.5
        wave.inputs["Detail"].default_value = 4.0
        links.new(tc.outputs["Object"], wave.inputs["Vector"])

        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = _scale_rgba(base_rgba, (0.58, 0.54, 0.50))
        cr.color_ramp.elements[1].color = _lerp_white(base_rgba, 0.14)
        links.new(wave.outputs["Fac"], cr.inputs["Fac"])
        links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.14
        bump.inputs["Distance"].default_value = 0.015
        links.new(wave.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.50

    elif mat_kind == "brushed_metal":
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 24.0, 1.0)
        links.new(tc.outputs["Object"], mp.inputs["Vector"])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 18.0
        noise.inputs["Detail"].default_value = 4.0
        links.new(mp.outputs["Vector"], noise.inputs["Vector"])

        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = _scale_rgba(base_rgba, (0.76, 0.76, 0.78))
        cr.color_ramp.elements[1].color = _lerp_white(base_rgba, 0.18)
        links.new(noise.outputs["Fac"], cr.inputs["Fac"])
        links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.30

    elif mat_kind == "grass":
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 18.0
        noise.inputs["Detail"].default_value = 5.0
        links.new(tc.outputs["Object"], noise.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = _scale_rgba(base_rgba, (0.72, 0.78, 0.65))
        cr.color_ramp.elements[1].color = _lerp_white(base_rgba, 0.10)
        links.new(noise.outputs["Fac"], cr.inputs["Fac"])
        links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.86

    else:
        bsdf.inputs["Base Color"].default_value = base_rgba
        if emission_strength > 0.0 and "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = base_rgba
            bsdf.inputs["Emission Strength"].default_value = float(emission_strength)

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_image_sequence_material(
    name: str,
    first_frame_path: str,
    frame_count: int = 1,
    emission_strength: float = 1.18,
    alpha_blend: bool = False,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    nt = ensure_node_tree(mat)
    nt.nodes.clear()
    links = nt.links

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.extension = "CLIP"
    p = Path(first_frame_path).resolve()
    img = bpy.data.images.load(str(p), check_existing=True)
    if frame_count > 1:
        img.source = "SEQUENCE"
        iu = tex.image_user
        iu.frame_duration = int(frame_count)
        iu.frame_start = 1
        iu.frame_offset = 0
        iu.use_auto_refresh = True
        iu.use_cyclic = False
    tex.image = img

    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = float(emission_strength)
    links.new(tex.outputs["Color"], em.inputs["Color"])

    if alpha_blend:
        set_material_blended(mat)
        if hasattr(mat, "use_backface_culling"):
            mat.use_backface_culling = True
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix_sh = nt.nodes.new("ShaderNodeMixShader")
        links.new(tex.outputs["Alpha"], mix_sh.inputs["Fac"])
        links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
        links.new(em.outputs["Emission"], mix_sh.inputs[2])
        links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    else:
        links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat
