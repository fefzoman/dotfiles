# Object selection: meaning before markup

Read the source, identify the question the reader is trying to answer, and choose
one primary representation per coherent block. A paragraph can contain a diagram's
entire model; a bullet list can describe independent facts or ordered operations.
The input syntax does not determine the output object. Start with plain semantic
HTML and upgrade only when structure, geometry, or interaction adds information.

## Decision table (ordered by reader intent)

| Reader question / source semantics | Primary object ID | Selection boundary |
|---|---|---|
| What is the idea and why does it matter? | plain prose | Use paragraphs, headings and inline code; do not decorate ordinary narrative. |
| What does each term mean? | `definitions` | Use a definition list, not cards unless terms have substantial independent content. |
| What facts or options share the same attributes? | `comparison` | Use a table when readers compare the same dimensions; do not split rows into cards. |
| What independent concepts have different descriptions? | `cards` | Use a small grid only for peer objects; no implied order or arrows. |
| What must I remember or avoid? | `callout` | One real warning, invariant, or caveat; not every paragraph. |
| What must I do, in what order? | `steps` | Procedure with numbered actions. Use a checklist only when tracking completion matters. |
| Which requirements are satisfied? | `checklist` | User-editable checks only for an actual task; don't invent completion status. |
| What moves through successive stages? | `flow` | Linear labelled transitions; for branches, joins, cycles or multiple lanes use topology. |
| Which nodes communicate, branch or join? | `topology` | Directed labelled SVG or equivalent HTML with all meaningful edges; do not linearize a graph. |
| What contains what, or who owns what? | `hierarchy` | Nested lists or nested regions; use topology if cross-links are essential. |
| What happened, and when? | `timeline` | Events with real dates or relative ordering; distinguish elapsed time from ordinal order. |
| What changed between two snapshots? | `before-after` | Same entities and dimensions on both sides; highlight only real changes. |
| What lives at each address, slot, bit or offset? | `memory` | Ordered cells with labelled addresses/offsets/values; use a topology if references need arrows. |
| How does state evolve after each operation? | `stepper` | Visual state model with stable entities, meaningful deltas, and explicit relationships. Compose code + diagram + controls. See visual-reasoning.md; prose-only carousel is not a visual stepper. |
| How do numeric magnitudes compare? | `bars` | Real comparable values with common units, zero baseline and text equivalents; otherwise use a table. |
| How do implementations or command outputs differ? | `code-compare` | Side-by-side code with labels and a visible explanation; stack on mobile. |
| How does a specific code example work? | `code` | Exact source in `pre > code` plus notes outside; use stepper for runtime state if appropriate. |
| Can I reveal optional details or a solution? | `disclosure` | Native details/summary, not hidden core explanation. |
| Can I test my understanding? | `disclosure` or custom quiz | Native answer reveal for simple questions; actual scoring only if questions and answers are grounded. |
| Is this photo/screenshot evidence? | `evidence` | Keep original media and caption; never fabricate a replacement. |

## Tie-breakers

1. Accuracy and fidelity outrank aesthetic novelty. Do not omit exceptions or turn
   unordered prerequisites into a numbered execution sequence.
2. Choose a table for aligned dimensions, a grid for independent narratives, a
   timeline for temporal events, a flow for moving entities, and a stepper for
   changes to a shared state. A sequence of paragraphs is not automatically a flow.
3. Prefer one focused object over several redundant ones. A diagram can be paired
   with a short explanation if it adds a different view, not duplicate all prose.
4. Add interaction only when input changes a meaningful state, comparison, filter,
   answer or task status. A static object is better if clicking conveys no insight.
5. If no component fits, design a custom native figure or control. Mark it
   `data-object="custom"` and document its reader question and validation; use the
   shared theme and the [diagram rules](legacy-mapping.md).

## Plan template (working notes, not necessarily delivered)

| Source ID | Reader question | Meaning / invariants | Object ID | Fidelity / interaction test |
|---|---|---|---|---|
| chapter-2/paragraph-3 | Where does the pointer point? | variable and pointee are distinct objects; address stored by value | topology | arrow points from pointer value to actual object |

See [component contracts](components.md), [worked mappings](worked-mappings.md),
and [rendered examples](../assets/components.html). The [original reference index
and figure rules](legacy-mapping.md) remain useful for unusual layouts, but its
reference classes are not production components.
