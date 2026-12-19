from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import hashlib, subprocess, sys
root=Path(__file__).resolve().parent
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    expected,name=line.split('  ',1)
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
print('Manifest PASS',flush=True)
for archive in sorted((root/'history').glob('*.zip')):
    with ZipFile(archive) as z, TemporaryDirectory() as td:
        assert z.testzip() is None
        names=[x for x in z.namelist() if x.endswith('verify.py')]
        assert len(names)==1
        script=Path(td)/'verify.py'; script.write_bytes(z.read(names[0]))
        print('Historical regression:',archive.name,flush=True)
        subprocess.run([sys.executable,str(script)],check=True)
subprocess.run([sys.executable,str(root/'tests/verify.py')],check=True)
print('ALL PASS')
