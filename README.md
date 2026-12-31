# Piper Prompts for Asterisk

[Русская инструкция](README.ru.md)

Build reusable voice prompts before a call. A local Piper executable reads one
phrase from stdin per invocation. FFmpeg converts the result to mono 8 kHz
16-bit PCM WAV. Asterisk only plays finished files. This tool does not dial,
connect to a PBX, or require access to a ticketing system.

## Quick start on Linux

Use Python 3.10+, FFmpeg and a [Piper CLI](https://github.com/OHF-Voice/piper1-gpl)
supporting stdin and the -m and -f options. Supply a local Russian ONNX voice
and its adjacent .onnx.json configuration. Check the voice license separately.
Run from this directory on a local filesystem supporting hard links.

    python3 -B -m unittest -v
    python3 prompts.py demo.json /path/to/voice.onnx output
    ffplay -nodisp -autoexit output/test.wav

Set --piper /path/to/piper for a custom executable. Use a fresh output directory
or pass --replace to deliberately update matching files. Each file is published
atomically after all conversions succeed. Publication is not a batch transaction.
Use unique lowercase ASCII IDs of 1–63 characters starting with a letter or
digit, then letters, digits, hyphens or underscores. Use 1–500 characters per
phrase. Use trusted text only. Output audio persists on disk.

## Playback in a lab

Copy output/test.wav into custom/piper/ under the test Asterisk sounds directory.
Make the file readable by Asterisk. Review extensions.conf.example and route
only a test endpoint into the isolated context. Check the extension is unused.
After reloading the test dialplan, dial 7811 from that endpoint. Expect a single
Russian test message followed by hangup. The Playback path omits .wav.
No production configuration or credentials are required.

## Verification

This experimental version was tested with a stub synthesizer and real FFmpeg.
Real Piper synthesis and Asterisk playback have not been verified.

## License

Piper Prompts for Asterisk is licensed under the [GNU General Public License, version 3 only](LICENSE) (GPL-3.0-only).
Piper, FFmpeg, Asterisk and voice models are separate components with their own licenses. They are not bundled here.
