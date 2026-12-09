from __future__ import annotations

import io
import sys

import pytest

from prompt_toolkit.output.flush_stdout import flush_stdout


@pytest.mark.skipif(sys.platform == "win32", reason="requires file descriptor probing")
def test_flush_stdout_propagates_fileno_interrupt() -> None:
    class InterruptedStream(io.StringIO):
        def fileno(self) -> int:
            raise KeyboardInterrupt

    stdout = InterruptedStream()
    with pytest.raises(KeyboardInterrupt):
        flush_stdout(stdout, "text")

    assert stdout.getvalue() == ""


def test_flush_stdout_without_file_descriptor() -> None:
    stdout = io.StringIO()
    flush_stdout(stdout, "text")
    assert stdout.getvalue() == "text"
