#!/usr/bin/env python3
import argparse
import datetime
import json
import statistics
import sys

WINDOW = 28
MIN_ACTIVE_DAYS = 7
DROP_DAYS = 3
DROP_RATIO = 0.3
RECOVER_DAYS = 7
RECOVER_RATIO = 0.7
SPIKE_RATIO = 2
DECLINE_RATIO = 0.5


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)["rows"]
        rows = {datetime.date.fromisoformat(k): int(v) for k, v in raw.items()}
    except OSError as e:
        sys.exit(f"[Not found] {path}: {e.strerror}")
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        sys.exit(f'[Invalid] {path}: expected {{"rows": {{"YYYY-MM-DD": impressions}}}} ({e!r})')
    if not rows:
        sys.exit(f"[Invalid] {path}: rows is empty")
    first, last = min(rows), max(rows)
    days = [first + datetime.timedelta(n) for n in range((last - first).days + 1)]
    return days, [rows.get(d, 0) for d in days]


def baseline(values):
    active = [v for v in values if v > 0]
    return statistics.median(active) if len(active) >= MIN_ACTIVE_DAYS else None


def find_breaks(days, values, min_baseline):
    breaks, i = [], 0
    while i + DROP_DAYS <= len(values):
        base = baseline(values[max(0, i - WINDOW):i])
        if not base or base < min_baseline or any(v >= base * DROP_RATIO for v in values[i:i + DROP_DAYS]):
            i += 1
            continue
        end = next(
            (j for j in range(i + RECOVER_DAYS, len(values) + 1)
             if statistics.median(values[j - RECOVER_DAYS:j]) >= base * RECOVER_RATIO),
            None,
        )
        earlier = baseline(values[max(0, i - 2 * WINDOW):max(0, i - WINDOW)])
        breaks.append({
            "since": days[i].isoformat(),
            "baseline": base,
            "earlier_median": earlier,
            "recovered": days[end - 1].isoformat() if end else None,
        })
        if end is None:
            break
        i = end
    return breaks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--min-baseline", type=float, default=30)
    args = p.parse_args()

    days, values = load(args.file)
    breaks = find_breaks(days, values, args.min_baseline)
    active = breaks[-1] if breaks and breaks[-1]["recovered"] is None else None
    recent = statistics.median(values[-RECOVER_DAYS:])
    peaks = [(baseline(values[i - WINDOW:i]) or 0, days[i - 1]) for i in range(WINDOW, len(values) + 1)]
    peak, peak_end = max(peaks, default=(0, days[-1]))
    current = baseline(values[-WINDOW:]) or 0

    if active:
        earlier = active["earlier_median"]
        faded = (
            earlier
            and earlier >= args.min_baseline
            and active["baseline"] >= earlier * SPIKE_RATIO
            and recent >= earlier * RECOVER_RATIO
        )
        status = "spike_faded" if faded else "break"
    elif max(current, peak) < args.min_baseline:
        status = "undetermined"
    elif recent < peak * DECLINE_RATIO:
        status = "long_decline"
    else:
        status = "normal"

    print(json.dumps({
        "status": status,
        "range": [days[0].isoformat(), days[-1].isoformat()],
        "last3": values[-DROP_DAYS:],
        "recent7_median": recent,
        "peak28": {"median": peak, "end": peak_end.isoformat()},
        "active": active,
        "history": breaks,
        "days_since": (days[-1] - datetime.date.fromisoformat(active["since"])).days + 1 if active else None,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
