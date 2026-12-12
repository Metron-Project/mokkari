"""Reading list endpoints for ``Session``.

This module provides the following class:

- ReadingListEndpoints: Reading lists and their items.
"""

from __future__ import annotations

__all__ = ["ReadingListEndpoints"]

# Imported at runtime, not only for type checking, so typing.get_type_hints() can
# resolve the detail methods' if_modified_since annotations.
from datetime import datetime  # noqa: TC003
from typing import TYPE_CHECKING, overload

from mokkari.cache import ResourceEndpoint
from mokkari.schemas.reading_list import (
    ReadingListAddItems,
    ReadingListAddItemsResponse,
    ReadingListItem,
    ReadingListItemUpdate,
    ReadingListList,
    ReadingListPost,
    ReadingListRead,
)

if TYPE_CHECKING:
    from mokkari._endpoints._helpers import EndpointHelpers as _Base
else:
    _Base = object


class ReadingListEndpoints(_Base):
    """Reading lists and their items methods of ``Session``.

    A mixin: it relies on the request, cache and validation helpers of ``Session``
    (see ``EndpointHelpers``).

    Every write drops all of the cached reading list entries, not only the list
    written: a list's detail shows the names of the lists before and after it, and
    changing its items changes its modification time.
    """

    # Reading List methods
    @overload
    def reading_list(self, _id: int, if_modified_since: None = None) -> ReadingListRead: ...
    @overload
    def reading_list(self, _id: int, if_modified_since: datetime) -> ReadingListRead | None: ...
    def reading_list(
        self, _id: int, if_modified_since: datetime | None = None
    ) -> ReadingListRead | None:
        """Retrieve detailed information about a reading list by ID.

        Note: This endpoint requires authentication. Users can access:
        - Authenticated users: Public lists + own lists
        - Admin users and "reading list editor" members: Public lists + own lists +
          Metron's lists

        Args:
            _id: The unique identifier for the reading list.
            if_modified_since: Optional datetime for conditional requests. When provided,
                the server may return 304 Not Modified and this method returns ``None``.

        Returns:
            A ReadingListRead object, or ``None`` if the resource has not been modified.

        Raises:
            ApiError: If the reading list is not found or if there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.
        """
        return self._get_resource(
            ResourceEndpoint.READING_LIST, _id, ReadingListRead, if_modified_since
        )

    def reading_lists_list(
        self, params: dict[str, str | int] | None = None
    ) -> list[ReadingListList]:
        """Retrieve a list of reading lists with optional filtering.

        Note: This endpoint requires authentication. Users can access:
        - Authenticated users: Public lists + own lists
        - Admin users and "reading list editor" members: Public lists + own lists +
          Metron's lists

        Args:
            params: Optional dictionary of query parameters for filtering results.
                   Common parameters include:
                   - 'name': Filter by reading list name
                   - 'user': Filter by user ID
                   - 'username': Filter by username
                   - 'is_private': Filter by privacy status (boolean)
                   - 'attribution_source': Filter by attribution source (CBRO, CMRO, CBH, etc.)
                   - 'modified_gt': Filter by modification date (greater than)

        Returns:
            list[ReadingListList]: A list of ReadingListList objects representing reading lists.

        Raises:
            ApiError: If there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.
        """
        return self._list_resources(ResourceEndpoint.READING_LIST, params, ReadingListList)

    def reading_list_items(self, _id: int) -> list[ReadingListItem]:
        """Retrieve a paginated list of items for a specific reading list.

        Note: This endpoint requires authentication.

        Args:
            _id: The unique identifier for the reading list.

        Returns:
            list[ReadingListItem]: A list of ReadingListItem objects representing items
                                   in the reading list.

        Raises:
            ApiError: If the reading list is not found or if there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.
        """
        resp = self._get_results([ResourceEndpoint.READING_LIST, _id, "items"])
        return self._validate_list_response(resp, ReadingListItem)

    def reading_list_post(self, data: ReadingListPost) -> ReadingListRead:
        """Create a reading list owned by the authenticated user.

        Note: This endpoint requires authentication. Only staff can set
        ``attribution_source`` and ``attribution_url``; Metron ignores them for other
        users.

        Args:
            data: ReadingListPost object with the new list's fields. ``name`` is required.

        Returns:
            ReadingListRead: The new reading list.

        Raises:
            ApiError: If the user already has a list with this name and attribution
                source, or if there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.

        Examples:
            >>> session = Session("your-api-token")
            >>> from mokkari.schemas.reading_list import ListType, ReadingListPost
            >>> rl = session.reading_list_post(
            ...     ReadingListPost(name="Secret Wars (2015)", list_type=ListType.EVENT)
            ... )
            >>> print(rl.id)
        """
        return self._handle_write_request(
            "POST", [ResourceEndpoint.READING_LIST], data, ReadingListRead
        )

    def reading_list_patch(self, _id: int, data: ReadingListPost) -> ReadingListRead:
        """Update a reading list.

        Only the fields set on ``data`` are changed.

        Note: This endpoint requires authentication. Users can manage their own lists;
        staff and "reading list editor" members can also manage Metron's lists.

        Args:
            _id: The unique identifier for the reading list.
            data: ReadingListPost object with the fields to change.

        Returns:
            ReadingListRead: The updated reading list.

        Raises:
            ApiError: If the list is not found, the user can't manage it, or there's an
                API error.
            RateLimitError: If the Metron API rate limit has been exceeded.

        Examples:
            >>> session = Session("your-api-token")
            >>> rl = session.reading_list_patch(1, ReadingListPost(is_private=True))
        """
        return self._handle_write_request(
            "PATCH", [ResourceEndpoint.READING_LIST, _id], data, ReadingListRead
        )

    def reading_list_delete(self, _id: int) -> None:
        """Delete a reading list.

        Note: This endpoint requires authentication. Users can manage their own lists;
        staff and "reading list editor" members can also manage Metron's lists.

        Args:
            _id: The unique identifier for the reading list.

        Raises:
            ApiError: If the list is not found, the user can't manage it, or there's an
                API error.
            RateLimitError: If the Metron API rate limit has been exceeded.

        Examples:
            >>> session = Session("your-api-token")
            >>> session.reading_list_delete(1)
        """
        self._send_void("DELETE", [ResourceEndpoint.READING_LIST, _id])

    def reading_list_add_items(
        self, _id: int, data: ReadingListAddItems
    ) -> ReadingListAddItemsResponse:
        """Add issues to a reading list, in the order given.

        Issues already on the list are skipped. If any issue doesn't exist, nothing is
        added.

        Note: This endpoint requires authentication. Users can manage their own lists;
        staff and "reading list editor" members can also manage Metron's lists.

        Args:
            _id: The unique identifier for the reading list.
            data: ReadingListAddItems object with the issue ids and where to add them.

        Returns:
            ReadingListAddItemsResponse: The number of issues added, the ids skipped, and
                the new items.

        Raises:
            ApiError: If the list or an issue is not found, the user can't manage the
                list, or there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.

        Examples:
            >>> session = Session("your-api-token")
            >>> from mokkari.schemas.reading_list import ReadingListAddItems
            >>> result = session.reading_list_add_items(
            ...     1, ReadingListAddItems(issue_ids=[5432, 5433, 6120])
            ... )
            >>> print(f"Added {result.added_count}, skipped {result.skipped_issue_ids}")
        """
        return self._handle_write_request(
            "POST",
            [ResourceEndpoint.READING_LIST, _id, "items", "add"],
            data,
            ReadingListAddItemsResponse,
        )

    def reading_list_update_item(
        self, _id: int, item_pk: int, data: ReadingListItemUpdate
    ) -> ReadingListItem:
        """Move a reading list item and/or change its issue type.

        Note: This endpoint requires authentication. Users can manage their own lists;
        staff and "reading list editor" members can also manage Metron's lists.

        Args:
            _id: The unique identifier for the reading list.
            item_pk: The unique identifier of the reading list item.
            data: ReadingListItemUpdate object with the item's new position and/or issue
                type.

        Returns:
            ReadingListItem: The updated item.

        Raises:
            ApiError: If the list or item is not found, the user can't manage the list,
                or there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.

        Examples:
            >>> session = Session("your-api-token")
            >>> from mokkari.schemas.reading_list import IssueType, ReadingListItemUpdate
            >>> item = session.reading_list_update_item(
            ...     1, 101, ReadingListItemUpdate(order=1, issue_type=IssueType.PROLOGUE)
            ... )
        """
        return self._handle_write_request(
            "PATCH",
            [ResourceEndpoint.READING_LIST, _id, "items", item_pk, "update"],
            data,
            ReadingListItem,
        )

    def reading_list_remove_item(self, _id: int, item_pk: int) -> None:
        """Remove an item from a reading list.

        The remaining items are renumbered 1..n.

        Note: This endpoint requires authentication. Users can manage their own lists;
        staff and "reading list editor" members can also manage Metron's lists.

        Args:
            _id: The unique identifier for the reading list.
            item_pk: The unique identifier of the reading list item to remove.

        Raises:
            ApiError: If the list or item is not found, the user can't manage the list,
                or there's an API error.
            RateLimitError: If the Metron API rate limit has been exceeded.

        Examples:
            >>> session = Session("your-api-token")
            >>> session.reading_list_remove_item(1, 101)
        """
        self._send_void("DELETE", [ResourceEndpoint.READING_LIST, _id, "items", item_pk, "remove"])
