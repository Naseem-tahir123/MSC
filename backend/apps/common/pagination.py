from rest_framework.pagination import CursorPagination, PageNumberPagination


class PagePagination(PageNumberPagination):
    """Page-based pagination for admin lists (?page=&page_size=, max 100)."""

    page_size_query_param = "page_size"
    max_page_size = 100


class FeedCursorPagination(CursorPagination):
    """Cursor-based pagination for feeds and the ledger (?cursor=)."""

    ordering = "-created_at"
