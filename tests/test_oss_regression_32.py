from unittest.mock import AsyncMock

import pytest

from canvas_api_mcp import identity
from canvas_api_mcp.client import CanvasClient, CanvasError, CanvasResponse
from canvas_api_mcp.tools import content, discussions, orientation, student


@pytest.mark.parametrize(
    "tool, args, prior_responses",
    [
        (orientation.do_my_courses, (), []),
        (orientation.do_whoami, (), [CanvasResponse({})]),
        (orientation.do_get_calendar_feed_url, (), []),
        (content.do_course_content, (1,), []),
        (content.do_list_files, (1,), []),
        (content.do_get_page, (1, "intro"), []),
        (discussions.do_read_discussion, (1,), []),
        (discussions.do_read_discussion, (1, 2), [CanvasResponse({})]),
        (student.do_my_grades, (), []),
        (student.do_list_assignments, (1,), []),
        (student.do_my_submission, (1, 2), []),
        (student.do_course_announcements, (1,), []),
    ],
)
async def test_read_tool_returns_canvas_error(tool, args, prior_responses):
    identity.clear_cache()
    client = AsyncMock(spec=CanvasClient)
    denied = CanvasError(403, "Access denied", "Check enrolment")
    client.request.side_effect = [*prior_responses, denied]

    try:
        result = await tool(client, *args)
    except CanvasError as exc:
        result = exc

    assert result == {
        "error": True,
        "status": 403,
        "message": "Access denied",
        "hint": "Check enrolment",
    }
