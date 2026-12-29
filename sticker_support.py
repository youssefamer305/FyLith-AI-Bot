"""Discord sticker metadata and Lottie structure helpers.

These helpers provide useful semantic context when Discord stickers are not
ordinary raster images. They do not attempt to execute animation payloads.
"""
import json
import re


def sticker_metadata(sticker):
    """Return concise, safe metadata exposed by discord.py for a sticker."""
    fields = []
    name = getattr(sticker, "name", None)
    description = getattr(sticker, "description", None)
    tags = getattr(sticker, "tags", None)
    sticker_id = getattr(sticker, "id", None)
    fmt = getattr(sticker, "format", None)
    fmt_name = getattr(fmt, "name", None) or str(fmt or "unknown")
    if name:
        fields.append(f"Name: {str(name)[:100]}")
    if description:
        fields.append(f"Creator description: {str(description)[:300]}")
    if tags:
        fields.append(f"Discord tags: {str(tags)[:200]}")
    fields.append(f"Format: {fmt_name}")
    if sticker_id:
        fields.append(f"Sticker ID: {sticker_id}")
    return " | ".join(fields)


def summarize_lottie_json(payload, max_chars=3500):
    """Summarize Lottie vector metadata without executing or rendering it."""
    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        return "The sticker uses Lottie vector animation, but its animation data could not be parsed."

    if not isinstance(data, dict):
        return "The sticker uses Lottie vector animation with an unrecognized data structure."

    width, height = data.get("w"), data.get("h")
    fps, frames = data.get("fr"), data.get("op")
    details = []
    if isinstance(width, (int, float)) and isinstance(height, (int, float)):
        details.append(f"Canvas: {int(width)}x{int(height)}")
    if isinstance(fps, (int, float)) and isinstance(frames, (int, float)) and fps > 0:
        details.append(f"Duration: {max(0, (frames - (data.get('ip') or 0)) / fps):.2f}s")

    layer_names, text_values, shape_names, colors = [], [], [], []

    def walk(value, depth=0):
        if depth > 12 or len(layer_names) + len(text_values) + len(shape_names) > 120:
            return
        if isinstance(value, dict):
            name = value.get("nm")
            if isinstance(name, str) and name.strip():
                target = shape_names if value.get("ty") in (sh, gr, rc, el, sr, fl, st, gf, gs, tr) else layer_names
                if name not in target and len(target) < 30:
                    target.append(name[:80])
            text_data = value.get("t")
            if isinstance(text_data, dict):
                for keyframe in text_data.get("d", {}).get("k", [])[:8] if isinstance(text_data.get("d"), dict) else []:
                    text_doc = keyframe.get("s", {}) if isinstance(keyframe, dict) else {}
                    text_value = text_doc.get("t") if isinstance(text_doc, dict) else None
                    if isinstance(text_value, str) and text_value.strip() and text_value not in text_values:
                        text_values.append(text_value[:120])
            color = value.get("c")
            if isinstance(color, dict):
                raw = color.get("k")
                if isinstance(raw, list) and len(raw) >= 3 and all(isinstance(x, (int, float)) for x in raw[:3]):
                    rgb = [max(0, min(255, round(x * 255))) for x in raw[:3]]
                    color_hex = "#{:02X}{:02X}{:02X}".format(*rgb)
                    if color_hex not in colors and len(colors) < 12:
                        colors.append(color_hex)
            for child in value.values():
                walk(child, depth + 1)
        elif isinstance(value, list):
            for child in value[:250]:
                walk(child, depth + 1)

    # Lottie shape type codes are numeric; use the names and text nodes as clues.
    sh, gr, rc, el, sr, fl, st, gf, gs, tr = 4, gr, 5,  ellipse, 7, 1, 2,  gradient,  gradient,  transform
    # Avoid relying on those symbolic constants: inspect generic names and text nodes.
    walk(data.get("layers", []))
    if layer_names:
        details.append("Layer names: " + ", ".join(layer_names[:20]))
    if shape_names:
        details.append("Shape labels: " + ", ".join(shape_names[:20]))
    if text_values:
        details.append("Visible text strings: " + " | ".join(text_values[:15]))
    if colors:
        details.append("Main vector colors: " + ", ".join(colors))

    if not details:
        details.append("The payload contains vector animation data but no readable labels.")
    result = "Lottie sticker structure (not a rendered image): " + "; ".join(details)
    return result[:max_chars]
