# SPDX-License-Identifier: GPL-3.0-only
"""Build local Asterisk prompts from a UTF-8 JSON phrase book."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
import wave


def build(phrases, model, directory, piper="piper", replace=False):
    if not isinstance(phrases, dict) or not phrases:
        raise ValueError("Expected a non-empty JSON object")
    for key, phrase in phrases.items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", key):
            raise ValueError("Invalid prompt ID")
        if not isinstance(phrase, str) or not 1 <= len(phrase.strip()) <= 500:
            raise ValueError("Expected 1 to 500 characters")
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        staged = []
        for key, phrase in phrases.items():
            dest = directory / (key + ".wav")
            if dest.exists() and not replace:
                raise FileExistsError(dest)
            source = Path(tmp) / "speech.wav"
            source.unlink(missing_ok=True)
            out = Path(tmp) / ("ready-" + key + ".wav")
            line = " ".join(phrase.split()) + "\n"
            subprocess.run([piper, "-m", str(model), "-f", str(source)],
                           input=line.encode(), check=True, timeout=90)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(source),
                            "-ac", "1", "-ar", "8000", "-c:a", "pcm_s16le", str(out)],
                           check=True, timeout=30)
            with wave.open(str(out)) as audio:
                if audio.getparams()[:3] != (1, 2, 8000) or not audio.getnframes():
                    raise ValueError("Unexpected WAV output")
            staged.append((out, dest))
        for out, dest in staged:
            if replace:
                out.replace(dest)
            else:
                dest.hardlink_to(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phrases", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--piper", default="piper")
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    build(json.loads(args.phrases.read_text(encoding="utf-8")), args.model,
          args.directory, args.piper, args.replace)
