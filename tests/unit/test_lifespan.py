import asyncio
from unittest.mock import MagicMock, patch

import pytest

from app import main


def _run_lifespan(fail: bool) -> None:
    async def run() -> None:
        async with main.lifespan(main.app):
            if fail:
                raise RuntimeError("crash while running")

    asyncio.run(run())


@pytest.mark.parametrize("fail", [False, True])
def test_lifespan_cleanup_runs_even_on_error(fail):
    with (
        patch.object(main, "alembic_command") as alembic,
        patch.object(main, "sched") as sched,
        patch.object(main, "engine") as engine,
        patch.object(main, "get_settings", return_value=MagicMock(polling_interval_minutes=7)),
        patch.object(main, "setup_logging"),
    ):
        if fail:
            with pytest.raises(RuntimeError):
                _run_lifespan(fail=True)
        else:
            _run_lifespan(fail=False)

    alembic.upgrade.assert_called_once()
    sched.start.assert_called_once_with(interval_minutes=7)
    sched.stop.assert_called_once()
    engine.dispose.assert_called_once()
