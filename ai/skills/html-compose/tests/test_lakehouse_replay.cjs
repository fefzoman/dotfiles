const assert = require('node:assert/strict');
const model = require('../references/examples/lakehouse-replay-model.js');
const expected = [
 [false,false,false,true,'Insert missing row','Insert missing row'],
 [true,false,false,true,'Match existing key','Insert missing row'],
 [true,true,false,true,'Match existing key','Match existing key'],
 [true,true,true,false,'No replay','No replay']
];
for (const [stage, row] of expected.entries()) {
 const {bronze,silver,complete,replay,bronzeAction,silverAction,finalBronze,finalSilver}=model(stage);
 assert.deepEqual([bronze,silver,complete,replay,bronzeAction,silverAction,finalBronze,finalSilver],[...row,1,1]);
}
for (const invalid of [-1,4,1.5,'1',NaN]) assert.throws(()=>model(invalid),RangeError);
console.log('4 replay outcomes and 5 invalid-input cases passed.');
