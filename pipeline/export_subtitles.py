from __future__ import annotations

import argparse
from pathlib import Path

from models import WordsFile, WordTiming

ROOT = Path(__file__).resolve().parent.parent


def _fmt_srt_ts(ms: int) -> str:
    ms = max(0, int(ms))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1_000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def _wrap_two_lines(text: str, max_line_chars: int = 42) -> str:
    words = text.split()
    if len(text) <= max_line_chars or len(words) <= 1:
        return text
    best_split = len(words) // 2
    best_diff = 10_000
    for i in range(1, len(words)):
        l1 = " ".join(words[:i])
        l2 = " ".join(words[i:])
        diff = abs(len(l1) - len(l2))
        if max(len(l1), len(l2)) <= max_line_chars and diff < best_diff:
            best_diff = diff
            best_split = i
    return " ".join(words[:best_split]) + "\n" + " ".join(words[best_split:])


def build_srt(words_doc: WordsFile, max_words: int = 10, max_chars: int = 76) -> str:
    cues: list[tuple[int, int, str]] = []
    bucket: list[WordTiming] = []

    def flush() -> None:
        nonlocal bucket
        if not bucket:
            return
        start_ms = bucket[0].start_ms
        end_ms = max(start_ms + 300, bucket[-1].end_ms + 90)
        text = _wrap_two_lines(" ".join(w.text for w in bucket))
        cues.append((start_ms, end_ms, text))
        bucket = []

    for w in words_doc.words:
        if bucket:
            same_beat = bucket[0].beat_id == w.beat_id
            next_text = " ".join([x.text for x in bucket] + [w.text])
            gap_ms = w.start_ms - bucket[-1].end_ms
            if not same_beat or len(bucket) >= max_words or len(next_text) > max_chars or gap_ms > 550:
                flush()
        bucket.append(w)
        if w.text and w.text[-1] in ".?!":
            flush()
        elif w.text and w.text[-1] in ",;:" and len(bucket) >= 6:
            flush()
    flush()

    # Ensure strictly non-overlapping cue end times
    lines: list[str] = []
    for idx, (s_ms, e_ms, text) in enumerate(cues, start=1):
        if idx < len(cues):
            next_s = cues[idx][0]
            e_ms = min(e_ms, max(s_ms + 250, next_s - 40))
        lines.append(f"{idx}\n{_fmt_srt_ts(s_ms)} --> {_fmt_srt_ts(e_ms)}\n{text}\n")
    return "\n".join(lines)


def export_project_srt(project_id: str, lang: str = "en") -> Path:
    project_dir = ROOT / "projects" / project_id
    output_dir = ROOT / "outputs" / project_id
    output_dir.mkdir(parents=True, exist_ok=True)
    words_path = project_dir / "words.json"
    if not words_path.exists():
        raise FileNotFoundError(f"Missing words.json at {words_path}")
    words_doc = WordsFile.model_validate_json(words_path.read_text(encoding="utf-8"))
    srt_text = build_srt(words_doc)
    out_path = output_dir / f"subtitles_{lang}.srt"
    out_path.write_text(srt_text, encoding="utf-8")
    cue_count = srt_text.count(" --> ")
    print(f"Exported YouTube SRT: {out_path} ({cue_count} cues)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export YouTube-ready .srt subtitles from words.json.")
    parser.add_argument("--project", required=True, help="Project ID under projects/")
    parser.add_argument("--lang", default="en", help="Language code suffix (default: en).")
    args = parser.parse_args()
    export_project_srt(args.project, args.lang)


if __name__ == "__main__":
    main()
