// Illustrative single-record model, not a Kafka client or broker implementation.
function failureWindow(policy, completed) {
  const policies = {
    most: ['Commit offset 42', 'Persist result'],
    least: ['Persist result', 'Commit offset 42'],
    atomic: ['Stage output and offset 42', 'Commit transaction']
  };
  if (!Object.hasOwn(policies, policy) || !Number.isInteger(completed) || completed < 0 || completed > 2) throw new Error('Invalid scenario');
  const committed = policy === 'most' ? completed >= 1 : completed === 2;
  const persisted = policy === 'least' ? completed >= 1 : completed === 2;
  const resume = committed ? 42 : 41;
  const before = Number(persisted);
  const after = before + Number(resume === 41);
  return {operations: policies[policy], resume, before, after, staged: policy === 'atomic' && completed === 1,
    outcome: after === 0 ? 'Missing result' : after === 2 ? 'Duplicate result' : 'One result'};
}
if (typeof module !== 'undefined' && module.exports) module.exports = failureWindow;
