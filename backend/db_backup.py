"""Local SQLite snapshot. Output is sensitive, unencrypted study/account data."""
import argparse, os, sqlite3, time
from contextlib import closing
from pathlib import Path

def backup_database(source, output, timeout=30):
    source=Path(source).resolve(strict=True)
    output=Path(output).absolute()
    if not source.is_file():raise ValueError('Source must be an existing database file.')
    if output.resolve() in {source,*(Path(str(source)+suffix) for suffix in ('-wal','-shm','-journal'))}:
        raise ValueError('Source and its SQLite sidecars cannot be the output.')
    deadline=time.monotonic()+timeout
    def progress(status,remaining,total):
        if time.monotonic()>deadline:raise TimeoutError('Backup time budget exceeded.')
    # Read-only URI prevents accidentally creating a missing source database.
    with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True,timeout=1)) as src:
        # Check the source before reserving the new output. Do not expose rows.
        src.execute('SELECT count(*) FROM sqlite_schema').fetchone()
        fd=os.open(output,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        os.close(fd)
        # A failed operation can leave an incomplete file: retain it for inspection.
        # Use a trusted private directory; this is not a hostile-filesystem boundary.
        with closing(sqlite3.connect(str(output),timeout=1)) as dst:
            src.backup(dst,pages=256,progress=progress,sleep=0.05)
            if dst.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:
                raise ValueError('Backup integrity check failed.')
    return {'backupCompleted':True,'integrityCheck':'ok'}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True)
    parser.add_argument('--output',required=True,help='New file in an existing trusted private directory')
    args=parser.parse_args(argv)
    try:backup_database(args.source,args.output)
    except (OSError,sqlite3.Error,ValueError):
        print('Backup failed. Existing destinations are never overwritten. A newly created incomplete output may remain; inspect it and choose a new path.')
        return 1
    print('Backup completed; SQLite integrity_check: ok. Keep this unencrypted database private; it includes account/session data and history when present.')
    return 0

if __name__=='__main__':raise SystemExit(main())
