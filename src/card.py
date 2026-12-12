import html

from src.metadata import get_artwork_metadata
from src.style_model import UNSURE_MESSAGE, is_confident


def _to_percent(value: float) -> int:
    clamped = max(0.0, min(1.0, float(value)))
    return round(clamped * 100)


def _format_style_name(name: str) -> str:
    return html.escape(str(name).replace("_", " "))


def _render_styles_section(styles) -> str:
    if not styles:
        return '<p style="opacity:0.75;margin:0;font-size:14px;">Style predictions unavailable.</p>'

    warning_html = ""
    if not is_confident(styles):
        safe_msg = html.escape(UNSURE_MESSAGE)
        warning_html = (
            f'<p style="margin:0 0 10px 0;padding:8px 10px;border-radius:8px;'
            f'border:1px solid rgba(180,120,0,0.45);background:rgba(180,120,0,0.12);'
            f'font-size:13px;font-weight:600;">{safe_msg}</p>'
        )

    rows = []
    for item in list(styles)[:3]:
        if isinstance(item, dict):
            style_name = item.get("name", "")
            prob = item.get("confidence", 0.0)
        else:
            style_name, prob = item

        safe_name = _format_style_name(style_name)
        percent = _to_percent(prob)
        rows.append(
            f"""
            <div style="margin-bottom:10px;">
              <div style="display:flex;justify-content:space-between;gap:8px;font-size:14px;margin-bottom:4px;">
                <span style="font-weight:600;">{safe_name}</span>
                <span style="opacity:0.75;">{percent}%</span>
              </div>
              <div style="height:8px;background:rgba(128,128,128,0.22);border-radius:999px;overflow:hidden;">
                <div style="height:100%;width:{percent}%;background:currentColor;opacity:0.8;border-radius:999px;"></div>
              </div>
            </div>
            """
        )
    return warning_html + "".join(rows)


def _render_metadata_section(index, similarity=None, match_error=None) -> str:
    if match_error is not None:
        safe_err = html.escape(str(match_error))
        return f"""
        <p style="font-weight:600;margin:0 0 4px 0;font-size:15px;">Artwork Matching Unavailable</p>
        <p style="opacity:0.75;margin:0;font-size:14px;">{safe_err}</p>
        """

    if index is None:
        return """
        <p style="font-weight:600;margin:0 0 4px 0;font-size:15px;">Not found in the dataset</p>
        <p style="opacity:0.75;margin:0;font-size:14px;">
          No matching artwork was found above the similarity threshold.
        </p>
        """

    try:
        metadata = get_artwork_metadata(int(index))
    except (FileNotFoundError, ValueError) as exc:
        safe_err = html.escape(str(exc))
        return f"""
        <p style="font-weight:600;margin:0 0 4px 0;font-size:15px;">Metadata Unavailable</p>
        <p style="opacity:0.75;margin:0;font-size:14px;">{safe_err}</p>
        """

    if metadata is None:
        return """
        <p style="font-weight:600;margin:0 0 4px 0;font-size:15px;">Not found in the dataset</p>
        <p style="opacity:0.75;margin:0;font-size:14px;">
          No matching artwork metadata was found for the returned index.
        </p>
        """

    title = html.escape(metadata["title"] or "Untitled Artwork")
    style_display = (
        str(metadata["style"]).replace("_", " ") if metadata.get("style") else None
    )
    fields = [
        ("Artist", metadata.get("artist")),
        ("Style", style_display),
        ("Genre", metadata.get("genre")),
        ("Date", metadata.get("year")),
    ]

    similarity_badge = ""
    if similarity is not None:
        sim_percent = _to_percent(similarity)
        similarity_badge = (
            f'<span style="font-size:13px;font-weight:600;padding:3px 9px;border-radius:999px;'
            f'border:1px solid rgba(128,128,128,0.35);white-space:nowrap;">'
            f"{sim_percent}% match</span>"
        )

    meta_rows = []
    for label, value in fields:
        if value:
            safe_val = html.escape(str(value))
            meta_rows.append(
                f"""
                <div style="display:flex;justify-content:space-between;gap:12px;padding:4px 0;font-size:14px;">
                  <span style="opacity:0.75;">{label}</span>
                  <span style="font-weight:600;text-align:right;">{safe_val}</span>
                </div>
                """
            )

    details_html = (
        f'<div style="border-top:1px solid rgba(128,128,128,0.22);margin-top:10px;padding-top:8px;">'
        f'{"".join(meta_rows)}</div>'
        if meta_rows
        else ""
    )

    return f"""
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">
      <p style="font-size:16px;font-weight:700;margin:0;flex:1;min-width:160px;">{title}</p>
      {similarity_badge}
    </div>
    {details_html}
    """


def make_card(index, styles, similarity=None, match_error=None) -> str:
    """Render a theme-compatible HTML card with top-3 styles and matched artwork metadata."""
    styles_html = _render_styles_section(styles)
    metadata_html = _render_metadata_section(
        index, similarity=similarity, match_error=match_error
    )

    return f"""
    <div style="padding:16px;border-radius:12px;border:1px solid rgba(128,128,128,0.25);background:rgba(128,128,128,0.06);font-family:system-ui,-apple-system,sans-serif;line-height:1.4;">
      <div style="margin-bottom:12px;padding:14px;border-radius:10px;border:1px solid rgba(128,128,128,0.2);background:rgba(128,128,128,0.05);">
        <h4 style="margin:0 0 10px 0;font-size:15px;">Artwork Information</h4>
        {metadata_html}
      </div>

      <div style="padding:14px;border-radius:10px;border:1px solid rgba(128,128,128,0.2);background:rgba(128,128,128,0.05);">
        <h4 style="margin:0 0 10px 0;font-size:15px;">Top 3 Art Style Predictions</h4>
        {styles_html}
      </div>
    </div>
    """
