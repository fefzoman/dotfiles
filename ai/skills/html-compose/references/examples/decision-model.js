/* Pure illustrative calculations; no vendor rates or benchmark data. */
(function(root){
'use strict';
function bounded(n,min,max){if(typeof n!=='number'||!Number.isFinite(n)||n<min||n>max)throw new RangeError('Input outside supported range');return n;}
function latency(stages, target=300){
 if(!Array.isArray(stages)||stages.length!==4)throw new RangeError('Four stages required');
 bounded(target,1,86400); const values=stages.map(n=>bounded(n,0,86400));
 const total=values.reduce((a,b)=>a+b,0), margin=target-total;
 return {total,margin,within:margin>=0,scale:Math.max(target,total),reserve:Math.max(0,margin)};
}
function cost({days,intervalMinutes,activeSeconds,minimumSeconds,runningRate,scheduledRate}){
 bounded(days,1,366); bounded(intervalMinutes,1,1440); bounded(activeSeconds,0,86400);bounded(minimumSeconds,0,86400);
 for(const rate of [runningRate,scheduledRate])if(rate!==null)bounded(rate,0,1000000);
 const hours=days*24, launches=Math.floor(hours*60/intervalMinutes), billedSeconds=Math.max(activeSeconds,minimumSeconds), scheduledHours=launches*billedSeconds/3600;
 return {hours,launches,billedSeconds,scheduledHours,overlap:activeSeconds>intervalMinutes*60,runningCost:runningRate===null?null:hours*runningRate,scheduledCost:scheduledRate===null?null:scheduledHours*scheduledRate};
}
const api={latency,cost}; if(typeof module==='object'&&module.exports)module.exports=api;else root.DecisionModel=api;
})(typeof globalThis!=='undefined'?globalThis:this);
