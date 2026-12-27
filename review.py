"""Review three plausible answers using only synthetic data and the standard library."""
import sqlite3
from contextlib import closing

LEADS = (1, 2, 3, 4, 5)
# (event id, lead id, business revision, status). Arrival order can differ.
EVENTS = (
    (101, 1, 1, 'booked'),
    (102, 1, 2, 'booked'),   # confirmation repeated
    (103, 2, 2, 'cancelled'),
    (104, 2, 1, 'booked'),   # late delivery of the original booking
    (105, 3, 1, 'pending'),
    (106, 5, 1, 'booked'),   # lead 4 has no event
)

# An incorrect candidate counts every positive event, including superseded ones.
CANDIDATE = """
SELECT COUNT(*) * 1.0 / (SELECT COUNT(*) FROM leads)
FROM events WHERE status = 'booked'
"""
REFERENCE = """
WITH ranked AS (
    SELECT lead_id, status,
           ROW_NUMBER() OVER (
               PARTITION BY lead_id ORDER BY revision DESC, event_id DESC
           ) AS position
    FROM events
)
SELECT AVG(CASE WHEN r.status = 'booked' THEN 1.0 ELSE 0.0 END)
FROM leads AS l
LEFT JOIN ranked AS r ON l.id = r.lead_id AND r.position = 1
"""


def booking_share(leads=LEADS, events=EVENTS):
    """Return candidate and reference shares. An empty cohort has no rate."""
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE leads(id INTEGER PRIMARY KEY);
            CREATE TABLE events(
                event_id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id),
                revision INTEGER NOT NULL, status TEXT NOT NULL
            );
        """)
        db.executemany("INSERT INTO leads VALUES (?)", ((i,) for i in leads))
        db.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", events)
        return tuple(db.execute(q).fetchone()[0] for q in (CANDIDATE, REFERENCE))


def group_overlap(train, test):
    """A new-lead evaluation requires disjoint lead IDs across the two sets."""
    return sorted(set(train).intersection(test))


def urgent_metrics(actual, predicted):
    """Return accuracy, recall and missed urgent items for binary labels."""
    if not actual or len(actual) != len(predicted):
        raise ValueError('Use equally sized, nonempty label sequences')
    if any(x not in (0, 1) for seq in (actual, predicted) for x in seq):
        raise ValueError('Labels must be 0 or 1')
    correct = sum(a == p for a, p in zip(actual, predicted))
    misses = sum(a == 1 and p == 0 for a, p in zip(actual, predicted))
    urgent = sum(actual)
    recall = (urgent - misses) / urgent if urgent else None
    return correct / len(actual), recall, misses


if __name__ == '__main__':
    candidate, reference = booking_share()
    print(f'1 | SQL       Candidate {candidate:.0%}   Current bookings {reference:.0%}')
    leaked = group_overlap([1, 2, 3], [1, 4, 5])
    fixed = group_overlap([1, 2, 3], [4, 5])
    print(f'2 | Split     Shared lead IDs {leaked}   After grouping {fixed}')
    acc, recall, missed = urgent_metrics([0] * 9 + [1], [0] * 10)
    print(f'3 | Triage    Accuracy {acc:.0%}   Urgent recall {recall:.0%}   Missed {missed}')

