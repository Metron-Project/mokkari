"""Reading List module.

This module provides the following classes:

- AddPosition
- AttributionSource
- IssueType
- ListType
- ReadingListAddItems
- ReadingListAddItemsResponse
- ReadingListIssue
- ReadingListItem
- ReadingListItemIssueType
- ReadingListItemUpdate
- ReadingListList
- ReadingListNav
- ReadingListPost
- ReadingListRead
- ReadingListRemoveItems
- ReadingListRemoveItemsResponse
- ReadingListSetOrder
- ReadingListUpdateItemsResponse
"""

__all__ = [
    "AddPosition",
    "AttributionSource",
    "IssueType",
    "ListType",
    "ReadingListAddItems",
    "ReadingListAddItemsResponse",
    "ReadingListIssue",
    "ReadingListItem",
    "ReadingListItemIssueType",
    "ReadingListItemUpdate",
    "ReadingListList",
    "ReadingListNav",
    "ReadingListPost",
    "ReadingListRead",
    "ReadingListRemoveItems",
    "ReadingListRemoveItemsResponse",
    "ReadingListSetOrder",
    "ReadingListUpdateItemsResponse",
]

from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from datetime import date, datetime
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import (
    BeforeValidator,
    Field,
    HttpUrl,
    TypeAdapter,
    field_validator,
    model_validator,
)

from mokkari.schemas import BaseModel
from mokkari.schemas.issue import BasicSeries
from mokkari.schemas.user import User

_HTTP_URL: TypeAdapter[HttpUrl] = TypeAdapter(HttpUrl)

# The most ids Metron takes in one bulk reading list write. Setting the order takes more
# when the list has more items than this.
MAX_BULK_IDS = 5000

_PositiveId = Annotated[int, Field(gt=0, strict=True)]


def _duplicates(ids: Iterable[int]) -> list[int]:
    """Return the ids that occur more than once, in ascending order."""
    return sorted(pk for pk, count in Counter(ids).items() if count > 1)


class AttributionSource(StrEnum):
    """Enumeration of attribution sources for reading lists.

    Values:

        CBRO: Comic Book Reading Orders
        CMRO: Complete Marvel Reading Orders
        CBH: Comic Book Herald
        CBT: Comic Book Treasury
        MG: Marvel Guides
        HTLC: How To Love Comics
        LOCG: League of ComicGeeks
        OTHER: Other sources
    """

    CBRO = "CBRO"
    CMRO = "CMRO"
    CBH = "CBH"
    CBT = "CBT"
    MG = "MG"
    HTLC = "HTLC"
    LOCG = "LOCG"
    OTHER = "OTHER"


class ListType(StrEnum):
    """Enumeration of reading list types.

    Values:

        CREATOR: Creator
        EVENT: Event
        STORY: Story
        CHARACTERS: Characters
        TEAMS: Teams
        MASTER: Master
    """

    CREATOR = "CREATOR"
    EVENT = "EVENT"
    STORY = "STORY"
    CHARACTERS = "CHARACTERS"
    TEAMS = "TEAMS"
    MASTER = "MASTER"


class IssueType(StrEnum):
    """Enumeration of the types of an issue in a reading list.

    Values:

        PROLOGUE: Prologue
        CORE: Core Issue
        TIE_IN: Tie-In
        EPILOGUE: Epilogue
    """

    PROLOGUE = "PROLOGUE"
    CORE = "CORE"
    TIE_IN = "TIE_IN"
    EPILOGUE = "EPILOGUE"


class AddPosition(StrEnum):
    """Enumeration of where issues added to a reading list go.

    Values:

        END: After the existing items
        BEGINNING: Before the existing items
    """

    END = "end"
    BEGINNING = "beginning"


def _code_from_label(
    enum_class: type[StrEnum], labels: Mapping[str, str] | None = None
) -> Callable[[Any], Any]:
    """Return a before-validator that turns a choice's label into its code.

    Metron's read endpoints return a choice's display label (e.g. "Tie-In") and its
    write endpoints accept the label or the code, so a value read back can be sent
    unchanged. Codes and labels are matched case-insensitively. Any other value is
    passed on unchanged, for the enum to accept or reject.

    Args:
        enum_class: The enum whose members' values are the codes.
        labels: Each code's label, where it isn't the code itself.

    Returns:
        The validator.
    """
    by_name = {member.value.casefold(): member for member in enum_class}
    by_name.update((label.casefold(), enum_class(code)) for code, label in (labels or {}).items())

    def convert(value: Any) -> Any:
        if isinstance(value, str) and not isinstance(value, enum_class):
            return by_name.get(value.strip().casefold(), value)
        return value

    return convert


_ATTRIBUTION_SOURCE_LABELS: Mapping[str, str] = {
    "CBRO": "Comic Book Reading Orders",
    "CMRO": "Complete Marvel Reading Orders",
    "CBH": "Comic Book Herald",
    "CBT": "Comic Book Treasury",
    "MG": "Marvel Guides",
    "HTLC": "How To Love Comics",
    "LOCG": "League of ComicGeeks",
}
_ISSUE_TYPE_LABELS: Mapping[str, str] = {"CORE": "Core Issue", "TIE_IN": "Tie-In"}

# Each list type's label is its code in title case, e.g. "Event".
_ListTypeInput = Annotated[ListType, BeforeValidator(_code_from_label(ListType))]
_AttributionSourceInput = Annotated[
    AttributionSource,
    BeforeValidator(_code_from_label(AttributionSource, _ATTRIBUTION_SOURCE_LABELS)),
]
_IssueTypeInput = Annotated[
    IssueType, BeforeValidator(_code_from_label(IssueType, _ISSUE_TYPE_LABELS))
]


class ReadingListIssue(BaseModel):
    """A data model representing an issue in a reading list (without image and cover_hash).

    Attributes:
        id (int): The unique identifier of the issue.
        series (BasicSeries): The series associated with the issue.
        number (str): The number of the issue.
        cover_date (date): The cover date of the issue.
        store_date (date, optional): The store date of the issue.
        cv_id (int, optional): The Comic Vine ID of the issue.
        gcd_id (int, optional): The Grand Comics Database ID of the issue.
        modified (datetime): The date and time when the issue was last modified.
    """

    id: int
    series: BasicSeries
    number: str
    cover_date: date
    store_date: date | None = None
    cv_id: int | None = None
    gcd_id: int | None = None
    modified: datetime


class ReadingListItem(BaseModel):
    """A data model representing an item in a reading list.

    Attributes:
        id (int): The unique identifier of the reading list item.
        issue (ReadingListIssue): The issue associated with this reading list item.
        order (int, optional): Position of this issue in the reading list.
        issue_type (str): The type of the issue.
    """

    id: int
    issue: ReadingListIssue
    order: int | None = None
    issue_type: str


class ReadingListList(BaseModel):
    """A data model representing a reading list in list view.

    Attributes:
        id (int): The unique identifier of the reading list.
        name (str): The name of the reading list.
        slug (str): The slug for the reading list.
        user (User): The user who owns the reading list.
        list_type (str): The type of the reading list.
        is_private (bool): Whether this list is private (only visible to the owner).
        attribution_source (AttributionSource, optional): Source where this reading list
            information was obtained.
        average_rating (float, optional): The average rating of the reading list.
        rating_count (int): The number of ratings for the reading list.
        modified (datetime): The date and time when the reading list was last modified.
    """

    id: int
    name: str
    slug: str
    user: User
    list_type: str
    is_private: bool = False
    attribution_source: AttributionSource | None = None
    average_rating: float | None = None
    rating_count: int
    modified: datetime

    @field_validator("attribution_source", mode="before")
    @classmethod
    def convert_empty_string_to_none(_cls, v: str | None) -> str | None:  # noqa: N804
        """Convert empty strings to None for attribution_source.

        The API may return an empty string when there is no attribution source,
        but we want to store this as None internally.

        Args:
            v: The value to validate

        Returns:
            None if the value is an empty string, otherwise the original value
        """
        if v == "":
            return None
        return v


class ReadingListNav(BaseModel):
    """A data model representing a minimal reading list reference for previous/next links.

    Attributes:
        id (int): The unique identifier of the reading list.
        name (str): The name of the reading list.
    """

    id: int
    name: str


class ReadingListRead(BaseModel):
    """A data model representing a reading list in detailed view.

    Attributes:
        id (int): The unique identifier of the reading list.
        user (User): The user who owns the reading list.
        name (str): The name of the reading list.
        slug (str): The slug for the reading list.
        desc (str): The description of the reading list.
        image (HttpUrl, optional): The image for the reading list.
        list_type (str): The type of the reading list.
        is_private (bool): Whether this list is private (only visible to the owner).
        attribution_source (str): Source where this reading list information was obtained.
        attribution_url (HttpUrl, optional): URL of the specific page where this reading
            list was obtained.
        previous (ReadingListNav, optional): The previous reading list in the reading order.
        next (ReadingListNav, optional): The next reading list in the reading order.
        average_rating (float): The average rating of the reading list.
        rating_count (int): The number of ratings for the reading list.
        items_url (str): URL to the paginated items endpoint.
        resource_url (str): URL of the reading list resource.
        modified (datetime): The date and time when the reading list was last modified.
    """

    id: int
    user: User
    name: str
    slug: str
    desc: str = ""
    image: HttpUrl | None = None
    list_type: str
    is_private: bool = False
    attribution_source: str
    attribution_url: HttpUrl | None = Field(default=None, max_length=200)
    previous: ReadingListNav | None = None
    next: ReadingListNav | None = None
    average_rating: float | None = None
    rating_count: int
    items_url: str
    resource_url: str
    modified: datetime

    @field_validator("attribution_url", mode="before")
    @classmethod
    def convert_empty_string_to_none(_cls, v: str | None) -> str | None:  # noqa: N804
        """Convert empty strings to None for attribution_url.

        The API may return an empty string when there is no attribution URL,
        but we want to store this as None internally.

        Args:
            v: The value to validate

        Returns:
            None if the value is an empty string, otherwise the original value
        """
        if v == "":
            return None
        return v


class ReadingListPost(BaseModel):
    """A data model representing a reading list to be created or updated.

    The list is owned by the authenticated user. Only staff can set the attribution
    fields; Metron ignores them for other users.

    Attributes:
        name (str, optional): The name of the reading list. Required when creating, and
            can't be blank.
        desc (str, optional): The description of the reading list.
        list_type (ListType, optional): The type of the reading list. Metron defaults
            to EVENT. Its label (e.g. "Event"), as the read models hold it, is
            accepted too.
        is_private (bool, optional): Whether the list is visible only to its owner.
            Metron defaults to False.
        attribution_source (AttributionSource, optional): Source the reading list was
            obtained from. Its label (e.g. "Comic Book Reading Orders") is accepted
            too. An empty string clears it. Staff only.
        attribution_url (str, optional): URL of the page the reading list was
            obtained from. It must be a valid http(s) URL, and is sent as given. An empty
            string clears it. Staff only.
    """

    name: str | None = Field(default=None, min_length=1, max_length=255)
    desc: str | None = None
    list_type: _ListTypeInput | None = None
    is_private: bool | None = None
    attribution_source: _AttributionSourceInput | Literal[""] | None = None
    attribution_url: str | None = Field(default=None, max_length=200)

    @field_validator("attribution_url")
    @classmethod
    def check_attribution_url(_cls, v: str | None) -> str | None:  # noqa: N804
        """Raise an error unless ``attribution_url`` is empty or a valid http(s) URL.

        The URL is checked as an ``HttpUrl`` but kept as given, since ``HttpUrl`` would
        normalize it (e.g. add a trailing slash) before it's sent.

        Args:
            v: The value to validate

        Returns:
            The value, unchanged.
        """
        if v:
            _HTTP_URL.validate_python(v)
        return v


class ReadingListAddItems(BaseModel):
    """A data model representing issues to add to a reading list.

    Issues already on the list are skipped, and an id given more than once is added
    once. If any id doesn't exist, Metron adds nothing.

    Attributes:
        issue_ids (list[int]): The positive ids of the issues to add, in reading order
            (1 to 5,000 of them).
        position (AddPosition): Whether to add them after (the default) or before the
            existing items.
    """

    issue_ids: list[_PositiveId] = Field(min_length=1, max_length=MAX_BULK_IDS)
    position: AddPosition = AddPosition.END


class ReadingListAddItemsResponse(BaseModel):
    """A data model representing the result of adding issues to a reading list.

    Attributes:
        added_count (int): The number of issues added.
        skipped_issue_ids (list[int]): The ids of issues skipped because they were
            already on the list.
        items (list[ReadingListItem]): The items added, whose ids can be passed to
            the item update and remove methods.
    """

    added_count: int
    skipped_issue_ids: list[int]
    items: list[ReadingListItem]


class ReadingListItemUpdate(BaseModel):
    """A data model representing a change to a reading list item.

    At least one field must be set.

    Attributes:
        order (int, optional): The item's new 1-based position. The rest of the list is
            renumbered around it, and a position past the end moves it to the end.
        issue_type (IssueType, optional): The item's issue type. Its label (e.g.
            "Tie-In"), as ``ReadingListItem`` holds it, is accepted too. An empty string
            clears it.
    """

    order: int | None = Field(default=None, ge=1, strict=True)
    issue_type: _IssueTypeInput | Literal[""] | None = None

    @model_validator(mode="after")
    def check_a_field_is_set(self) -> "ReadingListItemUpdate":
        """Raise an error unless ``order`` or ``issue_type`` is set.

        Returns:
            The validated model.

        Raises:
            ValueError: If neither field is set.
        """
        if self.order is None and self.issue_type is None:
            msg = "Provide an order or an issue type."
            raise ValueError(msg)
        return self


class ReadingListSetOrder(BaseModel):
    """A data model representing every item of a reading list, in a new order.

    Metron refuses the order, and changes nothing, unless it names every item of the
    list exactly once, so an order built from an out-of-date read of the list is
    rejected rather than applied.

    Attributes:
        item_ids (list[int]): The ids of all of the list's items (not their issues), each
            once, in the new reading order. Metron takes up to 5,000, or as many as the
            list has items if that's more.
    """

    item_ids: list[_PositiveId] = Field(min_length=1)

    @field_validator("item_ids")
    @classmethod
    def check_no_duplicates(_cls, v: list[int]) -> list[int]:  # noqa: N804
        """Raise an error if an item id is given more than once.

        Args:
            v: The value to validate

        Returns:
            The value, unchanged.

        Raises:
            ValueError: If an id is repeated.
        """
        if duplicates := _duplicates(v):
            msg = f"These item ids are given more than once: {', '.join(map(str, duplicates))}."
            raise ValueError(msg)
        return v


class ReadingListItemIssueType(BaseModel):
    """A data model representing the new issue type of one reading list item.

    A list of these is sent to change several items' issue types at once.

    Attributes:
        id (int): The reading list item's id (not its issue's).
        issue_type (IssueType): The item's issue type. Its label (e.g. "Tie-In"), as
            ``ReadingListItem`` holds it, is accepted too. An empty string clears it.
    """

    id: _PositiveId
    issue_type: _IssueTypeInput | Literal[""]


class ReadingListUpdateItemsResponse(BaseModel):
    """A data model representing the result of changing several items' issue types.

    Attributes:
        updated_count (int): How many items' issue type changed. Items that already had
            the type given don't count.
    """

    updated_count: int


class ReadingListRemoveItems(BaseModel):
    """A data model representing items to remove from a reading list.

    Give exactly one of ``issue_ids`` or ``item_ids``. Ids that match no item of the
    list are skipped, so a request can be retried safely.

    Attributes:
        issue_ids (list[int], optional): Remove the items of these issues (1 to 5,000
            of them).
        item_ids (list[int], optional): Remove these reading list items (1 to 5,000 of
            them).
    """

    issue_ids: list[_PositiveId] | None = Field(default=None, min_length=1, max_length=MAX_BULK_IDS)
    item_ids: list[_PositiveId] | None = Field(default=None, min_length=1, max_length=MAX_BULK_IDS)

    @model_validator(mode="after")
    def check_one_field_is_set(self) -> "ReadingListRemoveItems":
        """Raise an error unless exactly one of ``issue_ids`` or ``item_ids`` is set.

        Returns:
            The validated model.

        Raises:
            ValueError: If neither or both are set.
        """
        if (self.issue_ids is None) == (self.item_ids is None):
            msg = "Provide either issue_ids or item_ids, not both."
            raise ValueError(msg)
        return self


class ReadingListRemoveItemsResponse(BaseModel):
    """A data model representing the result of removing items from a reading list.

    Attributes:
        removed_count (int): The number of items removed.
        skipped_ids (list[int]): The ids given that matched no item of the list, so
            nothing was removed for them.
    """

    removed_count: int
    skipped_ids: list[int]
