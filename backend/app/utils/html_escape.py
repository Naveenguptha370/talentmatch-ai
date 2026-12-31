"""Escape untrusted text for safe rendering inside HTML templates."""
import html


def escape_html(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)
