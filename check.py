"""Check dataset, public reference manifest and embedded explorer with no network."""
from pathlib import Path
from collections import Counter
import re,json,sys
root=Path(__file__).resolve().parent
rows=[json.loads(line) for line in (root/'dataset/cases.jsonl').read_text(encoding='utf8').splitlines()]
page=(root/'space/index.html').read_text(encoding='utf8')
data=json.loads(re.search(r'<script id="cases" type="application/json">(.*?)</script>',page,re.S)[1])
if data!=rows or len(rows)!=48 or len({x['id'] for x in rows})!=len(rows):
    sys.exit('Embedded cases differ from dataset or missing ID')
summary=Counter(x['ok'] for x in rows)
if summary!={True:12,False:36} or not all(x['synthetic'] for x in rows):
    sys.exit('Incomplete or non-synthetic set')
catalog=json.loads((root/'catalog.json').read_text(encoding='utf8'))
spec=json.loads((root/'docs/openapi.json').read_text(encoding='utf8'))
for row in catalog:
    path=row['guide'].split('https://fatepal.ai',1)[1]+'.md'
    if spec['paths'][path]['get']['operationId']!=row['operation']:
        sys.exit('Incorrect reference mapping')
if len(sys.argv)>1:
    case=next((x for x in rows if x['id']==sys.argv[1]),None)
    if not case:sys.exit('Use FP-001 through FP-048')
    print(json.dumps(case,ensure_ascii=False,indent=2))
else:
    print('48/48 fixtures match the explorer. 12 valid, 36 flagged. 4 reference mappings verified.')
