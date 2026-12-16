"""Pinned Plotly CDN reference with a Subresource Integrity (SRI) hash.

The hash is the SHA-384 of the plotly.min.js that ships inside the plotly 5.24.1 Python
package (plotly.js 2.35.2). A browser refuses the script if the CDN returns different bytes.
When you change the version, recompute the hash and update tests/test_security.py.
"""

PLOTLY_JS_VERSION = "2.35.2"
PLOTLY_CDN_URL = f"https://cdn.plot.ly/plotly-{PLOTLY_JS_VERSION}.min.js"
PLOTLY_CDN_SRI = "sha384-cCVCZkAjYNxaYKbM8lsArLznDF/SvMFr1jcZrvOpSTCa0W40ZAdLzHCEulnUa5i7"


def cdn_script_tag():
    """<script> tag for the pinned Plotly build; the browser verifies the integrity hash."""
    return (f'<script src="{PLOTLY_CDN_URL}" integrity="{PLOTLY_CDN_SRI}" '
            f'crossorigin="anonymous" referrerpolicy="no-referrer"></script>')
