"""Route handlers for ``GET /api/v1/calendars`` and its sessions read."""

from __future__ import annotations

import asyncio
from datetime import date
from typing import Annotated, Any

import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query
from starlette import status as http_status

from manta_trading.api_server.admission import not_found, range_reversed
from manta_trading.api_server.deps import get_db
from manta_trading.api_server.models.calendars import (
    CalendarSessionsResponse,
    CalendarsResponse,
    CalendarSummary,
    SessionDay,
)
from manta_trading.api_server.models.responses import (
    GATEWAY_TIMEOUT_RESPONSE,
    ErrorResponse,
)
from manta_trading.data.base.trading_calendar import CalendarNotFoundError
from manta_trading.market.calendar_days import (
    CalendarSpanError,
    calendar_by_id,
    calendar_days,
    list_calendars,
)

router = APIRouter()

_CALENDAR_NOT_FOUND_RESPONSE: dict[int | str, dict[str, Any]] = {
    http_status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "The calendar named in the path does not exist.",
    }
}


@router.get("/api/v1/calendars", responses=GATEWAY_TIMEOUT_RESPONSE)
async def get_calendars(
    db: Annotated[psycopg.Connection[Any], Depends(get_db)] = None,  # type: ignore[assignment]
) -> CalendarsResponse:
    """Return every trading calendar, ordered by id."""

    def _query() -> list[CalendarSummary]:
        return [
            CalendarSummary(
                calendar_id=row["calendar_id"],
                name=row["calendar_name"],
                timezone=row["timezone"],
                has_extended_hours=row["has_extended_hours"],
                holidays_seeded_through=row["holidays_seeded_through"],
            )
            for row in list_calendars(db)
        ]

    calendars = await asyncio.get_running_loop().run_in_executor(None, _query)
    return CalendarsResponse(calendars=calendars, count=len(calendars))


@router.get(
    "/api/v1/calendars/{calendar_id}/sessions",
    responses=GATEWAY_TIMEOUT_RESPONSE | _CALENDAR_NOT_FOUND_RESPONSE,
)
async def get_calendar_sessions(
    calendar_id: str,
    start: Annotated[date, Query(description="First date, inclusive.")],
    end: Annotated[date, Query(description="Last date, inclusive.")],
    db: Annotated[psycopg.Connection[Any], Depends(get_db)] = None,  # type: ignore[assignment]
) -> CalendarSessionsResponse:
    """Return one row per date from ``start`` to ``end``, closed dates included.

    A range that leaves the sessions the calendar holds, or that ends past
    ``holidays_seeded_through``, is refused rather than shortened."""
    if start > end:
        raise range_reversed(
            f"start ({start.isoformat()}) is after end ({end.isoformat()}); "
            "the requested range is empty"
        )

    def _query() -> CalendarSessionsResponse:
        calendar = calendar_by_id(db, calendar_id)
        sessions = [
            SessionDay.model_validate(day, from_attributes=True)
            for day in calendar_days(db, calendar, start, end)
        ]
        return CalendarSessionsResponse(
            calendar_id=calendar.calendar_id,
            timezone=calendar.zone.key,
            start=start,
            end=end,
            count=len(sessions),
            sessions=sessions,
        )

    try:
        return await asyncio.get_running_loop().run_in_executor(None, _query)
    except CalendarNotFoundError as exc:
        # An unknown id in the path is the caller's 404, not a fault.
        raise not_found("Trading calendar", exc.calendar_id) from exc
    except CalendarSpanError as exc:
        # A range the calendar cannot answer is a refusal, not a fault.
        raise HTTPException(
            status_code=http_status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
        ) from exc
