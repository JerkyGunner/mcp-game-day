"""Run after build_data.py: characters.json for the page = field_rows.json plus the code and data files as meta.
build_data.py writes a stats-only characters.json, so this must come last."""
import json
tpl = json.load(open('meta_template.json'))
rows = json.load(open('field_rows.json'))
meta = [dict({k: v for k, v in m.items() if v is not None}, value=m['value'] if m['label'] == 'Input' else open(m['label'], encoding='utf-8').read()) for m in tpl]
json.dump(dict(rows=rows, meta=meta), open('characters.json', 'w'), ensure_ascii=False)
