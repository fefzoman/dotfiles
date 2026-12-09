const assert=require('node:assert/strict');
const model=require('../references/examples/failure-window-model.js');
const expected={most:[[41,0,1],[42,0,0],[42,1,1]],least:[[41,0,1],[41,1,2],[42,1,1]],atomic:[[41,0,1],[41,0,1],[42,1,1]]};
for(const [policy,cases] of Object.entries(expected)) for(let i=0;i<3;i++){const s=model(policy,i);assert.deepEqual([s.resume,s.before,s.after],cases[i]);}
assert.equal(model('atomic',1).staged,true);
assert.throws(()=>model('bad',1));assert.throws(()=>model('most',3));
console.log('9 scenario outcomes, staged transaction, and 2 invalid inputs passed');
