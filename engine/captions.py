"""Caption stage: styled ASS subtitles from real audio timings."""

import textwrap

from . import config

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Danny,DejaVu Sans,{size},&H00{danny_colour},&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},2,2,60,60,{margin_v},1
Style: Marcus,DejaVu Sans,{size},&H00{marcus_colour},&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},2,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _ass_colour(hex_colour):
    """ASS colours are &HBBGGRR."""
    value = hex_colour.lstrip("#")
    if len(value) != 6:
        return "FFFFFF"
    return f"{value[4:6]}{value[2:4]}{value[0:2]}".upper()


def _timestamp(seconds):
    seconds = max(0.0, seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{int(hours)}:{int(minutes):02d}:{int(secs):02d}.{int(round((secs % 1) * 100)):02d}"


def _wrap(text, width=44):
    """Wrap without ever dropping words: a missing word in a caption is a bug."""
    return "\\N".join(textwrap.wrap(text, width=width) or [text])


def build(timings, width=1920, height=1080, font_size=None):
    """timings: {'segments': [{'start','duration','speaker','text'}...]}"""
    palette = config.branding()["colours"]
    colours = {
        "danny": _ass_colour(palette["amber"]),
        "marcus": _ass_colour(palette["blue"]),
    }
    size = font_size or max(28, int(height * 0.038))
    margin_v = int(height * 0.16) if height > width else int(height * 0.30)
    # The header carries one style per presenter, so emit both with their colour.
    header = HEADER.format(
        width=width, height=height, size=size, outline=max(2, int(size * 0.08)),
        margin_v=margin_v, danny_colour=colours["danny"], marcus_colour=colours["marcus"],
    )

    events = []
    for segment in timings.get("segments", []):
        text = str(segment.get("text", "")).strip()
        if not text:
            continue
        style = "Danny" if segment.get("speaker") == "danny" else "Marcus"
        start = float(segment.get("start", 0))
        end = start + float(segment.get("duration", 0))
        events.append(
            f"Dialogue: 0,{_timestamp(start)},{_timestamp(end)},{style},,0,0,0,,{_wrap(text)}"
        )
    return header + "\n".join(events) + "\n"


def save(timings, path, width=1920, height=1080):
    content = build(timings, width=width, height=height)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)
    return path
