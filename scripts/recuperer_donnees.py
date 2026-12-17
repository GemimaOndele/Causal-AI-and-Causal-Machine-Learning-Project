"""Téléchargement local et audit. Les CSV restent exclus du dépôt public."""
from pathlib import Path
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
SOURCES={
 'nsw_experimental.csv':['https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/causaldata/nsw_mixtape.csv'],
 'cps_controles.csv':['https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/causaldata/cps_mixtape.csv'],
 'hillstrom.csv':['https://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv','http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv','https://raw.githubusercontent.com/W-Tran/uplift-modelling/master/data/hillstrom/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv']}

def main():
    dest=ROOT/'donnees';dest.mkdir(exist_ok=True)
    report=[]
    for filename,urls in SOURCES.items():
        failures=[]
        for url in urls:
            try:
                with urllib.request.urlopen(url,timeout=45) as r: raw=r.read()
                import io
                df=pd.read_csv(io.BytesIO(raw))
                expected={'nsw_experimental.csv':445,'cps_controles.csv':15992,'hillstrom.csv':64000}[filename]
                if len(df)!=expected: raise ValueError(f'Effectif inattendu : {len(df)}')
                (dest/filename).write_bytes(raw)
                info={'fichier':filename,'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'lignes':len(df),'colonnes':list(df.columns),'manquants':int(df.isna().sum().sum()),'date_utc':datetime.now(timezone.utc).isoformat(),'essais_precedents':failures,'redistribution':'Non autorisée par défaut ; CSV conservé localement.'}
                if 'treat' in df: info['traitement']=df.treat.value_counts().to_dict()
                if 'segment' in df: info['bras']=df.segment.value_counts().to_dict()
                report.append(info);print(json.dumps(info,ensure_ascii=False),flush=True);break
            except Exception as e: failures.append({'url':url,'erreur':str(e)})
        else: raise RuntimeError(f'{filename} : {failures}')
    out=ROOT/'docs';out.mkdir(exist_ok=True)
    (out/'audit_donnees.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
