from typing import Any

from rest_framework.pagination import CursorPagination, PageNumberPagination
from rest_framework.response import Response


class PagePagination(PageNumberPagination):
    """Page-based pagination for admin lists (?page=&page_size=, max 100).

    The page items become ``data``; counts go to the envelope's ``meta``.
    """

    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data: Any) -> Response:
        assert self.page is not None and self.request is not None
        response = Response(data)
        response.envelope_meta = {  # type: ignore[attr-defined]
            "page": self.page.number,
            "page_size": self.get_page_size(self.request),
            "total": self.page.paginator.count,
            "total_pages": self.page.paginator.num_pages,
        }
        return response

    def get_paginated_response_schema(self, schema: dict[str, Any]) -> dict[str, Any]:
        return schema


class FeedCursorPagination(CursorPagination):
    """Cursor-based pagination for feeds and the ledger (?cursor=)."""

    ordering = "-created_at"

    def get_paginated_response(self, data: Any) -> Response:
        response = Response(data)
        response.envelope_meta = {  # type: ignore[attr-defined]
            "next": self.get_next_link(),
            "previous": self.get_previous_link(),
        }
        return response

    def get_paginated_response_schema(self, schema: dict[str, Any]) -> dict[str, Any]:
        return schema
