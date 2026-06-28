# Design Principles & Fidelity Rationale

## Why the fidelity rules exist
This skill restyles **someone's existing, deliberate content**. The failures that anger users are not ugly slides — they're *changed* slides. Internalize the "why":

- **Tables verbatim.** A user's table is data they curated (e.g., a literature matrix with exact citations and findings). Summarizing it silently destroys information they need to defend. If it doesn't fit, that's a *layout* problem (smaller font, more width), never a reason to cut rows.
- **First sentence (中心句) verbatim.** Academic writers put the claim in sentence one and elaboration after. When trimming for space, the elaboration is compressible; the claim is not. Keep sentence one word-for-word and bold it so the eye lands there.
- **Order & meaning unchanged.** You're a typesetter, not a co-author. Don't reorder sections, merge slides, or "improve" arguments unless asked.
- **New file only.** People keep iterating on their source. Overwriting it is unrecoverable.

## Typography
- **Unify to one pair.** Templates accumulate display fonts (檀宋, 黑体, 楷体, 字魂…) that won't exist on other machines and look chaotic. Pick one head + one body and apply everywhere.
- **Chinese default:** `标题 黑体 + 正文 宋体`. Both map to installed fonts on macOS (Heiti/Songti) and Windows (SimHei/SimSun) with no substitution. Avoid 思源黑体 / 微软雅黑 / 字魂* unless `fc-list` confirms they're installed — otherwise PowerPoint silently substitutes and the deck looks wrong on the user's machine.
- **English default:** strong sans header (e.g. Arial Black / Georgia) + clean body (Calibri / Arial).
- Sizes: title 22–24pt bold · section header 16–18pt bold · body 12–14pt · caption 10–11pt. Keep a real size gap between title and body.

## Color
- Pull the **accent** from the template theme (`inspect_pptx_style.py` / `inspect_template.py`), don't invent one. It's the brand color (e.g. a deep institutional red like `9F2B24`).
- 60/30/10: accent dominates structure, greys support, tint backs callouts. White space is a feature.

## Spacing
- 0.6" outer margins. 0.2–0.5" between blocks, used consistently.
- Don't fill every inch. A slightly empty, well-aligned slide beats a crammed one.

## Fonts that resolve cross-platform (Chinese)
| Intent | Use this name | macOS | Windows |
|---|---|---|---|
| Heading sans | `黑体` | STHeiti | SimHei |
| Body serif | `宋体` | Songti SC | SimSun |
| (avoid) | 思源黑体 / 字魂* | often missing | often missing |

## QA mindset
Assume the first render is wrong. The two reliable failure sites are (1) the densest verbatim table and (2) any slide where prose was trimmed — check the 中心句 survived and nothing overflows. One fix-and-verify cycle minimum before declaring done.
