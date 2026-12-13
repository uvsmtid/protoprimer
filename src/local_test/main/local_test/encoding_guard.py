"""
Fail on text I/O without an explicit `encoding` (CI sets `PYTHONWARNDEFAULTENCODING`): the defaults depend on the platform.
"""

from __future__ import annotations

# Third-party modules which call text I/O without `encoding` (we cannot fix them; the versions are pinned):
ignored_module_names = [
    "stevedore",
]

# Text mode of `subprocess` (decoded as the child writes it): the message differs from `open` by the trailing `.`:
ignored_message_patterns = [
    r"'encoding' argument not specified\.",
]


def compose_filter_warnings(
    module_names: list[str],
    message_patterns: list[str],
) -> list[str]:
    """
    Composes `filterwarnings` entries (later entries take precedence): `error` first, then `ignore` for the exceptions.
    """

    filter_lines = ["error::EncodingWarning"]
    for module_name in module_names:
        filter_lines.append(rf"ignore::EncodingWarning:{module_name}(\.|$)")
    for message_pattern in message_patterns:
        filter_lines.append(f"ignore:{message_pattern}:EncodingWarning")
    return filter_lines
