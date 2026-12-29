"""Offline image understanding for uploaded files.

Uses Apple's Vision framework through PyObjC (OCR with bounding boxes, scene
classification and face detection) when available, with Tesseract OCR and
Pillow metadata/color/style analysis as fallbacks. No network and no API keys
are needed; Gemini stays an optional fallback in actions/file_processor.py
when a key is configured.
"""
from __future__ import annotations

import colorsys
import shutil
import subprocess
from collections import Counter
from pathlib import Path

_CACHE: dict[tuple, str] = {}
_CACHE_LIMIT = 16
_MAX_OCR_CHARS = 2400
_MAX_LABELS = 10
_LABEL_MIN_CONF = 0.15
_OCR_ACTIONS = {"ocr", "read", "extract_text"}
_STYLE_ACTIONS = {"style", "design", "layout", "colors", "color", "farben", "stil"}
_TEXT_ACTIONS = {"describe", "analyze", "read", "extract_text", "ocr"} | _STYLE_ACTIONS


def _fmt_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024**2:
        return f"{size / 1024:.1f} KB"
    if size < 1024**3:
        return f"{size / 1024**2:.1f} MB"
    return f"{size / 1024**3:.1f} GB"


def image_metadata(path: Path) -> dict:
    try:
        size = path.stat().st_size
    except OSError:
        size = 0
    info = {
        "name": path.name,
        "bytes": size,
        "format": path.suffix.lstrip(".").upper() or "?",
        "width": None,
        "height": None,
        "mode": None,
    }
    try:
        from PIL import Image

        with Image.open(path) as img:
            info["format"] = img.format or info["format"]
            info["width"], info["height"] = img.size
            info["mode"] = img.mode
    except Exception:
        pass
    return info


def _color_name(r: int, g: int, b: int) -> str:
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    h *= 360
    if v < 0.18:
        return "schwarz"
    if s < 0.14:
        if v > 0.88:
            return "weiß"
        if v > 0.45:
            return "grau"
        return "dunkelgrau"
    if h < 15 or h >= 345:
        return "rot"
    if h < 40:
        return "orange" if v > 0.55 else "braun"
    if h < 70:
        return "gelb"
    if h < 160:
        return "grün"
    if h < 200:
        return "türkis"
    if h < 235:
        return "blau"
    if h < 275:
        return "blauviolett"
    if h < 300:
        return "violett"
    if h < 345:
        return "pink"
    return "farbig"


def _hex_color(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def _luminance(r: int, g: int, b: int) -> float:
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def _palette(path: Path, count: int = 5) -> list[dict]:
    try:
        from PIL import Image

        with Image.open(path) as img:
            small = img.convert("RGB").resize((96, 96))
            quant = small.quantize(colors=max(1, count))
            palette = quant.getpalette() or []
            entries = sorted(quant.getcolors() or [], reverse=True)
        total = sum(n for n, _idx in entries) or 1
        out: list[dict] = []
        for n, idx in entries[:count]:
            base = idx * 3
            if base + 2 >= len(palette):
                continue
            r, g, b = palette[base : base + 3]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            out.append({
                "hex": _hex_color(r, g, b),
                "rgb": (r, g, b),
                "name": _color_name(r, g, b),
                "share": round(100 * n / total),
                "sat": s,
                "val": v,
                "lum": _luminance(r, g, b),
            })
        return out
    except Exception:
        return []


def dominant_colors(path: Path, count: int = 5) -> list[str]:
    return [
        f"{item['hex']} ({item['name']}, {item['share']}%)"
        for item in _palette(path, count)
    ]


def _sample_pixels(path: Path, size: int = 128) -> list[tuple[int, int, int]]:
    try:
        from PIL import Image

        with Image.open(path) as img:
            small = img.convert("RGB").resize((size, size))
        raw = small.tobytes()
        return [tuple(raw[i : i + 3]) for i in range(0, len(raw), 3)]
    except Exception:
        return []


def _background_color(pixels: list[tuple[int, int, int]], size: int = 128) -> tuple[int, int, int] | None:
    if not pixels:
        return None
    edge: list[tuple[int, int, int]] = []
    for y in range(size):
        for x in (0, 1, size - 2, size - 1):
            edge.append(pixels[y * size + x])
    for x in range(size):
        for y in (0, 1, size - 2, size - 1):
            edge.append(pixels[y * size + x])
    return Counter(edge).most_common(1)[0][0]


def _accent_colors(pixels: list[tuple[int, int, int]], count: int = 3) -> list[dict]:
    vivid: list[tuple[int, int, int]] = []
    for r, g, b in pixels:
        _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s >= 0.35 and v >= 0.45:
            vivid.append((r, g, b))
    if len(vivid) < max(8, len(pixels) // 500):
        return []
    try:
        from PIL import Image

        strip = Image.new("RGB", (len(vivid), 1))
        strip.putdata(vivid)
        quant = strip.quantize(colors=max(1, min(count, len(set(vivid)))))
        palette = quant.getpalette() or []
        entries = sorted(quant.getcolors() or [], reverse=True)
        total = sum(n for n, _idx in entries) or 1
        out: list[dict] = []
        for n, idx in entries[:count]:
            base = idx * 3
            if base + 2 >= len(palette):
                continue
            r, g, b = palette[base : base + 3]
            _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s < 0.25 or v < 0.35:
                continue
            out.append({
                "hex": _hex_color(r, g, b),
                "name": _color_name(r, g, b),
                "share": round(100 * n / total),
            })
        return out
    except Exception:
        return []


def _color_style_facts(path: Path) -> dict:
    pixels = _sample_pixels(path)
    if not pixels:
        return {}
    bg = _background_color(pixels)
    bg_lum = _luminance(*bg) if bg else 0.5
    theme = "dunkel" if bg_lum < 0.32 else ("hell" if bg_lum > 0.7 else "mittel")
    dark_share = round(100 * sum(1 for p in pixels if _luminance(*p) < 0.35) / len(pixels))
    light_share = round(100 * sum(1 for p in pixels if _luminance(*p) > 0.6) / len(pixels))
    return {
        "theme": theme,
        "background": {
            "hex": _hex_color(*bg) if bg else None,
            "name": _color_name(*bg) if bg else None,
            "lum": round(bg_lum, 2),
        },
        "dark_share": dark_share,
        "light_share": light_share,
        "accents": _accent_colors(pixels),
    }


def _detect_columns(lines: list[dict]) -> int:
    narrow = [b for b in lines if b["w"] < 0.7]
    if len(narrow) < 4:
        return 1
    ordered = sorted(narrow, key=lambda b: b["x"])
    for i in range(2, len(ordered) - 1):
        left, right = ordered[:i], ordered[i:]
        right_start = min(b["x"] for b in right)
        if any(b["x"] + b["w"] > right_start + 0.01 for b in left):
            continue
        gap = right_start - max(b["x"] + b["w"] for b in left)
        if gap < 0.06:
            continue
        ly0 = min(b["y"] for b in left)
        ly1 = max(b["y"] + b["h"] for b in left)
        ry0 = min(b["y"] for b in right)
        ry1 = max(b["y"] + b["h"] for b in right)
        overlap = max(0.0, min(ly1, ry1) - max(ly0, ry0))
        if overlap < 0.25 * min(ly1 - ly0, ry1 - ry0):
            continue
        if (ly1 - ly0) < 0.08 or (ry1 - ry0) < 0.08:
            continue
        return 2
    return 1


def _layout_facts(blocks: list[dict], width: int | None, height: int | None) -> dict:
    lines: list[dict] = []
    for b in blocks or []:
        try:
            x, y = float(b["x"]), float(b["y"])
            w, h = float(b["w"]), float(b["h"])
        except (KeyError, TypeError, ValueError):
            continue
        text = str(b.get("text") or "").strip()
        if not text or w <= 0 or h <= 0:
            continue
        lines.append({"text": text, "x": x, "y": y, "w": w, "h": h})
    if not lines:
        return {}
    lines.sort(key=lambda b: (b["y"], b["x"]))
    if width and height:
        if height > width * 1.05:
            orientation = "Hochformat"
        elif width > height * 1.05:
            orientation = "Querformat"
        else:
            orientation = "quadratisch"
    else:
        orientation = "unbekannt"
    left_share = sum(1 for b in lines if b["x"] <= 0.12) / len(lines)
    centered_share = sum(
        1 for b in lines
        if abs((b["x"] + b["w"] / 2) - 0.5) <= 0.08 and b["w"] < 0.85
    ) / len(lines)
    if left_share >= 0.6:
        align = "linksbündig"
    elif centered_share >= 0.5:
        align = "zentriert"
    else:
        align = "gemischt"
    columns = _detect_columns(lines)
    bands: list[str] = []
    for label, lo, hi in (("oben", 0.0, 0.25), ("Mitte", 0.25, 0.75), ("unten", 0.75, 1.01)):
        in_band = [b for b in lines if lo <= (b["y"] + b["h"] / 2) < hi]
        if not in_band:
            continue
        first = sorted(in_band, key=lambda b: (b["y"], b["x"]))[0]["text"]
        snippet = first[:55] + ("…" if len(first) > 55 else "")
        bands.append(f"{label}: „{snippet}“")
    return {
        "orientation": orientation,
        "columns": columns,
        "columns_label": "einspaltig" if columns == 1 else "mehrspaltig",
        "align": align,
        "bands": bands,
        "line_count": len(lines),
    }


def _apple_vision(path: Path) -> dict | None:
    try:
        import Quartz
        import Vision
    except Exception:
        return None
    try:
        url = Quartz.NSURL.fileURLWithPath_(str(path))
        source = Quartz.CGImageSourceCreateWithURL(url, None)
        if source is None:
            return None
        cg = Quartz.CGImageSourceCreateImageAtIndex(source, 0, None)
        if cg is None:
            return None
        handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(cg, None)
        text_req = Vision.VNRecognizeTextRequest.alloc().init()
        text_req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
        text_req.setRecognitionLanguages_(["de-DE", "en-US"])
        text_req.setUsesLanguageCorrection_(True)
        classify_req = Vision.VNClassifyImageRequest.alloc().init()
        ok, _err = handler.performRequests_error_([text_req, classify_req], None)
        if not ok:
            return None
        texts: list[str] = []
        blocks: list[dict] = []
        for obs in (text_req.results() or []):
            candidates = obs.topCandidates_(1)
            if candidates and candidates[0].string():
                text = str(candidates[0].string())
                texts.append(text)
                try:
                    bb = obs.boundingBox()
                    x, y = float(bb.origin.x), float(bb.origin.y)
                    w, h = float(bb.size.width), float(bb.size.height)
                    blocks.append({
                        "text": text,
                        "x": round(x, 4),
                        "y": round(1.0 - (y + h), 4),
                        "w": round(w, 4),
                        "h": round(h, 4),
                    })
                except Exception:
                    pass
        labels: list[tuple[str, float]] = []
        for obs in (classify_req.results() or []):
            conf = float(obs.confidence())
            if conf >= _LABEL_MIN_CONF:
                labels.append((str(obs.identifier()), round(conf, 2)))
        labels.sort(key=lambda item: -item[1])
        faces = 0
        try:
            face_req = Vision.VNDetectFaceRectanglesRequest.alloc().init()
            ok_f, _err_f = handler.performRequests_error_([face_req], None)
            if ok_f:
                faces = len(face_req.results() or [])
        except Exception:
            pass
        return {"texts": texts, "blocks": blocks, "labels": labels[:_MAX_LABELS], "faces": faces}
    except Exception:
        return None


_TESS_LANGS: str | None = None


def _tesseract_langs() -> str:
    global _TESS_LANGS
    if _TESS_LANGS is not None:
        return _TESS_LANGS
    try:
        proc = subprocess.run(
            ["tesseract", "--list-langs"], capture_output=True, text=True, timeout=5
        )
        words = set((proc.stdout or "").split()) | set((proc.stderr or "").split())
        chosen = [lang for lang in ("deu", "eng") if lang in words]
        _TESS_LANGS = "+".join(chosen)
    except Exception:
        _TESS_LANGS = ""
    return _TESS_LANGS


def _tesseract_ocr(path: Path) -> str:
    if not shutil.which("tesseract"):
        return ""
    lang = _tesseract_langs()
    if not lang:
        return ""
    try:
        proc = subprocess.run(
            ["tesseract", str(path), "stdout", "-l", lang],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if proc.returncode == 0:
            return (proc.stdout or "").strip()
    except Exception:
        pass
    return ""


def _vision_facts(path: Path) -> dict:
    meta = image_metadata(path)
    av = _apple_vision(path)
    ocr_text = ""
    labels: list[tuple[str, float]] = []
    faces = 0
    engines: list[str] = []
    if av is not None:
        ocr_text = "\n".join(av.get("texts") or []).strip()
        labels = list(av.get("labels") or [])
        faces = int(av.get("faces") or 0)
        engines.append("Apple Vision")
    if not ocr_text:
        fallback = _tesseract_ocr(path)
        if fallback:
            ocr_text = fallback
            engines.append("Tesseract")
    return {
        "meta": meta,
        "ocr": ocr_text,
        "labels": labels,
        "faces": faces,
        "colors": dominant_colors(path),
        "style": _color_style_facts(path),
        "layout": _layout_facts(
            list(av.get("blocks") or []) if av is not None else [],
            meta.get("width"),
            meta.get("height"),
        ),
        "engines": engines,
    }


def _format_facts(facts: dict, action: str) -> str:
    ocr = facts.get("ocr") or ""
    if action in _OCR_ACTIONS:
        if not ocr:
            return "Kein Text im Bild erkannt."
        if len(ocr) > _MAX_OCR_CHARS:
            return ocr[:_MAX_OCR_CHARS] + "\n… (gekürzt)"
        return ocr

    meta = facts.get("meta") or {}
    dims = (
        f"{meta['width']}×{meta['height']} px, "
        if meta.get("width") and meta.get("height")
        else ""
    )
    lines = [
        f"Bild: {meta.get('name', 'Bild')} ({dims}{meta.get('format', '?')}, {_fmt_size(int(meta.get('bytes') or 0))})"
    ]
    labels = facts.get("labels") or []
    if labels:
        lines.append(
            "Klassifikation: " + ", ".join(f"{label} ({conf:.2f})" for label, conf in labels)
        )
    faces = int(facts.get("faces") or 0)
    if faces:
        lines.append(f"Erkannte Gesichter: {faces}")
    colors = facts.get("colors") or []
    if colors:
        lines.append("Dominante Farben: " + ", ".join(colors))
    style = facts.get("style") or {}
    if style:
        bg = style.get("background") or {}
        if bg.get("hex"):
            lines.append(
                f"Farbstil: {style.get('theme', '?')} (Hintergrund {bg['hex']}, {bg.get('name')}; "
                f"{style.get('dark_share', 0)}% dunkle Flächen, {style.get('light_share', 0)}% helle Flächen)"
            )
        accents = style.get("accents") or []
        if accents:
            lines.append(
                "Akzentfarben: " + ", ".join(
                    f"{a['hex']} ({a.get('name', '?')}, {a.get('share', 0)}% der kräftigen Farben)"
                    for a in accents
                )
            )
    layout = facts.get("layout") or {}
    if layout:
        lines.append(
            f"Layout: {layout.get('orientation', '?')}, {layout.get('columns_label', '?')}, "
            f"Text {layout.get('align', '?')} ({layout.get('line_count', 0)} Textzeilen erkannt)"
        )
        bands = layout.get("bands") or []
        if bands:
            lines.append("Textbereiche: " + " | ".join(bands))
    engines = facts.get("engines") or []
    if not engines:
        lines.append(
            "Hinweis: Keine lokale Bilderkennung verfügbar (Apple Vision/Tesseract nicht gefunden)."
        )
    if ocr and action not in _STYLE_ACTIONS:
        if len(ocr) > _MAX_OCR_CHARS:
            ocr = ocr[:_MAX_OCR_CHARS] + "\n… (gekürzt)"
        lines.append("Erkannter Text (OCR):\n" + ocr)
    elif action not in _STYLE_ACTIONS:
        lines.append("Erkannter Text (OCR): keiner")
    return "\n".join(lines)


_SF_DATALESS = 0x40000000


def _is_dataless(path: Path) -> bool:
    try:
        return bool(getattr(path.stat(), "st_flags", 0) & _SF_DATALESS)
    except OSError:
        return False


def analyze_image(path: str | Path, *, action: str = "describe", instruction: str = "") -> str:
    img_path = Path(str(path)).expanduser()
    if not img_path.exists() or not img_path.is_file():
        return f"Bildanalyse fehlgeschlagen: Datei nicht gefunden: {img_path}"
    try:
        with open(img_path, "rb") as fh:
            fh.read(16)
    except OSError as exc:
        if _is_dataless(img_path):
            return (
                "Bildanalyse fehlgeschlagen: iCloud-Platzhalter nicht geladen "
                f"(Need authenticator; {exc})"
            )
        return f"Bildanalyse fehlgeschlagen: Datei nicht lesbar ({exc})"
    action = (action or "describe").lower().strip()
    if action not in _TEXT_ACTIONS:
        action = "describe"
    try:
        st = img_path.stat()
        key = (str(img_path.resolve()), st.st_mtime_ns, st.st_size, action)
    except OSError:
        key = (str(img_path), 0, 0, action)
    if key in _CACHE:
        return _CACHE[key]
    try:
        result = _format_facts(_vision_facts(img_path), action).strip()
    except Exception as exc:
        result = f"Bildanalyse fehlgeschlagen: {type(exc).__name__}: {exc}"
    _CACHE[key] = result
    if len(_CACHE) > _CACHE_LIMIT:
        _CACHE.pop(next(iter(_CACHE)))
    return result
