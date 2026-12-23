"""One gun, one checklist: every line of his sheet with a box, what is wrong, what would be done about it, and his answer.    python -m forge2.checklist <set.pk3> <Gun> [out.html]

The same checklist for every gun of every set. Nothing in it is typed by hand: the grades, reasons and rules come out of the card (forge2/card.py; his words, whole),
the pictures out of cards/<set>/pictures/, and what would be done out of cards/<set>/plan.json, which whoever proposes the work writes:

    {"fix":   [{"gun", "rule", "kind": "broken" (it is there and does not work) or "missing" (never made), "title", "cause", "fix", "work"}],
     "prove": [{"gun", "rule", "how"}],
     "try":   [{"gun", "what", "how": [steps]}]}         how he does it himself in the game

cards/<set>/answers.json holds what he has said, {"rule", "gun" (or "all"), "pick", "words", "now", "when"}: a line answered for all is never asked again.

A failed line without a plan is shown as that, never left out. His answers come back as text he copies: `card excuse` and `card him` take his words."""
import base64
import html
import io
import json
import os
import re
import sys

NAMES = {'1_model': 'The model, from six sides', '2_held_shot_turned': 'Coming up, held, shot, turned about', '3_loaded': 'Shot, pumped and loaded, in order', '3_used': 'Used, in order',
         '4_trick': 'Its trick, in order', '5_blast': 'Its shot at a monster', '6_left_handed': 'Left-handed'}
PROOF = {'file': 'read in the file', 'launch': 'seen in the launch', 'eye': 'judged by eye', 'him': 'you'}


def words(t):
    """His page's marks into HTML. Every word stays."""
    t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', html.escape(t, quote=False))
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t))


def data(im, q=86):
    b = io.BytesIO()
    im.convert('RGB').save(b, 'JPEG', quality=q)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def hero(s, n, tmp):
    """The gun from its right side, large, on one flat colour."""
    import numpy as np
    from PIL import Image
    from . import view
    from .mesh import read_md3
    parts = ('body', 'charge', 'spin', 'bolt', 'trigger') + (('heldbody',) if s.g[n]['works'] == 'fist' else ())
    sk, M = np.asarray(Image.open(s.out(s.skin(n), tmp)).convert('RGB')), []
    for f in s.model(n, parts):
        M += [(np.asarray(V, float), np.asarray(F).reshape(-1, 3), np.asarray(U, float), sk, None) for _, V, F, U in read_md3(s.out(f, tmp))]
    P = np.concatenate([m[0] for m in M])
    c, r = (P.min(0) + P.max(0)) / 2, np.linalg.norm(P.max(0) - P.min(0)) / 2
    w = np.array((.10, -1, .10)) / np.linalg.norm((.10, -1, .10))
    im = view.draw(M, c + w * r * 3.7, c, size=(1700, 1100), fov=32, over=2)
    a = np.asarray(im.convert('RGB') if hasattr(im, 'convert') else im).astype(int)
    rows = np.where((np.abs(a - a[:, :3].mean(1, keepdims=True)).max(2) > 14).sum(1) > 3)[0]              # where the gun is
    cols = np.where((np.abs(a - a[:, :3].mean(1, keepdims=True)).max(2) > 14).sum(0) > 3)[0]
    y0, y1, x0, x1 = max(rows[0] - 50, 0), rows[-1] + 50, max(cols[0] - 40, 0), cols[-1] + 40
    a = a[y0:y1, x0:x1]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)), '#%02x%02x%02x' % tuple(a[0, :5].mean(0).astype(int)), '#%02x%02x%02x' % tuple(a[-1, :5].mean(0).astype(int))


def main(pk3, n, to=None):
    from PIL import Image
    from . import card
    from .shipped import Shipped
    s = Shipped(pk3)
    d = card.home(s)
    assert n in s.guns, 'no such gun: ' + ', '.join(s.guns)
    C, R = card.grade(s, d, card.known(s, d)), card.rules()
    plan = card.load(os.path.join(d, 'plan.json'), {})
    of = lambda k: {e['rule']: e for e in plan.get(k, []) if e['gun'] == n}
    fix, prove = of('fix'), of('prove')
    said = {a['rule']: a for a in card.load(os.path.join(d, 'answers.json'), []) if a['gun'] in (n, 'all')}
    text, group, same = {r[0]: r[2] for r in R}, {r[0]: r[1] for r in R}, {}
    for a, b in card.SAME.items():
        same.setdefault(b, []).append(a)
    mine = [(r[0], C[r[0]][n]) for r in R if n in C[r[0]]]
    head = [(i, v) for i, v in mine if i not in card.SAME]                                                  # a point that only repeats a line is told with that line
    by = lambda v: [(i, x) for i, x in head if x['verdict'] == v]
    bad, open_, good, exc, no = (by(v) for v in (card.FAIL, card.OPEN, card.PASS, card.EXCUSED, card.NOT))
    e = html.escape

    def rule(i):
        t = '<p>%s</p>' % words(text[i])
        return t + ''.join('<p class="too">Your point %s says it too: %s</p>' % (p[1:], words(text[p])) for p in same.get(i, []) if n in C[p])

    def seen(v, only=None):
        return '; '.join(e(w) + ' <i>(%s)</i>' % PROOF.get(k, 'the card') for k, ok, w in v['why'] if only is None or ok is only) or 'No proof yet'

    def pics(v):
        out = ''
        for k, ok, w in v['why']:
            m = re.search(r'\((\w+_[789]\d*_\w+\.jpg)\)', w)                                                # a picture made for this one fault
            if m and ok is not True and os.path.exists(os.path.join(d, 'pictures', m[1])):
                out += '<div class="scroll"><img class="strip" alt="%s" src="%s"></div>' % (e(w), data(Image.open(os.path.join(d, 'pictures', m[1]))))
        return out

    def line(i, v):
        """One line of the sheet: its box, his rule whole, and what is known."""
        p, c = fix.get(i), {card.FAIL: 'no', card.OPEN: 'q'}.get(v['verdict'], 'ok')
        t = '<li class="%s" data-s="%s"><span class="box" role="img" aria-label="%s"></span><div><p class="num">%s</p><div class="rule">%s</div>' % (c, c, dict(ok='good', no='wrong', q='not proved')[c], i.replace('P', 'Point '), rule(i))
        if c == 'ok':
            return t + '<p class="seen">%s</p></div></li>' % seen(v)
        if c == 'q':
            return t + '<dl><dt>So far</dt><dd>%s</dd><dt>To prove it</dt><dd>%s</dd></dl></div></li>' % (seen(v), e(prove.get(i, {}).get('how', 'No plan written yet.')))
        q = p or dict(kind='broken', title='Line %s' % i, cause='Not looked into yet.', fix='No plan written yet.', work='Not known')
        if i in said:
            a = said[i]
            return t + '<h3>%s: %s</h3>%s<dl><dt>Seen</dt><dd>%s</dd><dt>You said</dt><dd><b>%s</b>%s</dd><dt>Now</dt><dd>%s</dd></dl></div></li>' % (
                'Never made' if q['kind'] == 'missing' else 'Broken', e(q['title']), pics(v), seen(v, False), e(a['pick']), e('. "%s"' % a['words']) if a['words'] else '', e(a['now']))
        return t + ('<h3>%s: %s</h3>%s<dl><dt>Seen</dt><dd>%s</dd><dt>Why</dt><dd>%s</dd><dt>I would</dt><dd>%s</dd><dt>It takes</dt><dd>%s</dd></dl><div class="say" data-rule="%s" data-title="%s"><button type="button" data-a="Fix it">Fix it</button>'
                    '<button type="button" data-a="Excuse it">Excuse it</button><button type="button" data-a="Talk first">Talk first</button><label>In your words <input id="w-%s" type="text" autocomplete="off"></label></div></div></li>') % (
            'Never made' if q['kind'] == 'missing' else 'Broken', e(q['title']), pics(v), seen(v, False), e(q['cause']), e(q['fix']), e(q['work']), i, e(q['title'], quote=True), i)
    never = [x for x in bad if fix.get(x[0], {}).get('kind') == 'missing']
    broken = [x for x in bad if x not in never]
    rows, G = '', []
    for i, v in head:
        G += [group[i]] * (group[i] not in G)
    for g in G:
        k = [line(i, v) for i, v in head if group[i] == g and v['verdict'] != card.NOT]
        if k:
            rows += '<section class="part"><h2>%s</h2><ul>%s</ul></section>' % (e(g.split(':')[0].capitalize()), ''.join(k))
    im, top, low = hero(s, n, os.path.join(d, 'read'))
    sheets = ''
    for f in sorted(os.listdir(os.path.join(d, 'pictures'))):
        k = f[len(n) + 1:-4]
        if f.lower().startswith(n.lower() + '_') and k in NAMES:
            sheets += '<details><summary>%s</summary><div class="scroll"><img class="sheet" alt="%s" src="%s"></div></details>' % (NAMES[k], e(NAMES[k]), data(Image.open(os.path.join(d, 'pictures', f)), 78))
    tries = ''.join('<h3>%s</h3><ol>%s</ol>' % (e(x['what']), ''.join('<li>%s</li>' % e(y) for y in x['how'])) for x in plan.get('try', []) if x['gun'] == n)
    ask = [i for i, _ in bad if i not in said]
    notes = [x['what'] for x in card.load(os.path.join(d, 'notes.json'), []) if x['gun'] == n]
    verdict = 'Not ready' if bad else 'Nothing wrong, not all proved' if open_ else 'Ready'
    tag = s.g[n]['tag']
    out = PAGE
    for k, v in dict(TITLE=e(tag + ' checklist'), TAG=e(tag), SET=e(re.sub(r'\s+', ' ', s.title)), FILE=e(os.path.basename(s.pk3)), VERDICT=verdict, HERO=data(im, 90), TOP=top, LOW=low, ALL=str(len(broken + never + open_ + good + exc)), NB=str(len(broken)), NM=str(len(never)), NO=str(len(open_)), NG=str(len(good + exc)),
                     ROWS=rows, TRY=tries and '<section class="band try"><div class="in"><h2>Try it yourself</h2>%s</div></section>' % tries, ANSWERS='' if ask else 'hidden', NOTES=''.join('<li>%s</li>' % e(x) for x in notes), SHEETS=sheets, LEFT=', '.join('line ' + i for i, _ in no) or 'none', NAME=json.dumps('%s, %s' % (tag, os.path.basename(s.pk3))), KEY=json.dumps('f2check-%s-%s' % (s.sha[:12], n))).items():
        out = out.replace('@%s@' % k, v)
    to = to or os.path.join(d, '%s_checklist.html' % n)
    open(to, 'w', encoding='utf-8').write(out)
    print('%s: %d broken, %d never made, %d not proved, %d good. %s, %.1f MB' % (n, len(broken), len(never), len(open_), len(good + exc), to, os.path.getsize(to) / 1e6))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>@TITLE@</title>
<meta name="claude:search" content="A one-weapon checklist for a VR gun in Doom. It shows the gun large, then every rule with a box: good, wrong or not proved, with the proof and the fix. The reader filters the list, picks fix, excuse or talk first for each fault and copies the answers.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=Barlow:wght@400;600&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#15171b);--ink:light-dark(#16181d,#ececec);--soft:light-dark(#565c68,#a9afba);--line:light-dark(#d5d8de,#343841);--red:light-dark(#b8231a,#ff7b6e);--wood:light-dark(#8a4b17,#dc9a5e);--field:light-dark(#f3ece5,#221c17)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Barlow,Arial,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-weight:600;line-height:1.08;margin:0;text-wrap:balance}h2{font-size:34px}h3{font-size:25px}p{margin:0}
.band{padding:clamp(28px,4vw,52px) max(5vw,16px)}.in{max-width:1180px;margin:auto}.lead{max-width:64ch;color:var(--soft);margin:8px 0 24px}
.scroll{overflow-x:auto}img{display:block;max-width:100%}code{overflow-wrap:anywhere;font-size:.92em}i{font-style:normal;color:var(--soft)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>
<style>header{background:linear-gradient(@TOP@,@LOW@);color:#fff}header .in{display:grid;gap:6px}header h1{font-size:clamp(38px,6vw,52px)}header img{width:100%;margin:8px 0}header p{color:#d6dbe5}
.nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:6px}.nums button{border:0;border-top:3px solid #ffffff55;color:#fff;padding:8px 0;text-align:left;font-weight:400;background:none}.nums b{display:block;font:600 42px/1 "Barlow Condensed","Arial Narrow",sans-serif;white-space:nowrap}.nums button[aria-pressed=true]{background:none;color:#fff;border-color:#fff}.nums button:hover{border-color:#fff}@media(max-width:600px){.nums b{font-size:30px}.nums button{font-size:14px}}</style>
<header class="band"><div class="in"><h1>@TAG@: @VERDICT@</h1><p>@SET@, <code>@FILE@</code></p><img alt="@TAG@ from its right side" src="@HERO@">
<div class="nums" role="group" aria-label="Show"><button type="button" data-f="all" aria-pressed="true"><b>@ALL@</b>all lines</button><button type="button" data-f="no" aria-pressed="false"><b>@NB@ + @NM@</b>broken + never made</button><button type="button" data-f="q" aria-pressed="false"><b>@NO@</b>not proved</button><button type="button" data-f="ok" aria-pressed="false"><b>@NG@</b>good</button></div></div></header>
<style>.part h2{padding-bottom:10px;border-bottom:2px solid var(--ink)}.part{margin-bottom:44px}.part ul{list-style:none;margin:0;padding:0}.part li{display:grid;grid-template-columns:30px minmax(0,1fr);gap:16px;max-width:none;margin:0;padding:20px 0;border-bottom:1px solid var(--line)}
.box{width:28px;height:28px;border:2px solid var(--soft);margin-top:1px;display:grid;place-items:center}.ok .box{background:#4d5563;border-color:#4d5563}.ok .box::after{content:"";width:7px;height:14px;border:solid #fff;border-width:0 3px 3px 0;transform:translateY(-2px) rotate(45deg)}.no .box{background:#b8231a;border-color:#b8231a}.no .box::after{content:"";width:18px;height:18px;background:linear-gradient(45deg,transparent 43%,#fff 43% 57%,transparent 57%),linear-gradient(-45deg,transparent 43%,#fff 43% 57%,transparent 57%)}
.num{font-weight:600;font-size:14px;color:var(--soft)}.rule{max-width:78ch}.too{margin-top:6px;color:var(--soft)}.seen{margin-top:8px;max-width:78ch;color:var(--soft)}.no h3{color:var(--red);margin:14px 0 10px}dl{display:grid;grid-template-columns:96px minmax(0,1fr);gap:6px 18px;margin:12px 0 0}dt{font-weight:600}dd{margin:0;max-width:74ch}.strip{min-width:700px;width:100%}
.say{display:flex;flex-wrap:wrap;gap:8px;align-items:end;margin-top:16px}button{font:600 16px Barlow,Arial,sans-serif;min-height:44px;padding:0 18px;border:2px solid var(--ink);background:none;color:var(--ink);cursor:pointer}button[aria-pressed=true],.go{background:var(--ink);color:var(--bg)}button:focus-visible,input:focus-visible,summary:focus-visible,textarea:focus-visible{outline:3px solid var(--wood);outline-offset:2px}.say label{flex:1 1 240px;font-size:14px;color:var(--soft)}input{display:block;width:100%;height:44px;font:16px Barlow,Arial,sans-serif;padding:0 10px;border:1px solid var(--soft);background:var(--bg);color:var(--ink)}[hidden]{display:none!important}
@media(max-width:600px){dl{grid-template-columns:minmax(0,1fr);gap:0}dd{margin-bottom:8px}.part li{gap:12px}}</style>
<main class="band"><div class="in">@ROWS@<p class="lead">Does not apply to this gun: @LEFT@.</p></div></main>
<style>#answers{background:var(--field)}textarea{width:100%;min-height:210px;font:16px/1.5 Barlow,Arial,sans-serif;padding:12px;border:1px solid var(--soft);background:var(--bg);color:var(--ink);margin-bottom:12px}#did{margin-left:12px;color:var(--soft)}ol{padding-left:22px;max-width:74ch}ol li{margin:5px 0}.try h3{margin-top:18px}</style>
@TRY@<section class="band" id="answers" @ANSWERS@><div class="in"><h2>Your answers</h2><p class="lead">This fills in as you pick. Copy it and paste it to me.</p><label for="out">Answers</label><textarea id="out" readonly></textarea><button class="go" id="copy" type="button">Copy my answers</button><span id="did" role="status"></span></div></section>
<style>summary{cursor:pointer;min-height:44px;padding:9px 0;font-weight:600}details{border-top:1px solid var(--line)}.sheet{min-width:900px;width:100%}.notes li{margin:6px 0;max-width:74ch}</style>
<section class="band"><div class="in"><h2>The pictures it was judged by</h2><p class="lead">The green cloth is your avatar's sleeve.</p>@SHEETS@<ul class="notes">@NOTES@</ul></div></section>
<script>{
const key=@KEY@,name=@NAME@,boxes=[...document.querySelectorAll('.say')],out=document.getElementById('out'),did=document.getElementById('did');
let st={};
const draw=()=>{for(const b of boxes){const a=st[b.dataset.rule]||{};for(const x of b.querySelectorAll('button'))x.setAttribute('aria-pressed',String(x.dataset.a===a.pick));const i=b.querySelector('input');if(i.value!==(a.words||''))i.value=a.words||''}
out.value=name+'\\n'+boxes.map(b=>{const a=st[b.dataset.rule]||{};return 'Line '+b.dataset.rule+', '+b.dataset.title+': '+(a.pick||'no answer yet')+(a.words?' ("'+a.words+'")':'')}).join('\\n')};
const keep=()=>{try{localStorage.setItem(key,JSON.stringify(st))}catch(e){}draw()};
for(const b of boxes){const r=b.dataset.rule;b.addEventListener('click',e=>{const p=e.target.dataset.a;if(!p)return;const a=st[r]||(st[r]={});a.pick=a.pick===p?'':p;keep()});b.querySelector('input').addEventListener('input',e=>{(st[r]||(st[r]={})).words=e.target.value;keep()})}
document.getElementById('copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(out.value);did.textContent='Copied'}catch(e){out.focus();out.select();did.textContent='Selected. Copy it from the box'}});
const fs=[...document.querySelectorAll('[data-f]')];for(const f of fs)f.addEventListener('click',()=>{for(const x of fs)x.setAttribute('aria-pressed',String(x===f));for(const l of document.querySelectorAll('.part li'))l.hidden=f.dataset.f!=='all'&&l.dataset.s!==f.dataset.f;for(const q of document.querySelectorAll('.part'))q.hidden=!q.querySelector('li:not([hidden])')});
const start=d=>{try{st=d&&d.st||JSON.parse(localStorage.getItem(key))||{}}catch(e){st={}}draw()};
const hot=window.claude&&window.claude.hot;if(hot&&hot.snapshot)hot.snapshot(()=>({st}));if(hot&&hot.ready)hot.ready(start);else start(hot&&hot.data);draw();
}</script></body></html>
"""

if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:4])
