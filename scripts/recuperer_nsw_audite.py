"""Vérification R1 sur versions NSW/CPS auditées. Aucun CSV brut n'est publié."""
from pathlib import Path
import hashlib
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
SOURCES={
    'nsw_experimental.csv': ('https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/causaldata/nsw_mixtape.csv','72efd333a4b94a2bee55149d3542021d0adde03201d010ebe971e3e863360cd6'),
    'cps_controles.csv': ('https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/causaldata/cps_mixtape.csv','e357e728bfefa729ff880377aca072aa01563a4b412d956dcf70f2539446cdf5'),
}
def main():
    dest=ROOT/'donnees';dest.mkdir(exist_ok=True)
    for name,(url,expected) in SOURCES.items():
        path=dest/name
        if not path.exists():
            with urllib.request.urlopen(url,timeout=45) as r: raw=r.read()
        else: raw=path.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        if digest!=expected: raise ValueError(f'{name}: SHA-256 différent de la version auditée ({digest}).')
        path.write_bytes(raw)
        print(f'{name}: SHA-256 vérifié',flush=True)
if __name__=='__main__':main()
