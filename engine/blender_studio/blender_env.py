#!/usr/bin/env python3
"""
Cross-platform Blender 4.x/5.x detection & compatibility layer.
Safe to import from BOTH host Python (without bpy) and Blender Python (with bpy).
Handles BLENDER_EEVEE_NEXT vs BLENDER_EEVEE, Blender 5.x Slotted Actions,
Color Management (Standard), video/image output enums, and blended materials.
"""
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


REPO_ROOT = Path(__file__).resolve().parents[2]


def _parse_ver_tuple(text: str) -> Tuple[int, int, int]:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    if not m:
        return (0, 0, 0)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))


def find_blender() -> Path:
    """Locate Blender binary cleanly via BLENDER_BIN, PATH, or Windows standard install paths."""
    env_bin = os.environ.get("BLENDER_BIN", "").strip()
    if env_bin:
        p = Path(env_bin)
        if p.exists():
            return p

    which_bin = shutil.which("blender")
    if which_bin:
        return Path(which_bin)

    candidates: List[Tuple[Tuple[int, int, int], Path]] = []
    for base_dir in (
        Path(r"C:\Program Files\Blender Foundation"),
        Path(r"C:\Program Files (x86)\Blender Foundation"),
        Path("/Applications"),
        Path("/usr/local/bin"),
    ):
        if not base_dir.exists():
            continue
        if base_dir.is_dir():
            for exe in base_dir.rglob("blender.exe" if os.name == "nt" else "blender"):
                candidates.append((_parse_ver_tuple(str(exe.parent.name)), exe))

    if candidates:
        candidates.sort(key=lambda item: item[0], reverse=True)
        return candidates[0][1]

    raise FileNotFoundError(
        "Blender executable not found. Install Blender 4.1+/5.x or set BLENDER_BIN env var."
    )


def probe_blender_version(blender_exe: Optional[Path] = None) -> Dict[str, Any]:
    exe = blender_exe or find_blender()
    res = subprocess.run(
        [str(exe), "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    out = (res.stdout or "") + "\n" + (res.stderr or "")
    ver = _parse_ver_tuple(out)
    return {
        "path": str(exe),
        "version_tuple": list(ver),
        "version_str": f"{ver[0]}.{ver[1]}.{ver[2]}",
    }


def ensure_node_tree(id_block: Any) -> Any:
    """Safely obtain shader/world node_tree without triggering Blender 6 deprecation warnings."""
    nt = getattr(id_block, "node_tree", None)
    if nt is None and hasattr(id_block, "use_nodes"):
        id_block.use_nodes = True
        nt = getattr(id_block, "node_tree", None)
    return nt


def get_eevee_engine(scene: Any) -> str:
    """Select BLENDER_EEVEE_NEXT (4.2-4.x) or BLENDER_EEVEE (<=4.1 or 5.x)."""
    items = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
    if "BLENDER_EEVEE_NEXT" in items:
        return "BLENDER_EEVEE_NEXT"
    if "BLENDER_EEVEE" in items:
        return "BLENDER_EEVEE"
    return items[0]


def configure_color_management(scene: Any) -> None:
    """Use Standard view transform so cartoon/brand hex colors render without AgX washout."""
    scene.display_settings.display_device = "sRGB"
    vs = scene.view_settings
    try:
        vs.view_transform = "Standard"
    except Exception:
        available = [e.identifier for e in vs.bl_rna.properties["view_transform"].enum_items]
        if "Standard" in available:
            vs.view_transform = "Standard"
    try:
        vs.look = "None"
    except Exception:
        look_items = [e.identifier for e in vs.bl_rna.properties["look"].enum_items]
        if "None" in look_items:
            vs.look = "None"
    vs.exposure = 0.0
    vs.gamma = 1.0


def set_material_blended(mat: Any) -> None:
    """Cross-version alpha blending on Blender 4.x and 5.x EEVEE."""
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    elif hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False


def set_outline_culling(mat: Any) -> None:
    """Enable backface culling cleanly across 4.x/5.x for Solidify ink outlines."""
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True
    if hasattr(mat, "use_backface_culling_shadow"):
        mat.use_backface_culling_shadow = True
    if hasattr(mat, "shadow_method"):
        try:
            mat.shadow_method = "NONE"
        except Exception:
            pass


def iter_fcurves(id_block: Any) -> Iterable[Any]:
    """Iterate FCurves for BOTH Blender <=4.3 (action.fcurves) and 4.4+/5.x (Slotted Actions)."""
    ad = getattr(id_block, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out: List[Any] = []
    if hasattr(act, "layers"):
        slot = getattr(ad, "action_slot", None)
        for layer in act.layers:
            for strip in getattr(layer, "strips", []):
                if hasattr(strip, "channelbag") and slot is not None:
                    cb = strip.channelbag(slot)
                    if cb is not None:
                        out.extend(list(cb.fcurves))
                elif hasattr(strip, "channelbags"):
                    for cb in strip.channelbags:
                        out.extend(list(cb.fcurves))
    return out


def set_keyframe_interpolation(id_block: Any, interp: str = "BEZIER", handle_type: str = "AUTO_CLAMPED") -> None:
    for fc in iter_fcurves(id_block):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            kp.handle_left_type = handle_type
            kp.handle_right_type = handle_type


def enable_compositor_denoise(
    scene: Any,
    enabled: bool = True,
    profile: str = "laptop_4gb",
    render_style: str = "hybrid_textured",
) -> None:
    """Enable Blender 4.x/5.3 GPU OpenImageDenoise Compositor pass (Albedo + Normal)."""
    vl = scene.view_layers[0]
    if hasattr(vl, "use_pass_normal"):
        vl.use_pass_normal = bool(enabled)
    if hasattr(vl, "use_pass_diffuse_color"):
        vl.use_pass_diffuse_color = bool(enabled)

    if not enabled:
        if hasattr(scene, "use_nodes"):
            scene.use_nodes = False
        return

    import bpy  # type: ignore

    if hasattr(scene, "use_nodes"):
        scene.use_nodes = True

    if hasattr(scene.render, "compositor_device"):
        dev_items = [e.identifier for e in scene.render.bl_rna.properties["compositor_device"].enum_items]
        if "GPU" in dev_items:
            scene.render.compositor_device = "GPU"

    if hasattr(scene, "compositing_node_group"):
        nt = bpy.data.node_groups.new("VC_DenoiseComp", "CompositorNodeTree")
        nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scene.compositing_node_group = nt
        out_node = nt.nodes.new("NodeGroupOutput")
        out_sock = out_node.inputs["Image"]
    else:
        nt = getattr(scene, "node_tree", None)
        if nt is None:
            return
        nt.nodes.clear()
        out_node = nt.nodes.new("CompositorNodeComposite")
        out_sock = out_node.inputs["Image"]

    rl = nt.nodes.new("CompositorNodeRLayers")
    dn = nt.nodes.new("CompositorNodeDenoise")
    if "Prefilter" in dn.inputs:
        for val in ("Fast", "FAST"):
            try:
                dn.inputs["Prefilter"].default_value = val
                break
            except Exception:
                pass
    if "Quality" in dn.inputs:
        qual = "Fast" if profile == "laptop_4gb" else "High"
        try:
            dn.inputs["Quality"].default_value = qual
        except Exception:
            pass
    nt.links.new(rl.outputs["Image"], dn.inputs["Image"])
    for alb_name in ("Diffuse Color", "DiffCol"):
        if alb_name in rl.outputs and "Albedo" in dn.inputs:
            nt.links.new(rl.outputs[alb_name], dn.inputs["Albedo"])
            break
    if "Normal" in rl.outputs and "Normal" in dn.inputs:
        nt.links.new(rl.outputs["Normal"], dn.inputs["Normal"])

    # Subtle cinematic Fog Glow bloom (in cartoon_diorama, keep threshold high & ultra-subtle so sky/white heads stay razor-clean)
    is_cartoon = render_style == "cartoon_diorama"
    glare = nt.nodes.new("CompositorNodeGlare")
    if "Type" in glare.inputs:
        try:
            glare.inputs["Type"].default_value = "Fog Glow"
            if "Quality" in glare.inputs:
                glare.inputs["Quality"].default_value = "Medium" if profile == "laptop_4gb" else "High"
            if "Threshold" in glare.inputs:
                glare.inputs["Threshold"].default_value = 2.8 if is_cartoon else 1.25
            if "Strength" in glare.inputs:
                glare.inputs["Strength"].default_value = 0.06 if is_cartoon else 0.28
            if "Size" in glare.inputs:
                glare.inputs["Size"].default_value = 0.35 if is_cartoon else 0.58
        except Exception:
            pass
    else:
        if hasattr(glare, "glare_type"):
            glare.glare_type = "FOG_GLOW"
        if hasattr(glare, "quality"):
            glare.quality = "MEDIUM" if profile == "laptop_4gb" else "HIGH"
        if hasattr(glare, "threshold"):
            glare.threshold = 2.8 if is_cartoon else 1.25
        if hasattr(glare, "mix"):
            glare.mix = -0.88 if is_cartoon else -0.65
        if hasattr(glare, "size"):
            glare.size = 4 if is_cartoon else 6

    nt.links.new(dn.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], out_sock)


def configure_eevee(
    scene: Any,
    width: int = 720,
    height: int = 1280,
    fps: int = 30,
    samples: int = 8,
    is_precheck: bool = False,
    output_path: Optional[Path] = None,
    profile: str = "laptop_4gb",
    precheck_width: int = 270,
    precheck_height: int = 480,
    render_style: str = "hybrid_textured",
) -> None:
    """Configure fast, crisp deterministic EEVEE rendering across Blender 4.1-5.3+."""
    r = scene.render
    r.engine = get_eevee_engine(scene)
    r.resolution_x = int(precheck_width) if is_precheck else int(width)
    r.resolution_y = int(precheck_height) if is_precheck else int(height)
    r.resolution_percentage = 100
    r.fps = int(fps)
    r.fps_base = 1.0
    r.use_persistent_data = False

    ee = scene.eevee
    final_samples = 4 if is_precheck else int(samples)
    for attr in ("taa_render_samples", "taa_samples"):
        if hasattr(ee, attr):
            setattr(ee, attr, final_samples)
    if hasattr(ee, "use_raytracing"):
        ee.use_raytracing = False
    if hasattr(ee, "use_fast_gi"):
        ee.use_fast_gi = False
    if hasattr(ee, "use_volumetric_shadows"):
        ee.use_volumetric_shadows = False
    if hasattr(ee, "use_shadows"):
        ee.use_shadows = True
    if hasattr(ee, "shadow_pool_size"):
        pool_items = [e.identifier for e in ee.bl_rna.properties["shadow_pool_size"].enum_items]
        target_pool = "256" if profile == "laptop_4gb" else "512"
        if target_pool in pool_items:
            ee.shadow_pool_size = target_pool
    if hasattr(ee, "shadow_ray_count"):
        ee.shadow_ray_count = 1
    if hasattr(ee, "shadow_step_count"):
        ee.shadow_step_count = 3 if profile == "laptop_4gb" else 6
    if hasattr(ee, "shadow_resolution_scale"):
        if render_style == "cartoon_diorama":
            ee.shadow_resolution_scale = 0.55 if is_precheck else (0.75 if profile == "laptop_4gb" else 1.0)
        else:
            ee.shadow_resolution_scale = 0.5 if is_precheck else (0.6 if profile == "laptop_4gb" else 1.0)
    if hasattr(ee, "use_gtao"):
        ee.use_gtao = not is_precheck and profile != "laptop_4gb"

    configure_color_management(scene)

    img = r.image_settings
    if is_precheck:
        if hasattr(img, "media_type"):
            img.media_type = "IMAGE"
        img.file_format = "PNG"
        img.color_mode = "RGB"
        img.compression = 15
    else:
        if hasattr(img, "media_type"):
            img.media_type = "VIDEO"
        img.file_format = "FFMPEG"
        ff = r.ffmpeg
        ff.format = "MPEG4"
        ff.codec = "H264"
        ff.constant_rate_factor = "HIGH"
        ff.ffmpeg_preset = "GOOD"
        ff.gopsize = 15
        ff.audio_codec = "NONE"

    if output_path is not None:
        r.filepath = str(output_path)
