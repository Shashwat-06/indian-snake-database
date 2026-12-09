"""
Step 11: make the public copy of the database for release.

Copies the built database and empties `curation_notes` (internal working notes and raw source text that
is not part of the public data), then compacts the file.

Usage (from the repository root):
    python3 scripts/11_make_public_db.py /tmp/snakes.db snakes.db
"""
import shutil
import sqlite3
import sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
if src.resolve() != dst.resolve():
    shutil.copyfile(src, dst)
con = sqlite3.connect(dst)
con.execute("DELETE FROM curation_notes")
con.commit()
con.execute("VACUUM")
print("public database:", dst, "| integrity:", con.execute("PRAGMA integrity_check").fetchone()[0])
