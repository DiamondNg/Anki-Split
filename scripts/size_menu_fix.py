# -*- coding: utf-8 -*-
"""Slim text-size menu + Dhammapada layout (user request 2026-12-18).

1. Bhikkhunī note type (both Bhikkhunī decks) and Bhikkhu note type: remove the heavy
   `#textSizeSelect { … }` light-mode block, so the menu is the thin native dropdown as in the
   Dhammapada deck (the night-mode colours block stays, same as Dhammapada).
2. Dhammapada note type `Pali Sentences Dhp`:
   - text-size menu moved from the right-hand side (`grid-side-selector`) to a centred row just
     above the main text (Bhikkhunī position) on both front templates;
   - main Pali / translation text uses the full card width (no 90px side padding, no
     `calc(100% - 150px)` limits).

Usage: python size_menu_fix.py [--apply]     backup: backups/size_menu_fix_before.json
"""
import json, os, re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = '--apply' in sys.argv
BI, BU, DHP = 'Pali Sentences Bhikkhun\u012b P\u0101timokkha', 'Pali Sentences Bhikkhu P\u0101timokkha', 'Pali Sentences Dhp'

def inv(action, **params):
    r = urllib.request.Request('http://127.0.0.1:8766', data=json.dumps({'action': action, 'version': 6, 'params': params}).encode())
    res = json.load(urllib.request.urlopen(r))
    if res.get('error'): raise RuntimeError(f'{action}: {res["error"]}')
    return res['result']

def sub1(pattern, repl, s, what, flags=re.S):
    new, n = re.subn(pattern, repl, s, count=1, flags=flags)
    if n != 1: raise SystemExit(f'pattern not found: {what}')
    return new

HEAVY = r'/\* --- RESPONSIVE TEXT SIZE SELECTOR DROPDOWN --- \*/\s*#textSizeSelect \{[^}]*\}\s*'
SLIM_NOTE = '/* --- TEXT SIZE SELECTOR: thin native dropdown (as in the Dhammapada deck) --- */\n\n'

SELECT = '''<select id="textSizeSelect" onchange="changeMasterSize()">
      <option value="11px">Super Small</option>
      <option value="15px">Extra Small</option>
      <option value="20px">Small</option>
      <option value="25px">Medium</option>
      <option value="30px" selected>Normal</option>
      <option value="36px">Large</option>
      <option value="42px">Extra Large</option>
      <option value="50px">Super Large</option>
    </select>'''
WRAP = ('  <!-- Size selection box positioned in the middle above the text -->\n'
        '  <div class="size-selector-wrapper" style="text-align: center; margin-bottom: 12px;">\n    '
        + SELECT + '\n  </div>\n')
SIDE = r'\s*<!-- Right-aligned Text Size Selector[^\n]*\n\s*<!-- Right-aligned Sizing Dropdown -->\s*<div class="grid-side-selector">\s*<select id="textSizeSelect".*?</select>\s*</div>\s*'
SIDE2 = r'\s*<div class="grid-side-selector">\s*<select id="textSizeSelect".*?</select>\s*</div>\s*'

DHP_CSS_TEXT = '''.ppali { 
  color: darkgreen; 
  font-size: var(--master-text-size); 
  padding: 15px 0; 
  display: block; 
  width: 100%; 
  max-width: 100%; 
  box-sizing: border-box;
  word-wrap: break-word;
  overflow-wrap: break-word;
} 

.senglish { 
  color: darkblue; 
  font-size: var(--master-text-size); 
  padding: 15px 0; 
  display: block; 
  width: 100%; 
  max-width: 100%;
  margin: 0 auto;
  box-sizing: border-box;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

/* --- MOBILE STYLING OVERRIDE (For screens 600px wide or smaller) --- */
@media (max-width: 600px) {
  .ppali, 
  .senglish {
    display: block;
    width: 100% !important;
    max-width: 100% !important;
    padding: 10px 0 !important;
    margin: 0 auto !important;
  }
}
'''
DHP_CSS_GRID = '''/* Full-width layout; text-size menu sits centred above the text */
.card-grid-container {
  position: relative;
  width: 100%;
  margin-top: 15px;
  text-align: center;
  box-sizing: border-box;
  padding-left: 0;
  padding-right: 0;
}
'''

def main():
    models = {m: {'templates': inv('modelTemplates', modelName=m), 'css': inv('modelStyling', modelName=m)['css']} for m in (BI, BU, DHP)}
    new = json.loads(json.dumps(models))
    # 1. slim menu
    for m in (BI, BU):
        if '#textSizeSelect {' in new[m]['css'].split('.nightMode #textSizeSelect')[0]:
            new[m]['css'] = sub1(HEAVY, SLIM_NOTE, new[m]['css'], f'{m} heavy select css')
    # 2. Dhammapada
    css = new[DHP]['css']
    if 'calc(100% - 150px)' in css:
        css = sub1(r'\.ppali \{.*?/\* --- MOBILE STYLING OVERRIDE.*?\n\}\n', DHP_CSS_TEXT, css, 'dhp text css')
        css = sub1(r'/\* Perfect Centering Layout \*/.*\Z', DHP_CSS_GRID, css, 'dhp grid css')
    new[DHP]['css'] = css
    t = new[DHP]['templates']
    pf = t['Pali-En']['Front']
    if 'grid-side-selector' in pf:
        pf = sub1(SIDE, '\n', pf, 'dhp Pali-En side selector')
        pf = sub1(r'(<div class="card-grid-container">\s*\n)', lambda m: m.group(1) + WRAP + '\n', pf, 'dhp Pali-En container')
    t['Pali-En']['Front'] = pf
    ef = t['En-Pali']['Front']
    if 'grid-side-selector' in ef:
        ef = sub1(SIDE2, '\n', ef, 'dhp En-Pali side selector')
        ef = sub1(r'(<div class="card-grid-container">\s*\n)', lambda m: m.group(1) + WRAP + '\n', ef, 'dhp En-Pali container')
    t['En-Pali']['Front'] = ef
    changed = [(m, part) for m in models for part in ('css', 'Pali-En', 'En-Pali')
               if (models[m]['css'] != new[m]['css'] if part == 'css' else models[m]['templates'][part] != new[m]['templates'][part])]
    print('changes:', changed or 'none (already applied)')
    for m in models:
        for k in ('Pali-En', 'En-Pali'):
            fr = new[m]['templates'][k]['Front']
            print(f'  {m[:40]:40} {k}: size menus={fr.count("id=\"textSizeSelect\"")} side-selector={"grid-side-selector" in fr}')
    if not APPLY or not changed:
        print('dry run' if not APPLY else ''); return
    bk = os.path.join(ROOT, 'backups', 'size_menu_fix_before.json')
    if not os.path.exists(bk):
        json.dump(models, open(bk, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for m in models:
        if models[m]['templates'] != new[m]['templates']:
            inv('updateModelTemplates', model={'name': m, 'templates': {k: {'Front': v['Front'], 'Back': v['Back']} for k, v in new[m]['templates'].items()}})
        if models[m]['css'] != new[m]['css']:
            inv('updateModelStyling', model={'name': m, 'css': new[m]['css']})
    # verify + save copies in repo
    for m, d in (('bi', BI), ('bu', BU), ('dhp', DHP)):
        tt, cc = inv('modelTemplates', modelName=d), inv('modelStyling', modelName=d)['css']
        assert tt == new[d]['templates'] and cc == new[d]['css'], d
    out = os.path.join(ROOT, 'templates', 'dhammapada'); os.makedirs(out, exist_ok=True)
    for k, v in new[DHP]['templates'].items():
        for s in ('Front', 'Back'): open(os.path.join(out, f'{k}_{s}.html'), 'w', encoding='utf-8').write(v[s])
    open(os.path.join(out, 'styling.css'), 'w', encoding='utf-8').write(new[DHP]['css'])
    open(os.path.join(ROOT, 'templates', 'bhikkhu', 'styling.css'), 'w', encoding='utf-8').write(new[BU]['css'])
    upd = os.path.join(ROOT, 'templates', 'updated', 'Pali_Sentences_Bhikkhun\u012b_P\u0101timokkha__styling.css')
    open(upd, 'w', encoding='utf-8').write(new[BI]['css'])
    print('applied + verified; backup', bk)

main()
