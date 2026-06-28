# Layout Archetypes — the vocabulary to mirror

A template is not just colors; it's a *set of page types*. Catalog them from the thumbnail grid, then map each source slide/section to the archetype whose shape fits its content. **Varying archetypes is what separates a designed deck from a wall of bullets.** Match content shape to layout:

| Source content shape | Archetype | Kit helper |
|---|---|---|
| Deck title / author | Title (angular brand shards + seal) | `titleSlide` |
| New chapter/section | Section divider "PART 0X" | `divider` |
| Agenda / outline | Table of contents (big numerals) | `toc` |
| A list of N parallel points | Numbered points (circle or left-bar) | `numberedPoints` |
| Two things compared (理论 vs 现实, A vs B) | Two-column panels | `twoCol` |
| A cluster of figures/metrics | Stat callouts in a panel | `statPanel` |
| 3–4 independent items | Cards grid (2×2) | `cards` |
| A real data table | Verbatim table | `bigTable` |
| Continuum / process / pipeline | Boxes + arrows (compose with `panel`+`rect`) | custom via `kit.S()` |
| Framework diagram / flowchart | Centered figure + caption | `figure` |
| One key takeaway | Conclusion banner | `banner` |
| Closing | Thank-you | `thankYou` |

## Anti-patterns (these read as amateur / AI-generated)
- Same bullet layout on every slide. Rotate archetypes.
- Centered body paragraphs. Left-align everything except titles and stat headings.
- A thin accent line *under* a title — a hallmark of AI slides. Use a small accent block to the **left** of the title (the kit does this) or whitespace.
- Redrawing the source's framework diagram by hand. Reuse the extracted image.
- Cramming a verbatim 7-row table at 14pt so it overflows. Shrink the font, not the content.

## Header / footer convention (content slides)
- Top-left: small section tag (accent, bold) + bold slide title (ink). Small accent block left of the tag.
- Top-right: the template's wordmark/logo (reused image).
- Bottom: hairline + author (left) · running title (center) · `page / total` (right).

## Color discipline
- One accent dominates (section bars, numerals, table headers, banners). Supporting greys for panels. Tint (very light accent) for callout backgrounds.
- Don't give every block a different color. Restraint reads as premium.
