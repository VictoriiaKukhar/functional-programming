from __future__ import annotations

from typing import Iterator

from streams import analyze_logs, drop, filter_error_warning, sliding_window, take


def sample_log_stream() -> Iterator[str]:
    entries = [
        "INFO Service started",
        "WARNING Disk usage at 82%",
        "INFO Healthcheck OK",
        "ERROR Connection timeout to DB",
        "WARNING Retry attempt 1",
        "ERROR Failed to write cache",
        "INFO Cleanup finished",
        "ERROR Worker restarted",
    ]
    yield from entries


def main() -> None:
    print("=== Lab 5 Variant 8: Lazy Log Analysis ===")
    filtered = filter_error_warning(sample_log_stream())
    first_four = take(4, filtered)
    print("First 4 ERROR/WARNING entries:")
    for item in first_four:
        print(" -", item)

    windows = list(sliding_window(first_four, 2))
    print("\nSliding windows (k=2) over first 4 matches:")
    for win in windows:
        print(" -", win)

    after_first = list(drop(1, filter_error_warning(sample_log_stream())))
    print("\nMatches after dropping first:", len(after_first))

    pipeline_windows = analyze_logs(sample_log_stream(), limit=4, window_size=2)
    print("Pipeline windows count:", len(pipeline_windows))


if __name__ == "__main__":
    main()
