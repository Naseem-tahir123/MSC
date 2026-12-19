"""drf-spectacular integration: auth scheme and the response envelope in the OpenAPI schema."""

from typing import Any

from drf_spectacular.authentication import SessionScheme


class EnvelopeSessionScheme(SessionScheme):
    target_class = "apps.common.authentication.SessionAuthentication"


def wrap_in_envelope(result: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
    """Postprocessing hook: document 2xx JSON bodies as ``{"data": ..., "meta": {...}}``."""
    for path_item in result.get("paths", {}).values():
        for operation in path_item.values():
            for code, response in operation.get("responses", {}).items():
                if not str(code).startswith("2"):
                    continue
                for media in response.get("content", {}).values():
                    if "schema" in media:
                        media["schema"] = {
                            "type": "object",
                            "properties": {
                                "data": media["schema"],
                                "meta": {"type": "object"},
                            },
                            "required": ["data", "meta"],
                        }
    return result
