from __future__ import annotations

import asyncio

import pytest

from prompt_toolkit.application import Application
from prompt_toolkit.input.defaults import create_pipe_input
from prompt_toolkit.output import DummyOutput


def test_run_async_rejects_overlapping_runs() -> None:
    async def run() -> None:
        with create_pipe_input() as pipe_input:
            app: Application[str] = Application(input=pipe_input, output=DummyOutput())
            started = asyncio.Event()
            first = asyncio.create_task(
                app.run_async(
                    pre_run=started.set,
                    set_exception_handler=False,
                    handle_sigint=False,
                )
            )
            try:
                await asyncio.wait_for(started.wait(), timeout=5)
                with pytest.raises(
                    RuntimeError, match="Application is already running"
                ):
                    await app.run_async(
                        pre_run=lambda: app.exit(result="second"),
                        set_exception_handler=False,
                        handle_sigint=False,
                    )
                app.exit(result="first")
                assert await asyncio.wait_for(first, timeout=5) == "first"
            finally:
                if not first.done():
                    first.cancel()
                await asyncio.gather(first, return_exceptions=True)

    asyncio.run(run())
