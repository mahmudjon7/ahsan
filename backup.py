"""Daily local snapshot. Restore only with web and bot stopped."""
import os, sqlite3, tarfile, tempfile, time
from contextlib import closing
from pathlib import Path

def snapshot():
    root=Path('/backups')
    os.umask(0o077)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        file=Path(tmp)/'db.sqlite3'
        with closing(sqlite3.connect('file:/db/db.sqlite3?mode=ro',uri=True)) as src, closing(sqlite3.connect(file)) as dst:
            src.backup(dst)
            if dst.execute('pragma integrity_check').fetchone()!=('ok',):
                raise RuntimeError('SQLite integrity check failed')
        archive=Path(tmp)/'backup.tar.gz'
        with tarfile.open(archive,'w:gz') as out:
            out.add(file,'db.sqlite3')
            out.add('/media','media')
        archive.replace(root/time.strftime('ahsan-%Y%m%d.tar.gz',time.gmtime()))
    for file in sorted(root.glob('ahsan-????????.tar.gz'))[:-7]:
        file.unlink()
    print('Snapshot complete', flush=True)

if __name__=='__main__':
    while True:
        snapshot()
        time.sleep(86400)

