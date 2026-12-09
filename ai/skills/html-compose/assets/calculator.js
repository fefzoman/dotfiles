/* Restricted expression tree interpreter. Never evaluates arbitrary source text. */
(function () {
  'use strict';
  const finite = x => typeof x === 'number' && Number.isFinite(x);
  function evaluate(tree, values) {
    const [op, ...args] = tree;
    if (op === 'literal') return args[0];
    if (op === 'ref') return Object.hasOwn(values,args[0]) ? values[args[0]] : null;
    const get = i => evaluate(args[i],values);
    const a = get(0);
    if (op === 'known') return a !== null;
    if (op === 'if') return a === null ? null : get(a ? 1 : 2);
    if (op === 'and' || op === 'or') {
      for (let i=0;i<args.length;i++) { const v=get(i); if(v===null) return null; if(op==='and'&&!v) return false; if(op==='or'&&v) return true; }
      return op==='and';
    }
    if (a === null) return null;
    if(op==='not') return !a;
    if(op==='neg') return -a;
    if(op==='pos') return +a;
    if(op==='ceil') return Math.ceil(a);
    if(op==='floor') return Math.floor(a);
    if(op==='abs') return Math.abs(a);
    const b=get(1); if(b===null) return null;
    switch(op) {
      case '+': return a+b; case '-': return a-b; case '*': return a*b; case '/': return a/b;
      case '%': return ((a%b)+b)%b;
      case '<': return a<b; case '<=': return a<=b; case '>': return a>b; case '>=': return a>=b;
      case '==': return a===b; case '!=': return a!==b; case 'min': return Math.min(a,b); case 'max': return Math.max(a,b);
      default: throw new Error('Invalid expression operation');
    }
  }
  const format = (v,unit) => (Math.abs(v)>=1e12 || (v!==0&&Math.abs(v)<0.0001) ? v.toExponential(4) : new Intl.NumberFormat('en',{maximumSignificantDigits:5}).format(v))+(unit?' '+unit:'');
  function compute(s,input) {
    const values=Object.create(null), formatted=Object.create(null);
    for (const f of s.inputs) {
      const v=input[f.id];
      if(v===null&&f.optional) { values[f.id]=null; formatted[f.id]='Unknown'; continue; }
      if(!finite(v)||v<(f.min??-Infinity)||v>(f.max??Infinity)||(f.integer&&!Number.isInteger(v))) return {error:'Invalid input: '+f.label};
      values[f.id]=v; formatted[f.id]=format(v,f.unit);
    }
    for (const c of s.constraints) if(evaluate(c.expr,values)!==true) return {error:c.message};
    for (const f of s.outputs) {
      const v=evaluate(f.expr,values);
      if(v!==null&&!finite(v)) return {error:'Result outside numeric range: '+f.label};
      values[f.id]=v; formatted[f.id]=v===null?f.unknown:format(v,f.unit);
    }
    return {values,formatted};
  }
  if(typeof module!=='undefined'&&module.exports) {
    module.exports={compute,evaluate};
    if(require.main===module&&process.argv.includes('--defaults')) {
      const specs=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
      const results=specs.map(s=>compute(s,Object.fromEntries(s.inputs.map(f=>[f.id,f.default]))));
      if(results.some(r=>r.error)) { console.error(results.filter(r=>r.error)); process.exitCode=1; }
      else process.stdout.write(JSON.stringify(results));
    }
    return;
  }
  for(const root of document.querySelectorAll('[data-component="calculator"]')) {
    const spec=JSON.parse(root.querySelector('[data-calc-spec]').textContent), form=root.querySelector('[data-calc-form]');
    const results=root.querySelector('[data-calc-results]'), error=root.querySelector('[data-calc-error]');
    function update() {
      const data=Object.fromEntries(spec.inputs.map(f=>{const el=form.elements.namedItem(f.id); return [f.id,el.value===''&&!el.validity.badInput?null:el.valueAsNumber];}));
      const r=compute(spec,data); error.textContent=r.error??''; results.hidden=!!r.error;
      if(r.error) return;
      for(const f of spec.outputs) root.querySelector('#'+spec.id+'-'+f.id).textContent=r.formatted[f.id];
      spec.bars.forEach((b,i)=>{
        const fig=root.querySelector('[data-calc-bars="'+i+'"]'), vals=b.fields.map(k=>r.values[k]);
        fig.hidden=vals.some(v=>!finite(v)||v<0); if(fig.hidden)return;
        const max=Math.max(1,...vals); fig.querySelector('[data-calc-scale]').textContent=format(max,'');
        for(const k of b.fields){const m=fig.querySelector('[data-calc-meter="'+k+'"]'); m.max=max; m.value=r.values[k]; fig.querySelector('[data-calc-label="'+k+'"]').textContent=r.formatted[k];}
      });
    }
    form.addEventListener('input',update); form.addEventListener('submit',e=>{e.preventDefault();update();}); form.addEventListener('reset',()=>requestAnimationFrame(update));
    update(); form.hidden=false;
  }
})();
