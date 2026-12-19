from pathlib import Path
import shutil
import subprocess
import pytest

from agent.renderer import render_preview


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg is not installed")
def test_preview_creates_valid_mp4(tmp_path):
    output = render_preview(tmp_path / "preview.mp4", seconds=1, width=240, height=426, fps=4)
    assert output.is_file() and output.stat().st_size > 1000
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(output)],
        capture_output=True, text=True, check=True,
    )
    assert float(probe.stdout.strip()) > 0
