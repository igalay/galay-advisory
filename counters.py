"""Anonymous daily section counts. Run python3 counters.py to read local totals."""
from contextlib import closing
from datetime import datetime, timezone, timedelta
import os
from pathlib import Path
import sqlite3

SECTIONS = set('home inventory interim sales finance strategy projects programs education ai consult about contact other'.split())
EVENTS = set('view phone email contact started accepted failed draft estimate recommend'.split())


def record(payload):
    if not isinstance(payload,dict) or set(payload) != {'section','event'}:
        return 400
    section,event = payload['section'],payload['event']
    if not isinstance(section,str) or not isinstance(event,str) or section not in SECTIONS or event not in EVENTS:
        return 400
    db = os.environ.get('GALAY_COUNTS')
    if not db or not Path(db).is_absolute():
        return 503
    day = datetime.now(timezone(timedelta(hours=3))).date().isoformat()
    try:
        with closing(sqlite3.connect(db, timeout=2)) as conn, conn:
            conn.execute('CREATE TABLE IF NOT EXISTS counts(day TEXT, section TEXT, event TEXT, n INTEGER, PRIMARY KEY(day,section,event))')
            conn.execute('INSERT INTO counts VALUES(?,?,?,1) ON CONFLICT(day,section,event) DO UPDATE SET n=n+1',(day,section,event))
    except sqlite3.Error:
        return 503
    return 200


if __name__ == '__main__':
    import csv
    import sys
    with closing(sqlite3.connect(Path(os.environ['GALAY_COUNTS']).as_uri()+'?mode=ro',uri=True)) as conn:
        writer=csv.writer(sys.stdout)
        writer.writerow(['day','section','event','count'])
        writer.writerows(conn.execute('SELECT day,section,event,n FROM counts ORDER BY day DESC,section,event'))
