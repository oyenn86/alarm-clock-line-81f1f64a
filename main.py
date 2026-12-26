"""Write one line said to an alarm clock to /output/entry.txt."""

import os

MIN_LEN = 1
MAX_LEN = 160
# Unicode line/paragraph separators and vertical whitespace that would
# visually break the single-line gate even without "\n" or "\r".
LINE_BREAKS = "\n\r\v\f\x85\u2028\u2029"

LINE = (
    "Nine more minutes and I'll get up on the next ring — "
    "tomorrow-me can keep that promise, he's the one who set you."
)


def main() -> None:
    assert isinstance(LINE, str), type(LINE)
    assert MIN_LEN <= len(LINE) <= MAX_LEN, len(LINE)
    assert LINE.strip(), "LINE must not be blank"
    assert LINE == LINE.strip(), "LINE must not have surrounding whitespace"
    assert not any(ch in LINE_BREAKS for ch in LINE), "LINE must be one line"
    assert "\t" not in LINE, "LINE must not contain tabs"
    assert "  " not in LINE, "LINE must not contain double spaces"
    assert all(not ch.isspace() or ch == " " for ch in LINE), (
        "LINE whitespace must be plain ASCII spaces"
    )
    assert all(ch.isprintable() for ch in LINE), "LINE must be printable"
    assert all(ord(ch) >= 0x20 and ord(ch) != 0x7F for ch in LINE), (
        "LINE must not contain control characters"
    )
    payload = LINE.encode("utf-8")
    assert payload.decode("utf-8") == LINE, "LINE must round-trip as UTF-8"
    assert b"\n" not in payload and b"\r" not in payload, (
        "encoded LINE must not contain newline bytes"
    )
    assert len(payload) >= len(LINE), "UTF-8 payload shorter than LINE"
    def write_and_verify(path: str) -> None:
        with open(path, "w", encoding="utf-8", newline="") as f:
            assert f.write(LINE) == len(LINE), "output write was truncated"
            f.flush()
            os.fsync(f.fileno())
        assert os.path.getsize(path) == len(payload), "output size mismatch"
        with open(path, encoding="utf-8", newline="") as f:
            written = f.read()
        assert written == LINE, "output content mismatch"
        assert not written.endswith(("\n", "\r")), "output must not end in newline"

    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        write_and_verify(os.path.join(out_dir, "entry.txt"))
    except OSError:
        # Local run outside the sandbox: fall back to the current directory.
        write_and_verify("entry.txt")
    print(LINE)


if __name__ == "__main__":
    main()
