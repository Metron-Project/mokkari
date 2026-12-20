"""Tests for the reading list module."""

from datetime import date, datetime

import pytest
from pydantic import ValidationError

from mokkari.schemas.reading_list import (
    AddPosition,
    AttributionSource,
    IssueType,
    ListType,
    ReadingListAddItems,
    ReadingListAddItemsResponse,
    ReadingListIssue,
    ReadingListItem,
    ReadingListItemIssueType,
    ReadingListItemUpdate,
    ReadingListList,
    ReadingListNav,
    ReadingListPost,
    ReadingListRead,
    ReadingListRemoveItems,
    ReadingListRemoveItemsResponse,
    ReadingListSetOrder,
    ReadingListUpdateItemsResponse,
    User,
)


# Test fixtures
@pytest.fixture
def user_data():
    """Sample user data."""
    return {"id": 1, "username": "testuser"}


@pytest.fixture
def basic_series_data():
    """Sample basic series data."""
    return {"id": 1, "name": "Batman", "volume": 1, "year_began": 1940}


@pytest.fixture
def reading_list_issue_data(basic_series_data):
    """Sample reading list issue data."""
    return {
        "id": 1,
        "series": basic_series_data,
        "number": "1",
        "cover_date": "2023-01-01",
        "store_date": "2022-12-15",
        "cv_id": 123456,
        "gcd_id": 654321,
        "modified": "2023-01-01T12:00:00Z",
    }


@pytest.fixture
def reading_list_item_data(reading_list_issue_data):
    """Sample reading list item data."""
    return {"id": 1, "issue": reading_list_issue_data, "order": 1, "issue_type": "issue"}


@pytest.fixture
def reading_list_list_data(user_data):
    """Sample reading list list data."""
    return {
        "id": 1,
        "name": "My Reading List",
        "slug": "my-reading-list",
        "user": user_data,
        "list_type": "event",
        "is_private": False,
        "attribution_source": "CBRO",
        "average_rating": 4.5,
        "rating_count": 10,
        "modified": "2023-01-01T12:00:00Z",
    }


@pytest.fixture
def reading_list_read_data(user_data):
    """Sample reading list read data."""
    return {
        "id": 1,
        "user": user_data,
        "name": "My Reading List",
        "slug": "my-reading-list",
        "desc": "A test reading list",
        "image": "https://static.metron.cloud/media/reading_list/1/cover.jpg",
        "list_type": "event",
        "is_private": False,
        "attribution_source": "CBRO",
        "attribution_url": "https://example.com/reading-list",
        "average_rating": 4.5,
        "rating_count": 10,
        "items_url": "https://api.example.com/reading_list/1/items/",
        "resource_url": "https://api.example.com/reading_list/1/",
        "modified": "2023-01-01T12:00:00Z",
    }


# User model tests
def test_user_creation(user_data):
    """Test creating a User with required data."""
    user = User(**user_data)
    assert user.id == 1
    assert user.username == "testuser"


def test_user_validation_missing_required_fields():
    """Test User validation with missing required fields."""
    with pytest.raises(ValidationError) as exc_info:
        User.model_validate({"id": 1})  # Missing username
    assert "username" in str(exc_info.value)

    with pytest.raises(ValidationError) as exc_info:
        User.model_validate({"username": "testuser"})  # Missing id
    assert "id" in str(exc_info.value)


# AttributionSource enum tests
def test_attribution_source_enum():
    """Test AttributionSource enum values."""
    assert AttributionSource.CBRO == "CBRO"
    assert AttributionSource.CMRO == "CMRO"
    assert AttributionSource.CBH == "CBH"
    assert AttributionSource.CBT == "CBT"
    assert AttributionSource.MG == "MG"
    assert AttributionSource.HTLC == "HTLC"
    assert AttributionSource.LOCG == "LOCG"
    assert AttributionSource.OTHER == "OTHER"
    assert str(AttributionSource.CBRO) == "CBRO"
    assert f"{AttributionSource.CBRO}" == "CBRO"


def test_list_type_enum():
    """Test ListType enum values."""
    assert ListType.CREATOR == "CREATOR"
    assert ListType.EVENT == "EVENT"
    assert ListType.STORY == "STORY"
    assert ListType.CHARACTERS == "CHARACTERS"
    assert ListType.TEAMS == "TEAMS"
    assert ListType.MASTER == "MASTER"
    assert str(ListType.EVENT) == "EVENT"
    assert f"{ListType.EVENT}" == "EVENT"


# ReadingListIssue model tests
def test_reading_list_issue_creation(reading_list_issue_data):
    """Test creating a ReadingListIssue with all fields."""
    issue = ReadingListIssue(**reading_list_issue_data)
    assert issue.id == 1
    assert issue.series.name == "Batman"
    assert issue.number == "1"
    assert isinstance(issue.cover_date, date)
    assert isinstance(issue.store_date, date)
    assert issue.cv_id == 123456
    assert issue.gcd_id == 654321
    assert isinstance(issue.modified, datetime)


def test_reading_list_issue_creation_minimal(basic_series_data):
    """Test creating a ReadingListIssue with minimal required data."""
    data = {
        "id": 1,
        "series": basic_series_data,
        "number": "1",
        "cover_date": "2023-01-01",
        "modified": "2023-01-01T12:00:00Z",
    }
    issue = ReadingListIssue(**data)
    assert issue.id == 1
    assert issue.store_date is None
    assert issue.cv_id is None
    assert issue.gcd_id is None


def test_reading_list_issue_validation_missing_fields(basic_series_data):
    """Test ReadingListIssue validation with missing required fields."""
    with pytest.raises(ValidationError):
        ReadingListIssue.model_validate(
            {
                "id": 1,
                "series": basic_series_data,
                "number": "1",
                "modified": "2023-01-01T12:00:00Z",
            }
        )  # Missing cover_date


# ReadingListItem model tests
def test_reading_list_item_creation(reading_list_item_data):
    """Test creating a ReadingListItem with all fields."""
    item = ReadingListItem(**reading_list_item_data)
    assert item.id == 1
    assert isinstance(item.issue, ReadingListIssue)
    assert item.issue.number == "1"
    assert item.order == 1


def test_reading_list_item_creation_minimal(reading_list_issue_data):
    """Test creating a ReadingListItem with minimal required data."""
    data = {"id": 1, "issue": reading_list_issue_data, "issue_type": "issue"}
    item = ReadingListItem(**data)
    assert item.id == 1
    assert item.order is None


def test_reading_list_item_validation_missing_issue():
    """Test ReadingListItem validation with missing issue."""
    with pytest.raises(ValidationError) as exc_info:
        ReadingListItem.model_validate({"id": 1, "issue_type": "issue"})  # Missing issue
    assert "issue" in str(exc_info.value)


def test_reading_list_item_validation_missing_issue_type(reading_list_issue_data):
    """Test ReadingListItem validation with missing issue_type."""
    with pytest.raises(ValidationError) as exc_info:
        ReadingListItem.model_validate(
            {"id": 1, "issue": reading_list_issue_data}
        )  # Missing issue_type
    assert "issue_type" in str(exc_info.value)


def test_reading_list_item_empty_issue_type(reading_list_issue_data):
    """Test ReadingListItem accepts empty string for issue_type.

    The API may return an empty string for issue_type, so we verify
    that it's accepted by the model.
    """
    data = {"id": 1, "issue": reading_list_issue_data, "issue_type": ""}
    item = ReadingListItem(**data)
    assert item.id == 1
    assert item.issue_type == ""


def test_reading_list_item_various_issue_types(reading_list_issue_data):
    """Test ReadingListItem with various issue_type values."""
    issue_types = ["issue", "annual", "hardcover", "trade paperback", "digital"]
    for issue_type in issue_types:
        data = {"id": 1, "issue": reading_list_issue_data, "issue_type": issue_type}
        item = ReadingListItem(**data)
        assert item.issue_type == issue_type


# ReadingListList model tests
def test_reading_list_list_creation(reading_list_list_data):
    """Test creating a ReadingListList with all fields."""
    reading_list = ReadingListList(**reading_list_list_data)
    assert reading_list.id == 1
    assert reading_list.name == "My Reading List"
    assert reading_list.slug == "my-reading-list"
    assert isinstance(reading_list.user, User)
    assert reading_list.user.username == "testuser"
    assert reading_list.list_type == "event"
    assert reading_list.is_private is False
    assert reading_list.attribution_source == AttributionSource.CBRO
    assert isinstance(reading_list.modified, datetime)


def test_reading_list_list_creation_minimal(user_data):
    """Test creating a ReadingListList with minimal required data."""
    data = {
        "id": 1,
        "name": "My Reading List",
        "slug": "my-reading-list",
        "user": user_data,
        "list_type": "event",
        "average_rating": 0.0,
        "rating_count": 0,
        "modified": "2023-01-01T12:00:00Z",
    }
    reading_list = ReadingListList(**data)
    assert reading_list.id == 1
    assert reading_list.is_private is False
    assert reading_list.attribution_source is None


def test_reading_list_list_validation_missing_fields():
    """Test ReadingListList validation with missing required fields."""
    with pytest.raises(ValidationError) as exc_info:
        ReadingListList.model_validate({"id": 1, "name": "Test"})  # Missing slug, user, modified
    error_str = str(exc_info.value)
    assert "slug" in error_str
    assert "user" in error_str
    assert "modified" in error_str


# ReadingListRead model tests
def test_reading_list_read_creation(reading_list_read_data):
    """Test creating a ReadingListRead with all fields."""
    reading_list = ReadingListRead(**reading_list_read_data)
    assert reading_list.id == 1
    assert isinstance(reading_list.user, User)
    assert reading_list.name == "My Reading List"
    assert reading_list.slug == "my-reading-list"
    assert reading_list.desc == "A test reading list"
    assert str(reading_list.image) == "https://static.metron.cloud/media/reading_list/1/cover.jpg"
    assert reading_list.list_type == "event"
    assert reading_list.is_private is False
    assert reading_list.attribution_source == "CBRO"
    assert str(reading_list.attribution_url) == "https://example.com/reading-list"
    assert reading_list.previous is None
    assert reading_list.next is None
    assert reading_list.items_url == "https://api.example.com/reading_list/1/items/"
    assert reading_list.resource_url == "https://api.example.com/reading_list/1/"
    assert isinstance(reading_list.modified, datetime)


def test_reading_list_read_with_previous_and_next(reading_list_read_data):
    """Test creating a ReadingListRead with previous and next reading order links."""
    data = {
        **reading_list_read_data,
        "previous": {"id": 2, "name": "Batgirl: Mother"},
        "next": {"id": 3, "name": "Batgirl: The Book of Shiva"},
    }
    reading_list = ReadingListRead(**data)
    assert isinstance(reading_list.previous, ReadingListNav)
    assert reading_list.previous.id == 2
    assert reading_list.previous.name == "Batgirl: Mother"
    assert isinstance(reading_list.next, ReadingListNav)
    assert reading_list.next.id == 3
    assert reading_list.next.name == "Batgirl: The Book of Shiva"


def test_reading_list_read_creation_minimal(user_data):
    """Test creating a ReadingListRead with minimal required data."""
    data = {
        "id": 1,
        "user": user_data,
        "name": "My Reading List",
        "slug": "my-reading-list",
        "list_type": "event",
        "attribution_source": "CBRO",
        "average_rating": 0.0,
        "rating_count": 0,
        "items_url": "https://api.example.com/reading_list/1/items/",
        "resource_url": "https://api.example.com/reading_list/1/",
        "modified": "2023-01-01T12:00:00Z",
    }
    reading_list = ReadingListRead(**data)
    assert reading_list.id == 1
    assert reading_list.desc == ""
    assert reading_list.image is None
    assert reading_list.is_private is False
    assert reading_list.attribution_url is None


def test_reading_list_read_validation_missing_fields():
    """Test ReadingListRead validation with missing required fields."""
    with pytest.raises(ValidationError) as exc_info:
        ReadingListRead.model_validate(
            {"id": 1, "name": "Test"}
        )  # Missing multiple required fields
    error_str = str(exc_info.value)
    assert "user" in error_str
    assert "slug" in error_str
    assert "attribution_source" in error_str
    assert "items_url" in error_str
    assert "resource_url" in error_str
    assert "modified" in error_str


def test_reading_list_read_invalid_url():
    """Test ReadingListRead validation with invalid attribution URL."""
    data = {
        "id": 1,
        "user": {"id": 1, "username": "testuser"},
        "name": "My Reading List",
        "slug": "my-reading-list",
        "list_type": "event",
        "attribution_source": "CBRO",
        "attribution_url": "not_a_valid_url",
        "average_rating": 0.0,
        "rating_count": 0,
        "items_url": "https://api.example.com/reading_list/1/items/",
        "resource_url": "https://api.example.com/reading_list/1/",
        "modified": "2023-01-01T12:00:00Z",
    }
    with pytest.raises(ValidationError):
        ReadingListRead(**data)


def test_reading_list_read_empty_attribution_source(user_data):
    """Test ReadingListRead accepts empty string for attribution_source.

    Since attribution_source is a plain str field (not an enum) in ReadingListRead,
    empty strings should be valid.
    """
    data = {
        "id": 175,
        "user": user_data,
        "name": "Star Wars: Crimson Reign",
        "slug": "star-wars-crimson-reign",
        "list_type": "event",
        "attribution_source": "",
        "average_rating": 0.0,
        "rating_count": 0,
        "items_url": "https://api.example.com/reading_list/175/items/",
        "resource_url": "https://api.example.com/reading_list/175/",
        "modified": "2025-12-13T00:44:51.789220-05:00",
    }
    reading_list = ReadingListRead(**data)
    assert reading_list.id == 175
    assert reading_list.attribution_source == ""


def test_reading_list_no_average_rating(user_data):
    """Test ReadingListRead accepts None for average rating.

    If there are no ratings the average rating is None.
    """
    data = {
        "id": 175,
        "user": user_data,
        "name": "Star Wars: Crimson Reign",
        "slug": "star-wars-crimson-reign",
        "list_type": "event",
        "attribution_source": "",
        "average_rating": None,
        "rating_count": 0,
        "items_url": "https://api.example.com/reading_list/175/items/",
        "resource_url": "https://api.example.com/reading_list/175/",
        "modified": "2025-12-13T00:44:51.789220-05:00",
    }
    reading_list = ReadingListRead(**data)
    assert reading_list.id == 175
    assert reading_list.average_rating is None


def test_reading_list_read_empty_attribution_url(user_data):
    """Test that empty string attribution_url is converted to None.

    This handles the case where the API returns an empty string instead of null
    for the attribution_url field.
    """
    data = {
        "id": 197,
        "user": user_data,
        "name": "Test Reading List",
        "slug": "test-reading-list",
        "list_type": "event",
        "attribution_source": "CBRO",
        "attribution_url": "",
        "average_rating": 0.0,
        "rating_count": 0,
        "items_url": "https://api.example.com/reading_list/197/items/",
        "resource_url": "https://api.example.com/reading_list/197/",
        "modified": "2025-12-30T12:00:00Z",
    }
    reading_list = ReadingListRead(**data)
    assert reading_list.id == 197
    assert reading_list.attribution_url is None


# Edge cases and integration tests
def test_private_reading_list(user_data):
    """Test creating a private reading list."""
    data = {
        "id": 1,
        "name": "My Private List",
        "slug": "my-private-list",
        "user": user_data,
        "list_type": "event",
        "is_private": True,
        "average_rating": 0.0,
        "rating_count": 0,
        "modified": "2023-01-01T12:00:00Z",
    }
    reading_list = ReadingListList(**data)
    assert reading_list.is_private is True


def test_reading_list_with_different_attribution_sources(user_data):
    """Test creating reading lists with different attribution sources."""
    sources = ["CBRO", "CMRO", "CBH", "CBT", "MG", "HTLC", "LOCG", "OTHER"]
    for source in sources:
        data = {
            "id": 1,
            "name": "Test List",
            "slug": "test-list",
            "user": user_data,
            "list_type": "event",
            "attribution_source": source,
            "average_rating": 0.0,
            "rating_count": 0,
            "modified": "2023-01-01T12:00:00Z",
        }
        reading_list = ReadingListList(**data)
        assert reading_list.attribution_source is not None
        assert reading_list.attribution_source.value == source


def test_reading_list_list_empty_attribution_source(user_data):
    """Test that empty string attribution_source is converted to None.

    This handles the case where the API returns an empty string instead of null
    for the attribution_source field.
    """
    data = {
        "id": 175,
        "name": "Star Wars: Crimson Reign",
        "slug": "star-wars-crimson-reign",
        "user": user_data,
        "list_type": "event",
        "is_private": False,
        "attribution_source": "",
        "average_rating": 0.0,
        "rating_count": 0,
        "modified": "2025-12-13T00:44:51.789220-05:00",
    }
    reading_list = ReadingListList(**data)
    assert reading_list.id == 175
    assert reading_list.name == "Star Wars: Crimson Reign"
    assert reading_list.attribution_source is None


def test_reading_list_list_invalid_attribution_source(user_data):
    """Test that invalid attribution sources raise ValidationError."""
    data = {
        "id": 1,
        "name": "Test List",
        "slug": "test-list",
        "user": user_data,
        "list_type": "event",
        "attribution_source": "INVALID",
        "average_rating": 0.0,
        "rating_count": 0,
        "modified": "2023-01-01T12:00:00Z",
    }
    with pytest.raises(ValidationError) as exc_info:
        ReadingListList(**data)
    assert "attribution_source" in str(exc_info.value)


def test_reading_list_list_no_average_rating(user_data):
    """Test ReadingListList accepts None for average rating.

    If there are no ratings the average rating is None.
    """
    data = {
        "id": 175,
        "name": "Star Wars: Crimson Reign",
        "slug": "star-wars-crimson-reign",
        "user": user_data,
        "list_type": "event",
        "is_private": False,
        "attribution_source": "",
        "average_rating": None,
        "rating_count": 0,
        "modified": "2025-12-13T00:44:51.789220-05:00",
    }
    reading_list = ReadingListList(**data)
    assert reading_list.id == 175
    assert reading_list.average_rating is None


# Write models
def test_issue_type_enum():
    """Test IssueType enum values."""
    assert [t.value for t in IssueType] == ["PROLOGUE", "CORE", "TIE_IN", "EPILOGUE"]


def test_reading_list_post_defaults():
    """Every ReadingListPost field is optional, so it can be used for a partial update."""
    post = ReadingListPost()
    assert post.model_dump() == {
        "name": None,
        "desc": None,
        "list_type": None,
        "is_private": None,
        "attribution_source": None,
        "attribution_url": None,
    }


def test_reading_list_post_accepts_codes():
    """ReadingListPost converts codes to their enums."""
    post = ReadingListPost.model_validate(
        {"name": "List", "list_type": "STORY", "attribution_source": "CMRO"}
    )
    assert post.list_type is ListType.STORY
    assert post.attribution_source is AttributionSource.CMRO


@pytest.mark.parametrize(
    ("fields", "field", "expected"),
    [
        ({"list_type": "Event"}, "list_type", ListType.EVENT),
        ({"list_type": "characters"}, "list_type", ListType.CHARACTERS),
        (
            {"attribution_source": "Comic Book Reading Orders"},
            "attribution_source",
            AttributionSource.CBRO,
        ),
        (
            {"attribution_source": "league of comicgeeks"},
            "attribution_source",
            AttributionSource.LOCG,
        ),
        ({"attribution_source": "cmro"}, "attribution_source", AttributionSource.CMRO),
        ({"attribution_source": "Other"}, "attribution_source", AttributionSource.OTHER),
    ],
)
def test_reading_list_post_accepts_labels(fields, field, expected):
    """Labels, as the read models hold them, and codes in any case are accepted."""
    post = ReadingListPost.model_validate(fields)
    assert getattr(post, field) is expected


def test_reading_list_post_accepts_list_type_read_back(reading_list_read_data):
    """A list type read from Metron can be sent back."""
    read = ReadingListRead(**{**reading_list_read_data, "list_type": "Event"})
    post = ReadingListPost.model_validate({"list_type": read.list_type})
    assert post.list_type is ListType.EVENT


def test_reading_list_post_accepts_empty_attribution():
    """An empty attribution source or URL is kept, so it can clear the field."""
    post = ReadingListPost(attribution_source="", attribution_url="")
    assert post.attribution_source == ""
    assert post.attribution_url == ""


@pytest.mark.parametrize(
    "fields",
    [
        {"list_type": "INVALID"},
        {"attribution_source": "INVALID"},
        {"attribution_url": "not a url"},
        {"attribution_url": "ftp://example.com/list"},
        {"attribution_url": "https://example.com/" + "x" * 200},
        {"name": "x" * 256},
        {"name": ""},
        {"name": "   "},
    ],
)
def test_reading_list_post_invalid(fields):
    """Test ReadingListPost rejects invalid values."""
    with pytest.raises(ValidationError):
        ReadingListPost(**fields)


def test_reading_list_add_items_defaults():
    """Issues are added at the end by default."""
    data = ReadingListAddItems(issue_ids=[1, 2])
    assert data.position is AddPosition.END


def test_reading_list_post_keeps_attribution_url_as_given():
    """A valid attribution URL isn't normalized, so Metron stores what was given."""
    post = ReadingListPost(attribution_url="https://Example.com")
    assert post.attribution_url == "https://Example.com"


@pytest.mark.parametrize(
    "issue_ids", [[], list(range(1, 5002)), [1, 0], [-5], [True], ["5"], [1.0]]
)
def test_reading_list_add_items_invalid_ids(issue_ids):
    """Between 1 and 5,000 issue ids, all positive, can be added at once."""
    with pytest.raises(ValidationError):
        ReadingListAddItems(issue_ids=issue_ids)


def test_reading_list_add_items_response(reading_list_item_data):
    """Test ReadingListAddItemsResponse parses the new items."""
    resp = ReadingListAddItemsResponse(
        added_count=1, skipped_issue_ids=[7], items=[reading_list_item_data]
    )
    assert resp.added_count == 1
    assert resp.skipped_issue_ids == [7]
    assert isinstance(resp.items[0], ReadingListItem)


def test_reading_list_item_update():
    """Test ReadingListItemUpdate with either or both fields."""
    assert ReadingListItemUpdate(order=2).order == 2
    update = ReadingListItemUpdate.model_validate({"issue_type": "TIE_IN"})
    assert update.issue_type is IssueType.TIE_IN
    assert ReadingListItemUpdate(issue_type="").issue_type == ""


@pytest.mark.parametrize(
    ("issue_type", "expected"),
    [
        ("Prologue", IssueType.PROLOGUE),
        ("Core Issue", IssueType.CORE),
        ("Tie-In", IssueType.TIE_IN),
        ("tie_in", IssueType.TIE_IN),
        ("EPILOGUE", IssueType.EPILOGUE),
    ],
)
def test_reading_list_item_update_accepts_labels(issue_type, expected):
    """Issue type labels, as ReadingListItem holds them, and codes in any case work."""
    update = ReadingListItemUpdate.model_validate({"issue_type": issue_type})
    assert update.issue_type is expected


def test_reading_list_item_update_accepts_issue_type_read_back(reading_list_item_data):
    """An item's issue type read from Metron can be sent back."""
    item = ReadingListItem(**{**reading_list_item_data, "issue_type": "Tie-In"})
    update = ReadingListItemUpdate.model_validate({"issue_type": item.issue_type})
    assert update.issue_type is IssueType.TIE_IN


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"order": 0},
        {"order": True},
        {"order": "2"},
        {"issue_type": "INVALID"},
    ],
)
def test_reading_list_item_update_invalid(fields):
    """An item update needs a field, a positive order and a valid issue type."""
    with pytest.raises(ValidationError):
        ReadingListItemUpdate(**fields)


def test_reading_list_set_order():
    """An order keeps the item ids as given."""
    assert ReadingListSetOrder(item_ids=[3, 1, 2]).item_ids == [3, 1, 2]


def test_reading_list_set_order_allows_more_than_5000():
    """Metron takes more ids than the usual cap when the list is that long."""
    assert len(ReadingListSetOrder(item_ids=list(range(1, 6002))).item_ids) == 6001


@pytest.mark.parametrize(
    "item_ids",
    [
        pytest.param([], id="empty"),
        pytest.param([1, 2, 1], id="duplicate"),
        pytest.param([0], id="zero"),
        pytest.param(["5"], id="string"),
        pytest.param([True], id="bool"),
    ],
)
def test_reading_list_set_order_invalid(item_ids):
    """An empty order, a repeated id or an id that isn't a positive int is rejected."""
    with pytest.raises(ValidationError):
        ReadingListSetOrder(item_ids=item_ids)


@pytest.mark.parametrize(
    ("issue_type", "expected"),
    [
        (IssueType.CORE, IssueType.CORE),
        ("Core Issue", IssueType.CORE),
        ("tie_in", IssueType.TIE_IN),
        ("", ""),
    ],
)
def test_reading_list_item_issue_type(issue_type, expected):
    """An issue type takes a code, a label or an empty string."""
    assert ReadingListItemIssueType(id=1, issue_type=issue_type).issue_type == expected


@pytest.mark.parametrize(
    "fields",
    [
        pytest.param({"issue_type": IssueType.CORE}, id="no-id"),
        pytest.param({"id": 1}, id="no-issue-type"),
        pytest.param({"id": 0, "issue_type": IssueType.CORE}, id="zero-id"),
        pytest.param({"id": 1, "issue_type": "Bogus"}, id="bad-issue-type"),
    ],
)
def test_reading_list_item_issue_type_invalid(fields):
    """An entry needs a positive id and a valid issue type."""
    with pytest.raises(ValidationError):
        ReadingListItemIssueType(**fields)


def test_reading_list_update_items_response():
    """The bulk update response holds the count of items changed."""
    assert ReadingListUpdateItemsResponse(updated_count=3).updated_count == 3


@pytest.mark.parametrize(
    "fields",
    [
        pytest.param({}, id="neither"),
        pytest.param({"issue_ids": [1], "item_ids": [2]}, id="both"),
        pytest.param({"issue_ids": []}, id="empty"),
        pytest.param({"item_ids": list(range(1, 5002))}, id="too-many"),
        pytest.param({"item_ids": [-1]}, id="negative"),
    ],
)
def test_reading_list_remove_items_invalid(fields):
    """Exactly one non-empty list of up to 5,000 positive ids is required."""
    with pytest.raises(ValidationError):
        ReadingListRemoveItems(**fields)


def test_reading_list_remove_items_response():
    """The remove response holds the count removed and the ids skipped."""
    resp = ReadingListRemoveItemsResponse(removed_count=2, skipped_ids=[9])
    assert (resp.removed_count, resp.skipped_ids) == (2, [9])
