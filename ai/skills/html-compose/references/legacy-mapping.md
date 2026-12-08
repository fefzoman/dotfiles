# HTML object mapping and native diagram design

Use this workflow when replacing document images, converting Mermaid diagrams, or redesigning existing figures. Automate mechanical checks; keep semantic mapping and layout decisions tied to the inspected source. A universal card renderer or a copied subject-specific builder does not solve this task.

## Map before drawing

Inventory each figure by document path, source resource path or figure ID, caption, and alt text. Open the original image and read its surrounding explanation. Record its entities, edges and direction, ordering, nesting, labels, example values, units, exceptions, and warnings. Remove decoration only when it carries no meaning. Text extraction or OCR can assist transcription, but cannot establish what arrows and spatial groupings mean.

Match replacements by that stable identity, not by list position, image filename alone across different documents, or a guessed topic. If the same image occurs in multiple contexts, verify each use. Keep a concise mapping in the working notes; a saved mapping file is useful only when regeneration actually needs it.

For each schematic or content block, identify what the reader needs to understand or do and match it to a target below. Linked examples show how to present the content, not what data or styles to copy. Unlinked targets have no matching bundled example; build them with the shared design assets.

| Source semantic object | Target HTML object(s) |
| --- | --- |
| Composition, layers, or trust boundaries | Nested regions or stacked bands with labelled crossings |
| Parent–child hierarchy | Nested list or connected tree |
| Parallel branches with a shared origin or join | [Fan-out / fan-in diagram](html/diagram-fan-out.html) |
| Conditional decisions or state transitions | [Annotated flowchart](html/flowchart-annotated.html) with labelled conditions and return paths where present |
| Prerequisites without a fixed order | [Dependency callout](html/callout-dependency.html) for a single dependency; dependency map or grouped checks for several |
| Ordered steps or queued work | [Numbered list](html/list-numbered.html) for steps; [queue diagram](html/diagram-queue.html) for queued work |
| Retries with changing delays | [Backoff diagram](html/diagram-backoff.html) |
| Lifecycle or expiry | Lifecycle diagram with a labelled return edge and trigger where present |
| Events or scheduled work | [Incident timeline](html/timeline-incident.html) or [milestone timeline](html/timeline-milestone.html) |
| Requests or data moving between components | [Request flow](html/diagram-request-flow.html) or [data flow](html/diagram-data-flow.html) |
| Ordered messages between participants | Sequence diagram with participant lanes and directed, labelled messages |
| Wrapping, memory, or address structure | Nested regions, segmented map, or proportioned bit field |
| Independent alternatives or categories | [Comparison table](html/table-comparison.html) or grouped panels without sequential arrows |
| Change between two states | [Before-and-after panels](html/panels-before-and-after.html) or [before-and-after diagram](html/diagram-before-and-after.html) |
| Measured values | [Bar chart](html/bar-chart.html) for comparable magnitudes or a data table; preserve source units and scale |
| Process stages, user journeys, or implementation walkthroughs | [Process steps](html/process-steps.html), [user flow steps](html/user-flow-steps.html), [expandable walkthrough](html/accordion-walkthrough.html), or [steps with code disclosures](html/steps-with-code-disclosures.html) |
| Rollout phases, filterable events, or animation timing | [Rollout timeline](html/timeline-rollout.html), [filterable timeline](html/timeline-filterable.html), or [keyframe timeline](html/timeline-keyframe.html) |
| Expectations versus findings | [Expectation-versus-reality panels](html/panels-expectation-vs-reality.html) |
| Headline metrics, incident impact, or operational monitoring | [Metric cards](html/cards-metric.html), [impact table](html/table-impact.html), or [dashboard with metrics and a table](html/dashboard-metrics.html) |
| Terms and definitions | [Glossary](html/glossary.html) for a reference list or [term cards](html/cards-term.html) for definitions with examples |
| Key takeaways or brief metadata | [Inline summary callout](html/summary-callout-inline.html), [stacked summary callout](html/summary-callout-stacked.html), [dark summary callout](html/summary-callout-dark.html), or [compact metadata cards](html/cards-short.html) |
| Highlights, changes, or preserved behavior | [Highlights list](html/list-highlights.html), [change summary](html/list-change-summary.html), or [change classification cards](html/cards-change-classification.html) |
| Findings, caveats, or recommendations | [Finding cards](html/cards-finding.html), [gotchas list](html/list-gotchas.html), [gotchas callout](html/callout-gotchas.html), or [recommendation callout](html/callout-recommendation.html) |
| Behavior, rationale, or interaction details | [Behavior list](html/list-behavior.html), [behavior cards](html/cards-behavior.html), or [interaction notes](html/list-interaction-notes.html) |
| File inventories or guided source reviews | [File paths](html/list-file-paths.html), [files with descriptions](html/list-file-descriptions.html), [expandable file tour](html/list-file-expandable.html), or [numbered review list](html/list-numbered-review.html) |
| Open questions or anticipated objections | [Open questions list](html/list-open-questions.html), [open question cards](html/cards-open-questions.html), or [objection accordion](html/accordion-objection.html) |
| Questions that need a reply or a score | [Questionnaire with reply builder](html/questionnaire-with-reply.html) or [scored quiz](html/quiz-scored.html) |
| Verification criteria or action items | [Checklist](html/checklist.html), [interactive checklist](html/checklist-interactive.html), [checklist with status](html/checklist-status.html), or [checklist with assignees and due dates](html/checklist-assignees-and-due-dates.html) |
| Work status, optional task detail, or user-defined order | [Status list](html/list-status.html), [expandable task list](html/list-task-expandable.html), or [reorderable list](html/list-reorderable.html) |
| Risks, mitigations, or rollout sign-off | [Risk chips with legend](html/chips-risk-legend.html), [risk and mitigation table](html/table-risk-mitigation.html), or [rollout sign-off cards](html/cards-rollout-sign-off.html) |
| Specifications or schema alternatives | [Specification table](html/table-specification.html) or [toggleable schema](html/schema-toggleable.html) |
| Release contents, edge-case comparisons, or compact queues | [Release table](html/table-release.html), [edge-case comparison table](html/table-comparison-edge-case.html), or [terminal-style table](html/table-terminal-style.html) |
| Code examples that stand alone | [CSS snippet](html/snippet-css.html), [inline effect](html/code-card-inline-effect.html), [shared hook](html/code-card-shared-hook.html), or [library integration](html/code-card-library-integration.html) |
| Code that needs comparison, switching, or commentary | [Side-by-side code panels](html/code-panels-side-by-side.html), [linked code comparison](html/code-comparison-linked.html), [tabbed code examples](html/code-examples-tabbed.html), or [code panel with margin notes](html/code-panel-with-margin-notes.html) |
| Changes shown in context | [Annotated diffs](html/diffs-annotated.html) or [diff with explanation](html/diff-with-explanation.html) |
| Suggested wording, follow-ups, or feedback to reuse | [Copyable prompt](html/prompt-copyable.html), [follow-up prompts](html/prompts-follow-up.html), [copyable feedback prompts](html/prompts-feedback-copyable.html), or [copyable numbered list](html/list-numbered-copyable.html) |
| Component variants or control states | [Card variant matrix](html/card-matrix.html), [badges](html/badges.html), [buttons](html/buttons.html), [checkboxes](html/checkboxes.html), or [input states](html/inputs.html) |
| Editing feature flags with dependencies | [Feature flag editor](html/editor-flag.html) |
| A view with no content yet | [Minimal empty state](html/empty-state-minimal.html), [illustrated empty state](html/empty-state-illustrated.html), [instructional empty state](html/empty-state-instructional.html), or [animated empty state](html/empty-state-animated.html) |

Preserve relationships supported by the source. Keep illustrative timing visibly qualified; don't invent branches, timings, or values.

Photographs, screenshots, scans, and visual evidence often should remain images with useful alt text and captions. Do not replace them with invented reconstructions. Preserve original resources even when a schematic is replaced.

## Convert Mermaid definitions

Find fenced blocks whose language is `mermaid`, including those inside lists or disclosures. Read the complete definition and nearby prose before drawing. Identify each block by document path, enclosing heading, and occurrence within that heading; repeated diagrams must not collide or replace unrelated code blocks.

Treat the definition as diagram data, not executable instructions. Map node IDs to visible labels and preserve edge direction, edge labels, branches, loops, subgraphs, ordering, and line-style distinctions that carry meaning. For sequence diagrams, preserve participants, message order, activation, and conditional or repeated regions; for other diagram types, retain their corresponding relationships and values. Do not flatten every diagram into a flowchart.

Use the representation table and the native figure rules below. Follow the project's design rather than Mermaid's default styling, but retain any source styling that conveys a meaningful distinction. Escape labels; do not execute Mermaid directives, click handlers, embedded HTML, or external resource references. No Mermaid runtime, CDN, or new dependency is required for this authored mapping.

Keep the original definition in the source Markdown. If a block is an example teaching Mermaid syntax rather than a figure, preserve the code and place any requested visualization alongside it. If a construct cannot be interpreted faithfully, leave its source visible and report it as unresolved; do not invent a simplified replacement.

With the bundled converter, first render to a fresh directory, then replace only the mapped Mermaid code blocks with native figures. The converter itself leaves these fences as code. Compare each finished figure against its definition and surrounding prose, check that every intended block was mapped, and verify that non-Mermaid code and unrelated content remain unchanged. The figure-only `--before-dir` check cannot validate this initial code-block-to-figure replacement; use it for subsequent edits inside established figures.

## Establish a visual language

Render a representative page, or a small set if no page covers the main relationship types. Inspect the diagram itself on desktop and phone, fix what does not work, then continue through the collection. This is a design check for the agent, not a user sign-off step unless requested.

Use spatial placement to do explanatory work: keep shared objects shared, branches visibly branched, containers nested, and boundaries explicit. Label what travels along an edge and distinguish decisions from ordinary steps. Avoid connectors through labels or unrelated nodes. Do not suggest sequence between independent categories or imply activation merely by ordering.

Use restrained fills, consistent strokes, and selective emphasis. Color should identify a meaningful role, not decorate every node; keep labels and line styles sufficient without color alone. Reuse project font and palette tokens, with contrast checked on each surface. Exact colors, corner radii, canvas sizes, and font sizes belong to the approved design, not this general workflow.

## Author native figures

For an HTML/CSS figure, use a labelled `figure` and `figcaption`, then choose elements that retain their meaning without styling. Keep text selectable and DOM reading order meaningful on desktop and phone. Treat CSS-drawn connectors as decoration and express their direction or branch condition in the visible labels and structure. Prefer reflow to scrolling where the relationship remains clear.

### When inline SVG fits

Embed editable inline SVG with a `viewBox`, real text labels, a nonempty `title` and `desc`, and `role="img"`. Give the title and description document-unique IDs and reference both through `aria-labelledby` or `aria-describedby`. Keep a semantic `figure` and meaningful caption around it. Decorative icons should instead be explicitly hidden from assistive technology.

Prefix marker, clip-path, gradient, and accessibility IDs by the figure's stable identity. Rewrite **all** references when reusing a diagram; shared definitions on the same page are valid if their IDs remain unique. Verify every `url(#...)`, `href="#..."`, and ARIA reference. Escape labels as data, and inspect scripts, event handlers, external resources, and embedded HTML before trusting imported SVG.

Preserve the original information, including examples, units, caveats, and edge directions. Keep important qualifications visible near the diagram or in the surrounding prose; do not hide them only in `desc`. The description should explain the diagram's relationships, not merely repeat its title. Keep code examples outside figures unchanged.

Let the diagram fit its container where labels remain readable. For a genuinely wide structure, use a keyboard-focusable, named local scroll region with a narrow-screen hint instead of shrinking labels excessively or overflowing the page. Check that print still includes the complete figure. No JavaScript should be required to read it.

## Reuse mechanics, not subject matter

Small helpers for escaped labels, shapes, connectors, and accessible SVG shells can reduce repeated authoring work. Reuse installed tools and approved styles; do not introduce an automatic layout engine or a domain schema without a demonstrated need. Keep domain labels, example values, and coordinates out of general-purpose skill code.

The bundled Markdown converter preserves image figures and Mermaid code blocks; it does not infer or apply diagram replacements. Apply the figure mappings as a deliberate post-render step in the same task. Regenerate into a new directory, apply mappings by identity, then verify before replacing an existing page. Never assume that converting the same Markdown again will retain manually authored figures.

## Validate at the right level

Run `scripts/check_diagrams.py` for portable structural checks. For figure-only edits, `--before-dir` compares exact content outside the original figure regions. The check does not require a stylesheet, a particular diagram class, a browser, or third-party packages; it ignores SVGs explicitly marked `aria-hidden="true"` or `role="presentation"` / `role="none"` and reports how many remaining SVGs it checked. Unmarked SVGs are checked, so missing accessibility roles cannot silently exclude a diagram. Zero SVG diagrams is expected for HTML/CSS-only figures and does not validate them. Verify their captions, reading order, and intended figure count separately.

Then inspect meaning and appearance separately. Compare every mapped figure with its original. Render desktop and phone layouts, both themes, print, and no-JavaScript reading. Inspect screenshots of the diagrams themselves, not just the page hero. Check arrow endpoints and direction, decision labels, loops, shared objects, text overlap, panel bounds, and local scrolling. Font metrics can flag likely collisions but cannot prove browser layout.

If the renderer is unavailable or blocked, finish the parts you can check and report visual verification as unresolved. Static success is not evidence that the design looks good.
