"""Build the standalone MCP characters page for the website (mcp-game-day/characters.html)
from chars/characters.json and chars/focus.json. Run after every model change, then push with Game Day.
usage: python3 build_charpage.py OUT.html"""
import json, sys, html

C = json.load(open('/home/claude/chars/characters.json'))
F = json.load(open('/home/claude/chars/focus.json'))
KEEP = ['slug', 'name', 'form', 'threat', 'affiliations', 'leads', 'physical', 'energy', 'mystic', 'stamina_healthy',
        'stamina_injured', 'speed', 'size', 'roles', 'job', 'traits', 'job_why', 'free_dice', 'free_reach', 'spender_dice',
        'spender_cost', 'max_range', 'tough_real', 'tough_burst', 'heals', 'weakest_to', 'damage_real', 'inflicts',
        'mobility', 'obj_tricks', 'no_extract', 'no_secure', 'guard', 'peers',
        'tough_real_pct', 'tough_burst_pct', 'damage_real_pct', 'mobility_pct', 'obj_secure_pct', 'obj_extract_pct',
        'control_pct', 'support_pct', 'conds_real_pct']
rows = [{k: r.get(k, '') for k in KEEP} for r in C['rows']]
focus = {r['slug']: {k: r.get(k, '') for k in ('strengths', 'weaknesses', 'verdict', 'power_rule', 'always_on_rule')} for r in F['rows']}
data = json.dumps({'rows': rows, 'focus': focus}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
page = open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'charpage_template.html'), encoding='utf8').read().replace('/*DATA*/null', data)
open(sys.argv[1], 'w', encoding='utf8').write(page)
print(len(rows), 'characters,', len(focus), 'with notes;', len(page) // 1024, 'KB')
