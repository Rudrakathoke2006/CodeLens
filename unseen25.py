"""Frozen follow-up cases. Run with evaluate25.py alongside each release."""
import evaluate25,json,sys
from pathlib import Path
CASES={
'warehouse north/stock':[('reserve',r'Inside "warehouse north\stock.py", reserve an item.'),('release',r'In "warehouse north\stock.py", release a reservation.'),('countAvailable','How many items are available?')],
'warehouse south/stock':[('reserve',r'In "warehouse south\stock.py", reserve an item.'),('release',r'From "warehouse south\stock.py", release inventory.'),('countExpired','Which helper counts expired items?')],
'receipts':[('to_json','Convert a receipt to JSON.'),('as_text','Turn a receipt into text.'),('readBarcode','Which helper reads a barcode?')],
'audit':[('to_json','Convert an audit to JSON.'),('as_text','Turn an audit into text.'),('recordChange','What records changes?')]}
if __name__=='__main__':
    data={mode:evaluate25.run(mode,CASES) for mode in ('local','minilm')}
    with Path(sys.argv[1]).open('x',encoding='utf8') as f:json.dump(data,f,indent=2)
    print({k:sum(x['hit'] for x in d['rows']) for k,d in data.items()})
