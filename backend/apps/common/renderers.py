from collections.abc import Mapping
from typing import Any

from rest_framework.renderers import JSONRenderer


class EnvelopeJSONRenderer(JSONRenderer):
    """Wrap successful payloads as ``{"data": ..., "meta": {...}}`` (SRS §12.1).

    Error responses (status >= 400) are already RFC 9457 problem details and are left as-is.
    Paginators put their metadata on ``response.envelope_meta``.
    """

    def render(
        self,
        data: Any,
        accepted_media_type: str | None = None,
        renderer_context: Mapping[str, Any] | None = None,
    ) -> bytes:
        response = (renderer_context or {}).get("response")
        if response is None or response.status_code >= 400:
            return super().render(data, accepted_media_type, renderer_context)
        if data is None and response.status_code == 204:
            return b""
        meta = getattr(response, "envelope_meta", None) or {}
        return super().render({"data": data, "meta": meta}, accepted_media_type, renderer_context)
