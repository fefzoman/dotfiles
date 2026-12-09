"""Compile declarative calculators; no eval, external dependencies or arbitrary code."""
import ast, html, json, math, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r'[a-z][a-z0-9_]*\Z')
OPS = {ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.Div:'/',ast.Mod:'%',ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>=',ast.Eq:'==',ast.NotEq:'!='}
FUNCS = {'ceil':1,'floor':1,'abs':1,'known':1,'min':2,'max':2}

def compile_expr(text, names):
    if not isinstance(text,str) or len(text)>1000: raise ValueError('Expression must be a string of at most 1000 characters')
    def walk(n):
        if isinstance(n, ast.Constant) and (n.value is None or type(n.value) in (int,float,bool)):
            if n.value is not None and not math.isfinite(n.value): raise ValueError('Nonfinite constant')
            return ['literal',n.value]
        if isinstance(n,ast.Name) and n.id in names: return ['ref',n.id]
        if isinstance(n,ast.BinOp) and type(n.op) in OPS: return [OPS[type(n.op)],walk(n.left),walk(n.right)]
        if isinstance(n,ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in OPS: return [OPS[type(n.ops[0])],walk(n.left),walk(n.comparators[0])]
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd,ast.Not)): return ['neg' if isinstance(n.op,ast.USub) else 'pos' if isinstance(n.op,ast.UAdd) else 'not',walk(n.operand)]
        if isinstance(n,ast.IfExp): return ['if',walk(n.test),walk(n.body),walk(n.orelse)]
        if isinstance(n,ast.BoolOp): return ['and' if isinstance(n.op,ast.And) else 'or',*[walk(x) for x in n.values]]
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in FUNCS and len(n.args)==FUNCS[n.func.id] and not n.keywords: return [n.func.id,*map(walk,n.args)]
        raise ValueError(f'Unsupported expression or unknown/forward reference: {ast.unparse(n)}')
    try: return walk(ast.parse(text,mode='eval').body)
    except SyntaxError as e: raise ValueError(f'Invalid expression: {text}') from e

def string(v,label):
    if not isinstance(v,str) or not v.strip(): raise ValueError(f'{label} must be nonempty text')
    return v

def finite(v): return type(v) in (int,float) and math.isfinite(v)

def compile_spec(s):
    if not isinstance(s,dict): raise ValueError('Calculator must be an object')
    ident=string(s.get('id'),'id')
    if not NAME.fullmatch(ident): raise ValueError('Calculator ID must use lowercase letters, digits, underscores')
    c={'id':ident,'title':string(s.get('title'),'title'),'assumptions':string(s.get('assumptions'),'assumptions'),'inputs':[],'outputs':[],'constraints':[],'bars':[]}
    names=set()
    def field(f):
        k=string(f.get('id'),'field id')
        if not NAME.fullmatch(k) or k in names or k in ('__proto__','constructor','prototype'): raise ValueError(f'Invalid/duplicate field: {k}')
        return {'id':k,'label':string(f.get('label'),'label'),'unit':str(f.get('unit',''))}
    if not s.get('inputs') or not s.get('outputs'): raise ValueError('Inputs and outputs required')
    for f in s['inputs']:
        d=field(f); d.update(default=f.get('default'),optional=f.get('optional',False),integer=f.get('integer',False))
        if type(d['optional']) is not bool or type(d['integer']) is not bool: raise ValueError('optional/integer must be boolean')
        for k in ('min','max'):
            if k in f:
                if not finite(f[k]): raise ValueError(f'Invalid {k}')
                d[k]=f[k]
        if d.get('min',-math.inf)>d.get('max',math.inf): raise ValueError('min exceeds max')
        v=d['default']
        if v is None:
            if not d['optional']: raise ValueError('Required default missing')
        elif not finite(v) or not d.get('min',-math.inf)<=v<=d.get('max',math.inf) or (d['integer'] and int(v)!=v): raise ValueError(f'Invalid default: {d["id"]}')
        c['inputs'].append(d); names.add(d['id'])
    for f in s.get('constraints',[]): c['constraints'].append({'expr':compile_expr(f['expr'],names),'message':string(f.get('message'),'constraint message')})
    for f in s['outputs']:
        d=field(f); d.update(expr=compile_expr(f['expr'],names),unknown=string(f.get('unknown','Unknown / not applicable'),'unknown'))
        c['outputs'].append(d); names.add(d['id'])
    for b in s.get('bars',[]):
        ids=b['fields'];
        if not isinstance(ids,list) or len(ids)<2 or len(set(ids))!=len(ids) or not set(ids)<=names: raise ValueError('Invalid bar fields')
        fs={f['id']:f for f in c['inputs']+c['outputs']}
        if len({fs[k]['unit'] for k in ids})!=1: raise ValueError('Bars require common units')
        c['bars'].append({'label':string(b.get('label'),'bar label'),'fields':ids})
    return c

def esc(s): return html.escape(str(s),quote=True)
def json_script(x): return json.dumps(x,ensure_ascii=True,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
def render(c,r):
    i=c['id']; h=[f'<section class="obj-panel calc" data-object="custom" data-component="calculator" data-source="calc-{i}" id="calc-{i}"><h3>{esc(c["title"])}</h3><p id="{i}-assumptions">{esc(c["assumptions"])}</p>',f'<form hidden aria-describedby="{i}-assumptions" data-calc-form><div class="calc-fields">']
    for f in c['inputs']:
        k=f['id']; label=esc(f['label']+(' ('+f['unit']+')' if f['unit'] else '')); attrs=''.join(f' {x}="{esc(f[x])}"' for x in ('min','max') if x in f); v='' if f['default'] is None else esc(f['default']); step='1' if f['integer'] else 'any'
        h.append(f'<label for="{i}-{k}">{label}<input type="number" id="{i}-{k}" name="{k}" step="{step}" value="{v}"{attrs}{"" if f["optional"] else " required"}></label>')
    h.append('</div><button type="reset">Reset assumptions</button></form><noscript><p>JavaScript is disabled. Default scenario inputs:</p><dl class="calc-results">')
    for f in c['inputs']:
        h.append(f'<div><dt>{esc(f["label"])}</dt><dd>{esc(r["formatted"][f["id"]])}</dd></div>')
    h.append('</dl></noscript><p data-calc-error role="status"></p><div data-calc-results><dl class="calc-results" aria-live="polite">')
    for f in c['outputs']:
        k=f['id']; h.append(f'<div><dt>{esc(f["label"])}</dt><dd id="{i}-{k}">{esc(r["formatted"][k])}</dd></div>')
    h.append('</dl>')
    fs={f['id']:f for f in c['inputs']+c['outputs']}
    for n,b in enumerate(c['bars']):
        vals=[r['values'][k] for k in b['fields']]; valid=all(v is not None and v>=0 for v in vals); scale=max([1,*vals]) if valid else 1
        h.append(f'<figure data-object="bars" data-source="calc-{i}-bars-{n}" data-calc-bars="{n}"'+('' if valid else ' hidden')+'><ol class="obj-bars">')
        for k in b['fields']:
            f=fs[k]; h.append(f'<li><span>{esc(f["label"])}</span><strong data-calc-label="{k}">{esc(r["formatted"][k])}</strong><meter aria-label="{esc(f["label"]+" "+f["unit"])}" data-calc-meter="{k}" min="0" max="{scale}" value="{r["values"][k] if valid else 0}"></meter></li>')
        h.append(f'</ol><figcaption>{esc(b["label"])} · Common scale: 0–<span data-calc-scale>{scale:g}</span> {esc(fs[b["fields"][0]]["unit"])}</figcaption></figure>')
    h.append(f'</div><script type="application/json" data-calc-spec>{json_script(c)}</script></section>')
    return '\n'.join(h)

def expand(fragment,paths):
    specs=[compile_spec(json.loads(Path(p).read_text(encoding='utf-8'))) for p in paths]
    if len({s['id'] for s in specs})!=len(specs): raise ValueError('Duplicate calculator IDs')
    try:
        proc=subprocess.run(['node',str(ROOT/'assets/calculator.js'),'--defaults'],input=json_script(specs),text=True,capture_output=True,timeout=10,check=True)
        defaults=json.loads(proc.stdout)
    except (OSError,subprocess.SubprocessError,ValueError) as e: raise ValueError(f'Calculator default evaluation failed: {getattr(e,"stderr",None) or e}') from e
    for c,r in zip(specs,defaults):
        slot=f'<div data-calculator-slot="{c["id"]}"></div>'
        if fragment.count(slot)!=1: raise ValueError(f'Expected exactly one slot: {slot}')
        fragment=fragment.replace(slot,render(c,r))
    if re.search(r'data-calculator-slot\s*=',fragment): raise ValueError('Unresolved calculator slot')
    return fragment+'\n<script>\n'+(ROOT/'assets/calculator.js').read_text()+'\n</script>'
