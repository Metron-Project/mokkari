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
- ReadingListItemUpdate
- ReadingListList
- ReadingListNav
- ReadingListPost
- ReadingListRead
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
    "ReadingListItemUpdate",
    "ReadingListList",
    "ReadingListNav",
    "ReadingListPost",
    "ReadingListRead",
]

from collections.abc import Callable, Mapping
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

    issue_ids: list[Annotated[int, Field(gt=0, strict=True)]] = Field(min_length=1, max_length=5000)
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
