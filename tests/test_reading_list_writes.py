"""Tests for the reading list write methods of Session."""

from typing import Any

import pytest
import requests_mock

from mokkari import exceptions
from mokkari.schemas.reading_list import (
    AddPosition,
    AttributionSource,
    IssueType,
    ListType,
    ReadingListAddItems,
    ReadingListItemUpdate,
    ReadingListPost,
)
from mokkari.session import Session
from mokkari.sqlite_cache import SqliteCache

BASE = "https://metron.cloud/api/reading_list/"


def _item_json(item_id: int = 101, issue_id: int = 5432, order: int = 1) -> dict[str, Any]:
    return {
        "id": item_id,
        "issue": {
            "id": issue_id,
            "series": {"id": 1, "name": "Secret Wars", "volume": 1, "year_began": 2015},
            "number": "1",
            "cover_date": "2015-07-01",
            "modified": "2024-01-01T12:00:00Z",
        },
        "order": order,
        "issue_type": "",
    }


def _list_json(list_id: int = 1, name: str = "Secret Wars (2015)") -> dict[str, Any]:
    return {
        "id": list_id,
        "user": {"id": 1, "username": "testuser"},
        "name": name,
        "slug": "secret-wars-2015",
        "desc": "",
        "image": None,
        "list_type": "Event",
        "is_private": False,
        "attribution_source": "",
        "attribution_url": "",
        "previous": None,
        "next": None,
        "average_rating": None,
        "rating_count": 0,
        "items_url": f"{BASE}{list_id}/items/",
        "resource_url": f"https://metron.cloud/reading-lists/{list_id}/",
        "modified": "2024-01-01T12:00:00Z",
    }


def test_reading_list_post(session: Session) -> None:
    """Creating a list POSTs only the fields set and returns the detail."""
    data = ReadingListPost(name="Secret Wars (2015)", list_type=ListType.EVENT)
    with requests_mock.Mocker() as r:
        r.post(BASE, status_code=201, json=_list_json())
        result = session.reading_list_post(data)

    assert r.last_request.json() == {"name": "Secret Wars (2015)", "list_type": "EVENT"}
    assert result.id == 1
    assert result.name == "Secret Wars (2015)"


def test_reading_list_patch(session: Session) -> None:
    """Updating a list PATCHes only the fields set and returns the detail."""
    data = ReadingListPost(is_private=True, attribution_source="", attribution_url="")
    with requests_mock.Mocker() as r:
        r.patch(f"{BASE}1/", json=_list_json())
        result = session.reading_list_patch(1, data)

    assert r.last_request.json() == {
        "is_private": True,
        "attribution_source": "",
        "attribution_url": "",
    }
    assert result.id == 1


def test_reading_list_patch_sends_enum_codes(session: Session) -> None:
    """Enum fields are sent as their codes."""
    data = ReadingListPost.model_validate(
        {
            "attribution_source": AttributionSource.CBRO,
            "attribution_url": "https://example.com/secret-wars",
        }
    )
    with requests_mock.Mocker() as r:
        r.patch(f"{BASE}1/", json=_list_json())
        session.reading_list_patch(1, data)

    assert r.last_request.json() == {
        "attribution_source": "CBRO",
        "attribution_url": "https://example.com/secret-wars",
    }


def test_reading_list_post_duplicate_name_raises(session: Session) -> None:
    """A 400 from Metron, such as a name clash, raises ApiError."""
    with requests_mock.Mocker() as r:
        r.post(BASE, status_code=400, json={"name": ["This owner already has a reading list"]})
        with pytest.raises(exceptions.ApiError):
            session.reading_list_post(ReadingListPost(name="Secret Wars (2015)"))


def test_reading_list_delete(session: Session) -> None:
    """Deleting a list sends a DELETE to its detail URL."""
    with requests_mock.Mocker() as r:
        r.delete(f"{BASE}1/", status_code=204)
        result = session.reading_list_delete(1)

    assert result is None
    assert r.call_count == 1


def test_reading_list_add_items(session: Session) -> None:
    """Adding items POSTs the ids and position and returns the new items."""
    data = ReadingListAddItems(issue_ids=[5432, 5433], position=AddPosition.BEGINNING)
    body = {"added_count": 1, "skipped_issue_ids": [5433], "items": [_item_json()]}
    with requests_mock.Mocker() as r:
        r.post(f"{BASE}1/items/add/", status_code=201, json=body)
        result = session.reading_list_add_items(1, data)

    assert r.last_request.json() == {"issue_ids": [5432, 5433], "position": "beginning"}
    assert result.added_count == 1
    assert result.skipped_issue_ids == [5433]
    assert [item.id for item in result.items] == [101]


def test_reading_list_add_items_defaults_to_end(session: Session) -> None:
    """Items are added at the end unless asked otherwise."""
    body = {"added_count": 0, "skipped_issue_ids": [5432], "items": []}
    with requests_mock.Mocker() as r:
        r.post(f"{BASE}1/items/add/", json=body)
        session.reading_list_add_items(1, ReadingListAddItems(issue_ids=[5432]))

    assert r.last_request.json() == {"issue_ids": [5432], "position": "end"}


def test_reading_list_update_item(session: Session) -> None:
    """Updating an item PATCHes its update URL and returns the item."""
    data = ReadingListItemUpdate(order=1, issue_type=IssueType.PROLOGUE)
    with requests_mock.Mocker() as r:
        r.patch(f"{BASE}1/items/101/update/", json={**_item_json(), "issue_type": "Prologue"})
        result = session.reading_list_update_item(1, 101, data)

    assert r.last_request.json() == {"order": 1, "issue_type": "PROLOGUE"}
    assert result.id == 101
    assert result.issue_type == "Prologue"


def test_reading_list_update_item_clears_issue_type(session: Session) -> None:
    """An empty issue type is sent, so it clears the item's type."""
    with requests_mock.Mocker() as r:
        r.patch(f"{BASE}1/items/101/update/", json=_item_json())
        session.reading_list_update_item(1, 101, ReadingListItemUpdate(issue_type=""))

    assert r.last_request.json() == {"issue_type": ""}


def test_reading_list_remove_item(session: Session) -> None:
    """Removing an item sends a DELETE to its remove URL."""
    with requests_mock.Mocker() as r:
        r.delete(f"{BASE}1/items/101/remove/", status_code=204)
        result = session.reading_list_remove_item(1, 101)

    assert result is None
    assert r.call_count == 1


def test_reading_list_remove_item_not_found_raises(session: Session) -> None:
    """A 404 for an item that isn't on the list raises ApiError."""
    with requests_mock.Mocker() as r:
        r.delete(f"{BASE}1/items/999/remove/", status_code=404, json={"detail": "Not found."})
        with pytest.raises(exceptions.ApiError):
            session.reading_list_remove_item(1, 999)


def test_reading_list_write_drops_other_cached_lists() -> None:
    """A write to one list drops cached entries for others, which show its name."""
    with (
        SqliteCache(":memory:") as cache,
        requests_mock.Mocker() as r,
    ):
        session = Session("abc123", cache=cache, user_agent="pytest")
        detail = r.get(f"{BASE}2/", json=_list_json(2, "Next List"))
        items = r.get(f"{BASE}2/items/", json={"next": None, "results": [_item_json()]})
        r.patch(f"{BASE}1/", json=_list_json(1, "Renamed"))

        session.reading_list(2)
        session.reading_list_items(2)
        session.reading_list(2)
        session.reading_list_items(2)
        assert (detail.call_count, items.call_count) == (1, 1)

        session.reading_list_patch(1, ReadingListPost(name="Renamed"))
        session.reading_list(2)
        session.reading_list_items(2)

    assert (detail.call_count, items.call_count) == (2, 2)
