"""
Fails when a macro figure that should be out by now is missing from the
calendar. SBP and PBS rename their files now and then; fetch_macro_values.py
then finds nothing, and the event simply stays blank. The workflow runs this
after publishing, so the calendar still updates and the failed run is the alert.

Run:
    python check_macro_values.py events_merged.json
"""
import json
import sys
from datetime import date

# event type -> days after the event before a missing value counts as overdue
# (remittances and current account dates are predictions, so they get longer)
GRACE_DAYS = {"mpc": 2, "cpi_monthly": 3, "remittances": 10, "current_account": 10}


def overdue(events: list[dict], today: date) -> list[dict]:
    late = [e for e in events if e.get("type") in GRACE_DAYS
            and (today - date.fromisoformat(e["date"])).days > GRACE_DAYS[e["type"]]
            and (e.get("payload") or {}).get("actual_value") is None]
    return sorted(late, key=lambda e: e["date"])


def main():
    with open(sys.argv[1]) as f:
        late = overdue(json.load(f), date.today())
    for e in late:
        print(f"::error title=Macro figure missing::{e['title']} ({e['date']}) has no value. "
              "Check whether the source renamed its file; see fetch_macro_values.py.")
    if late:
        sys.exit(1)
    print("OK    every macro figure that is due has a value")


if __name__ == "__main__":
    main()
