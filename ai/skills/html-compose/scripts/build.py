#!/usr/bin/env python3
"""Assemble a trusted authored main fragment into a standalone page or local bundle."""
import argparse
import html
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
FILES=('theme.js','design-system.css','objects.css','design-system.js','objects.js')

class Headings(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.items=[]; self.active=None; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids: raise ValueError(f'Duplicate id: {a["id"]}')
            self.ids.add(a['id'])
        if tag=='h2':
            if not a.get('id'): raise ValueError('Each h2 needs an id for navigation')
            self.active=[a['id'],[]]
        if tag in ('html','head','body','main'): raise ValueError('Provide a main fragment, not a complete HTML document')
    def handle_data(self,data):
        if self.active: self.active[1].append(data)
    def handle_endtag(self,tag):
        if tag=='h2' and self.active:
            self.items.append((self.active[0], ' '.join(''.join(self.active[1]).split()))); self.active=None

def assemble(fragment,title,description,edition='Document',bundle=False,extra_css=''):
    h=Headings(); h.feed(fragment); h.close()
    shell=(ASSETS/'starter.html').read_text(encoding='utf-8')
    esc=lambda s:html.escape(s,quote=True)
    shell=shell.replace('<title>Document title</title>',f'<title>{esc(title)}</title>').replace('content="Document description"',f'content="{esc(description)}"').replace('<span class="edition">Document</span>',f'<span class="edition">{esc(edition)}</span>')
    nav=''.join(f'<li><a href="#{esc(i)}"><span>{n:02}</span>{esc(t)}</a></li>' for n,(i,t) in enumerate(h.items,1))
    shell=shell.replace('<li><a href="#section-1"><span>01</span>Section title</a></li>',nav)
    if bundle:
        for name in FILES: shell=shell.replace(f'"{name}"',f'"assets/{name}"')
    else:
        for name in FILES:
            data=(ASSETS/name).read_text(encoding='utf-8')
            if name.endswith('.css'):
                shell=shell.replace(f'<link rel="stylesheet" href="{name}">',f'<style>\n{data}\n</style>')
            elif name=='theme.js':
                shell=shell.replace(f'<script src="{name}"></script>',f'<script>\n{data}\n</script>')
            else:
                shell=shell.replace(f'<script src="{name}" defer></script>','')
                shell=shell.replace('</body>',f'<script>\n{data}\n</script></body>')
    if extra_css:
        if re.search(r"</style", extra_css, re.I): raise ValueError("Extra CSS contains closing style tag")
        shell=shell.replace("</head>","<style>\n"+extra_css+"\n</style></head>",1)
    # Insert content last so asset substitutions cannot change authored markup.
    shell=re.sub(r'(<main id="main">).*?(</main>)',lambda m:m[1]+fragment+m[2],shell,count=1,flags=re.S)
    return shell

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fragment',type=Path); p.add_argument('output',type=Path)
    p.add_argument('--title',required=True); p.add_argument('--description',default=''); p.add_argument('--edition',default='Document')
    p.add_argument('--require-objects',action='store_true'); p.add_argument('--bundle',action='store_true')
    p.add_argument('--css',type=Path,help='Scoped content-specific stylesheet to inline')
    p.add_argument('--calculator',type=Path,action='append',default=[],help='Declarative calculator JSON; repeat for multiple slots')
    p.add_argument('--verify',action='store_true',help='Run existing browser verifier after successful structural checks')
    p.add_argument('--cases',type=Path,help='Browser case JSON; implies --verify')
    a=p.parse_args()
    if a.fragment.resolve()==a.output.resolve(): p.error('Output must differ from fragment')
    if a.cases and (not a.cases.is_file() or a.cases.resolve()==a.output.resolve()):
        p.error('--cases must be an existing file distinct from output')
    try:
        fragment=a.fragment.read_text(encoding='utf-8'); css=a.css.read_text(encoding='utf-8') if a.css else ''
        if a.calculator:
            from calculator import expand
            fragment=expand(fragment,a.calculator); css+=(ASSETS/'calculator.css').read_text(encoding='utf-8')
        elif 'data-calculator-slot=' in fragment: raise ValueError('Calculator slot requires --calculator')
        result=assemble(fragment,a.title,a.description,a.edition,a.bundle,css)
    except (OSError,ValueError,KeyError,TypeError,OverflowError) as e: p.exit(1,f'{e}\n')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    if a.bundle:
        dest=a.output.parent/'assets'; dest.mkdir(exist_ok=True)
        for name in FILES:
            target=dest/name; src=ASSETS/name
            if target.exists() and target.read_bytes()!=src.read_bytes(): p.error(f'Conflicting existing asset: {target}')
        for name in FILES:
            if not (dest/name).exists(): shutil.copy2(ASSETS/name,dest/name)
    a.output.write_text(result,encoding='utf-8')
    for validator in ('check_objects.py','check_diagrams.py'):
        cmd=[sys.executable,str(ROOT/'scripts'/validator),*(['--require-objects'] if a.require_objects and validator=='check_objects.py' else []),str(a.output)]
        if subprocess.run(cmd).returncode:
            p.exit(1,f'Structural validation failed: {validator}; browser not run.\n')
    print(f'Built {a.output} ({len(result.encode()):,} bytes).',flush=True)
    if a.verify or a.cases:
        node=shutil.which('node')
        if not node:
            p.exit(2,'Browser verification incomplete: Node is not installed.\n')
        cmd=[node,str(ROOT/'scripts'/'verify.mjs'),str(a.output)]
        if a.cases: cmd+=['--cases',str(a.cases)]
        try:
            status=subprocess.run(cmd).returncode
        except OSError as e:
            p.exit(2,f'Browser verification incomplete: {e}\n')
        if status:
            p.exit(2 if status==2 else 1,'Browser verification incomplete.\n' if status==2 else 'Browser verification failed.\n')
if __name__=='__main__': main()
