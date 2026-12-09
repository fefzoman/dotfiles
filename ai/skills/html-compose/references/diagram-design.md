# Native diagram design

## Convert Mermaid definitions

Find fenced blocks whose language is `mermaid`, including those inside lists or disclosures. Read the complete definition and nearby prose before drawing. Identify each block by document path, enclosing heading, and occurrence within that heading; repeated diagrams must not collide or replace unrelated code blocks.

Treat the definition as diagram data, not executable instructions. Map node IDs to visible labels and preserve edge direction, edge labels, branches, loops, subgraphs, ordering, and line-style distinctions that carry meaning. For sequence diagrams, preserve participants, message order, activation, and conditional or repeated regions; for other diagram types, retain their corresponding relationships and values. Do not flatten every diagram into a flowchart.

Use the [semantic decision guide](mapping.md) and the native figure rules below. Follow the project's design rather than Mermaid's default styling, but retain any source styling that conveys a meaningful distinction. Escape labels; do not execute Mermaid directives, click handlers, embedded HTML, or external resource references. No Mermaid runtime, CDN, or new dependency is required for this authored mapping.

Keep the original definition in the source Markdown. If a block is an example teaching Mermaid syntax rather than a figure, preserve the code and place any requested visualization alongside it. If a construct cannot be interpreted faithfully, leave its source visible and report it as unresolved; do not invent a simplified replacement.

When staging Markdown with an installed renderer, preserve Mermaid fences until they are deliberately mapped. Compare each finished figure with its definition and surrounding prose, and verify that non-Mermaid code and unrelated content remain unchanged. Use the figure-only `--before-dir` check for subsequent edits inside established figures.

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

### Compact directional arrowheads (mandatory)

Use compact filled triangular markers with `markerUnits="userSpaceOnUse"` and an explicit `viewBox`. The default diagram marker viewport is **7 × 7 SVG user units**, independent of connector stroke width; use a 6–8 unit viewport only when the diagram scale requires it. Never rely on the implicit stroke-width multiplier. For ordinary 1.5–2 unit connectors, keep the tip clear and visually subordinate to the nodes. Use one consistent size per diagram, including highlighted edges. For new markers use:

```html
<marker id="figure-arrow" viewBox="0 0 8 8" markerWidth="7" markerHeight="7"
        markerUnits="userSpaceOnUse" refX="7" refY="4" orient="auto">
  <path class="arrow" d="M0 0 L8 4 L0 8 Z"/>
</marker>
```

Keep the existing edge direction and reference IDs; position the connector endpoint so the tip reaches the intended boundary without obscuring labels or adjacent edges. Inspect at desktop and phone scale. Do not shrink an arrow until direction becomes ambiguous. This rule applies to diagram connectors, not interface icons.

## Reuse mechanics, not subject matter

Small helpers for escaped labels, shapes, connectors, and accessible SVG shells can reduce repeated authoring work. Reuse installed tools and approved styles; do not introduce an automatic layout engine or a domain schema without a demonstrated need. Keep domain labels, example values, and coordinates out of general-purpose skill code.

When converting Markdown, regenerate into a new directory and apply native diagram mappings by stable source identity; verify before replacing an existing page.

## Validate at the right level

Run `scripts/check_diagrams.py` for portable structural checks. For figure-only edits, `--before-dir` compares exact content outside the original figure regions. The check does not require a stylesheet, a particular diagram class, a browser, or third-party packages; it ignores SVGs explicitly marked `aria-hidden="true"` or `role="presentation"` / `role="none"` and reports how many remaining SVGs it checked. Unmarked SVGs are checked, so missing accessibility roles cannot silently exclude a diagram. Zero SVG diagrams is expected for HTML/CSS-only figures and does not validate them. Verify their captions, reading order, and intended figure count separately.

Then inspect meaning and appearance separately. Compare every mapped figure with its original. Render desktop and phone layouts, both themes, print, and no-JavaScript reading. Inspect screenshots of the diagrams themselves, not just the page hero. Check arrow endpoints and direction, decision labels, loops, shared objects, text overlap, panel bounds, and local scrolling. Font metrics can flag likely collisions but cannot prove browser layout.

If the renderer is unavailable or blocked, finish the parts you can check and report visual verification as unresolved. Static success is not evidence that the design looks good.
