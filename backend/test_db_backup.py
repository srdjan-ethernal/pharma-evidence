import sqlite3, tempfile, unittest
from contextlib import closing
from pathlib import Path
from db_backup import backup_database, main
from server import Store

class DatabaseBackupTests(unittest.TestCase):
    def test_roundtrip_preserves_documents_revisions_and_audit_without_additive_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'source.sqlite3';output=Path(tmp)/'copy.sqlite3'
            store=Store(source)
            try:
                doc=store.create({'title':'Fictional backup fixture','text':'Entirely fictional laboratory source text for a software backup test.'})
                changed={**doc,'notes':'Fictional revision'};store.update(doc['id'],changed)
                snapshot={table:store.db.execute('SELECT * FROM '+table).fetchall() for table in ('documents','revisions','audit')}
                self.assertEqual(backup_database(source,output),{'backupCompleted':True,'integrityCheck':'ok'})
                with closing(sqlite3.connect(output)) as restored:
                    for table,rows in snapshot.items():self.assertEqual(restored.execute('SELECT * FROM '+table).fetchall(),rows)
                self.assertEqual(store.get(doc['id'])['notes'],'Fictional revision')
            finally:store.close()

    def test_live_wal_snapshot_contains_committed_data_and_is_independent(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'live.sqlite3';output=Path(tmp)/'copy.sqlite3'
            with closing(sqlite3.connect(source)) as writer:
                writer.execute('PRAGMA journal_mode=WAL');writer.execute('CREATE TABLE private_fixture(value TEXT)')
                writer.execute('INSERT INTO private_fixture VALUES (?)',('fictional committed value',));writer.commit()
                writer.execute('INSERT INTO private_fixture VALUES (?)',('uncommitted value',))
                backup_database(source,output)
                writer.rollback();writer.execute('DELETE FROM private_fixture');writer.commit()
                with closing(sqlite3.connect(output)) as restored:
                    self.assertEqual(restored.execute('SELECT * FROM private_fixture').fetchall(),[('fictional committed value',)])

    def test_missing_invalid_and_existing_paths_fail_without_clobbering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'source.sqlite3';output=root/'copy.sqlite3'
            with self.assertRaises(FileNotFoundError):backup_database(source,output)
            self.assertFalse(source.exists());self.assertFalse(output.exists())
            source.write_text('not a database')
            self.assertEqual(main(['--source',str(source),'--output',str(output)]),1);self.assertFalse(output.exists())
            source.unlink()
            with closing(sqlite3.connect(source)) as db:db.execute('CREATE TABLE fixture(n)');db.commit()
            output.write_bytes(b'existing destination')
            with self.assertRaises(FileExistsError):backup_database(source,output)
            self.assertEqual(output.read_bytes(),b'existing destination')
            with self.assertRaises(ValueError):backup_database(source,source)
            for suffix in ('-wal','-shm','-journal'):
                with self.assertRaises(ValueError):backup_database(source,Path(str(source)+suffix))

    def test_expired_budget_is_reported_as_failure_not_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'source.sqlite3';output=Path(tmp)/'copy.sqlite3'
            with closing(sqlite3.connect(source)) as db:db.execute('CREATE TABLE fixture(n)');db.commit()
            with self.assertRaises(TimeoutError):backup_database(source,output,timeout=-1)

if __name__=='__main__':unittest.main()
