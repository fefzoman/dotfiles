# Declarative calculator (default for numeric scenario models)

Author a main fragment containing exactly `<div data-calculator-slot="capacity"></div>`.
Write `capacity.json` and build with `--calculator capacity.json` (repeat for other IDs). Node is required for calculator default evaluation; plain pages still need only Python. The build generates accessible inputs, live results, reset, static default values and optional common-scale meters. No bespoke form/CSS/JS needed.

```json
{
  "id":"capacity", "title":"Recovery estimate",
  "assumptions":"Illustrative constant rates, no losses; replace with measurements.",
  "inputs":[
    {"id":"arrival","label":"Arrival rate","unit":"records/s","default":12000,"min":0},
    {"id":"service","label":"Processing capacity","unit":"records/s","default":18000,"min":0},
    {"id":"backlog","label":"Backlog","unit":"records","default":21600000,"min":0,"integer":true},
    {"id":"safe_rate","label":"Measured safe rate","unit":"records/s","optional":true,"default":null,"min":0.000001}
  ],
  "outputs":[
    {"id":"drain","label":"Net drain","unit":"records/s","expr":"service - arrival"},
    {"id":"hours","label":"Recovery duration","unit":"h","expr":"0 if backlog == 0 else backlog / drain / 3600 if drain > 0 else None","unknown":"No finite recovery"},
    {"id":"workers","label":"Demand-based workers","expr":"ceil(arrival / safe_rate) if known(safe_rate) else None","unknown":"Enter measured safe rate"}
  ],
  "constraints":[],
  "bars":[{"label":"Rates on a common scale","fields":["arrival","service"]}]
}
```

IDs: lowercase letters, digits and underscores, start with a letter. Input bounds `min`, `max`, `integer`, `optional`; required defaults must be numeric, optional unknown is `null`. Outputs have `expr`, `label`, optional `unit` and `unknown`. References may use inputs and earlier outputs only. Expressions are Python-like restricted arithmetic (+ - * / %), single comparisons, `and`, `or`, `not`, `x if condition else y`, `None`, `ceil`, `floor`, `abs`, `min(a,b)`, `max(a,b)`, `known(x)`. No arbitrary code, member access, imports or eval. Null propagates; guard unknown/division by zero explicitly. Cross-input constraints: `{"expr":"copies <= brokers","message":"Copies cannot exceed brokers"}`. Outputs are numeric or null. Bars require at least two nonnegative fields in common units; unknown/negative bars are hidden. Defaults and all live values use the same engine. Model must still specify assumptions, units, measured inputs and meaningful unknown states. Add a separate custom component only when this numeric model cannot express the interaction.

Author cases alongside the model and use `build.py ... --calculator spec.json --cases cases.json --verify` for one build/check batch. For an already built page, test using `node scripts/verify.mjs output.html --cases cases.json`. Selector IDs are `#capacity-arrival`, `#capacity-hours`, etc. Each case starts from a fresh page. `text` checks visible substring, `visible` checks boolean, `fill` sets a native input and dispatches input/change, `click` activates a visible control, `value` checks exact input string, `attribute` checks exact value (or null). Example:

```json
[{"name":"equal rates", "steps":[
  {"op":"fill","selector":"#capacity-service","value":"12000"},
  {"op":"text","selector":"#capacity-hours","value":"No finite recovery"},
  {"op":"click","selector":"#calc-capacity button[type=reset]"},
  {"op":"text","selector":"#capacity-hours","value":"1 h"}
]}]
```

Supply expected normal, boundary, unknown, invalid and reset cases. No custom browser automation, arbitrary JS in test cases or full page dumps. `verify.mjs` tests at 1440/390 px with a single local browser; exit 0 pass, 1 assertions failed, 2 unavailable/incomplete. Print and accessibility checks are smoke tests, not comprehensive audits. Do not launch untrusted source HTML or bypass browser restrictions.

## Worked example (maintenance/testing only)

From the skill root:

```bash
python3 scripts/build.py references/examples/kafka-capacity-fragment.html /tmp/kafka-capacity.html --title "Kafka ingestion capacity planning" --description "Capacity scenario" --css references/examples/kafka-capacity.css --calculator references/examples/kafka-capacity-spec.json --require-objects --verify --cases references/examples/kafka-capacity-cases.json
```

The report has 15 editable inputs, 12 derived outputs and two linked rate meters. The example is not a benchmark. No need to load this full example for routine authoring.
