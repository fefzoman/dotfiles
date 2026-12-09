const assert=require('node:assert/strict');const {execFileSync}=require('node:child_process');const path=require('node:path');const root=path.join(__dirname,'..');const {compute}=require('../assets/calculator.js');
const spec=JSON.parse(execFileSync('python3',['-c',`import sys,json;sys.path.insert(0,sys.argv[1]);from calculator import compile_spec;print(json.dumps(compile_spec(json.load(open(sys.argv[2])))))`,path.join(root,'scripts'),path.join(root,'references/examples/kafka-capacity-spec.json')],{encoding:'utf8'}));
const defaults=Object.fromEntries(spec.inputs.map(f=>[f.id,f.default]));const calc=x=>compute(spec,{...defaults,...x});
const r=calc({});assert.equal(r.values.raw_mb,15.36);assert.equal(r.values.hours,1);assert.equal(r.values.backlog,21600000);assert(Math.abs(r.values.disk_tb-1.327104)<1e-9);assert.equal(r.values.min_partitions,null);assert.equal(r.values.producers,null);
assert.equal(calc({leader:.5,producer:3000}).values.min_partitions,16);assert.equal(calc({leader:.5,producer:3000}).values.producers,5);
assert.equal(calc({service:12000}).values.hours,null);assert.equal(calc({service:10000}).values.hours,null);assert.equal(calc({outage:0}).values.hours,0);assert.equal(calc({outage:0,service:10000}).values.hours,null);
for(const patch of [{copies:5},{avg:20000},{partitions:1.5},{utilization:0},{leader:0},{peak:null},{peak:Infinity},{stored:1e308}])assert(calc(patch).error,JSON.stringify(patch));
console.log('12 numeric/unknown checks and 8 invalid scenarios passed.');
