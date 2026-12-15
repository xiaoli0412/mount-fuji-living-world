"""Verify a V11 inventory against bytes available locally; never infers grant from CC0 text on a mixed asset."""
import argparse, csv, hashlib, json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
parser.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent/'ASSET_MANIFEST.csv')
parser.add_argument('--json',type=Path)
args=parser.parse_args()
root=args.project_root.resolve()
with args.manifest.open(encoding='utf-8-sig',newline='') as f:
    records=list(csv.DictReader(f))
seen=set()
out=[]
exceptions=[]
for row in records:
    asset_id=row['asset_id']
    rel=Path(row['project_relative_path'])
    if asset_id in seen: exceptions.append([asset_id,'duplicate id'])
    seen.add(asset_id)
    if rel.is_absolute() or '..' in rel.parts:
        exceptions.append([asset_id,'unsafe path'])
        continue
    blob=(root/rel).resolve()
    if not blob.is_relative_to(root):
        exceptions.append([asset_id,'path leaves project'])
        continue
    if not blob.is_file():
        exceptions.append([asset_id,'file missing'])
        continue
    with blob.open('rb') as f:
        got=hashlib.file_digest(f,'sha256').hexdigest()
    num=blob.stat().st_size
    if got != row['sha256'] or num != int(row['file_bytes']):
        exceptions.append([asset_id,'sha256 or size mismatch'])
        continue
    item={'id':asset_id,'bytes':num,'sha256':got,'path':str(rel)}
    item['kind']='reference_external_source' if asset_id.startswith('SRC-') else (
      'main_candidate' if row['shot']=='C01-C09' else 'isolated_local_artifact')
    out.append(item)
result={'registered':len(records),'passed_integrity':len(out),'duplicate_byte_groups':len(out)-len(set(i['sha256'] for i in out)),
        'total_bytes':sum(i['bytes'] for i in out),'source_entries':sum(i['kind']=='reference_external_source' for i in out),
        'remote_grant_inferred':False,'photo_acceptance_inferred':False,
        'failed':exceptions,'items':out}
if args.json: args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='items'},ensure_ascii=False))
raise SystemExit(bool(exceptions))
