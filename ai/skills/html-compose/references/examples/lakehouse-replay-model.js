function replayWindow(stage) {
  if (!Number.isInteger(stage) || stage < 0 || stage > 3) throw new RangeError('Invalid failure boundary');
  const bronze = stage >= 1, silver = stage >= 2, complete = stage >= 3;
  return {bronze, silver, complete, replay: !complete,
    bronzeAction: complete ? 'No replay' : bronze ? 'Match existing key' : 'Insert missing row',
    silverAction: complete ? 'No replay' : silver ? 'Match existing key' : 'Insert missing row',
    finalBronze: Number(bronze) + Number(!complete && !bronze),
    finalSilver: Number(silver) + Number(!complete && !silver)};
}
if (typeof module !== 'undefined' && module.exports) module.exports = replayWindow;
