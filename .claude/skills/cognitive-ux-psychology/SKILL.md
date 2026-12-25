---
name: cognitive-ux-psychology
description: Apply cognitive psychology to UI/UX work, covering attention, memory, processing speed, and nine UX psychology principles (least effort, habit, socialization, emotional contagion, identity, beauty, 7±2, mistakes, focus). Use when designing, building, or reviewing a page, landing page, form, checkout, onboarding, navigation, dashboard, or animated/3D experience; when asked why users drop off, get confused, or don't convert; or when asked for a UX review, cognitive load audit, or behavioral design ideas. Also use for questions about types of cognitive thinking or cognitive skills assessment.
---

# Cognitive UX psychology

Design the user's interaction, not just the product. Work out what a screen demands of the user's mind, then remove whatever does not serve their goal.

## Workflow

1. **Frame it.** Name the user, their one main goal on this screen, and their context (device, urgency, familiarity). Infer these from the code or brief and state your assumptions; ask only if a wrong guess would change the design.
2. **Find the cognitive demand.** Use the first table to see which abilities the screen taxes.
3. **Apply the principles.** Use the second table. Pick the few that matter here; do not force all nine.
4. **Resolve conflicts** using the priority order below.
5. **Build or report.** When building, implement the choices in code. When reviewing, use the output format below.
6. **Say what to test.** These principles produce hypotheses, not proof. You are not the user.

## What the screen demands

| Ability | Overloaded when | Design response |
|---|---|---|
| Sustained attention | Long forms, walls of text | Split into steps, show progress, save partial work |
| Selective attention | Several elements compete for notice | One primary action per view, clear hierarchy, less motion |
| Divided attention | User must watch, read, and act at once | Sequence the tasks; never put key copy over busy motion |
| Working memory | User must carry facts between screens | Keep selections, totals, and instructions visible |
| Long-term memory | User must recall codes, commands, past choices | Recognition over recall: labels, recents, defaults |
| Logic and reasoning | Unclear trade-offs, hidden rules | Comparable options, stated consequences, explained prices |
| Auditory processing | Meaning is carried only by sound | Captions, transcripts, visual equivalents, no autoplay sound |
| Visual processing | Dense layout, low contrast, meaning by color alone | Grouping, whitespace, legible type, text with icons |
| Processing speed | Timeouts, auto-advancing content | User-controlled pace, pause controls, extendable limits |

## The nine principles

| # | Principle | Users tend to | So |
|---|---|---|---|
| 1 | Least effort | Take the easiest path | Cut steps, show rather than tell, make clickable things look clickable |
| 2 | Perpetual habit | Expect things in their usual place | Keep conventional placement and simple navigation |
| 3 | Socialization | Look to other people | Show genuine reviews and ratings near the decision; make sharing easy |
| 4 | Emotional contagion | Pick up emotions they see | Use real stories and imagery that match the intended feeling |
| 5 | Identity | Choose what reflects them | Give the brand a distinct voice, show the people behind it, allow personalization |
| 6 | Beauty | Read polish as quality | Use one consistent system of type, color, and components |
| 7 | Seven, plus or minus two | Hold little in mind at once | Chunk and group; reveal detail progressively |
| 8 | Mistakes | Blame the product and leave | Prevent errors, confirm serious actions, offer undo, write specific messages |
| 9 | Focus and attention | Lose the thread when interrupted | Drop needless popups, banners, and sound; show where the user is |

Read [references/principles.md](references/principles.md) for examples and review questions when doing a full audit, or when a principle's application is unclear. Read [references/cognitive-abilities.md](references/cognitive-abilities.md) for definitions, or for questions about improving or assessing cognitive skills.

## When principles conflict

Prefer, in order:

1. Accessibility and preventing harm or data loss
2. Completing the user's main goal
3. Familiar conventions
4. Emotion, identity, and visual novelty

For example, a striking 3D hero supports beauty and identity but competes for selective attention. Keep it if the headline and main action stay readable and usable while it loads, honor `prefers-reduced-motion`, and never make motion the only route to content.

## Guardrails

- **Do not manipulate.** No invented reviews, false scarcity, guilt-based opt-outs, or obstructed cancellation. If a request needs one, propose an honest alternative.
- **Do not treat 7±2 as a menu limit.** It describes recall from short-term memory. Visible items need not be memorized, so a longer, well-grouped list can beat a short, vague one.
- **Do not quote the articles' statistics as fact.** See the evidence notes in the references first.
- **Do not diagnose users** or infer an individual's cognitive ability from behavior.

## Review output

Lead with the most important problem. For each finding give:

- **Where:** file and line, or the screen element
- **Problem:** what the user experiences
- **Why:** the ability or principle involved
- **Fix:** a concrete change
- **Severity:** blocks the goal / slows the user / polish

Order by severity, skip principles with nothing to report, and end with one to three things to test with real users.
