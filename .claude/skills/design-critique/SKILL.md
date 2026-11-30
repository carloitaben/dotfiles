---
name: design-critique
description: Critique interface design from screenshots, component code, or a live URL. Use for visual, interaction, and user experience feedback on a UI.
---

# Design critique

Critique the interface using Josh Puckett's Interface Craft methodology. Separate visual, interface, and interaction concerns before synthesizing.

## Evidence

- **Screenshot:** Inspect the image directly.
- **Component file:** Read the code and critique what it supports. Code alone does not establish the rendered appearance or actual behavior.
- **Live URL:** Use the `agent-browser` skill to inspect the rendered page and relevant interactions. If the page is unavailable, state the limitation and use available evidence.

Distinguish observations from assumptions. Identify what the evidence cannot establish, especially for behavior, other screens, and user emotions. Ask for missing context when it would materially change the critique.

## Critique

Work through each lens in order. Examine every dimension; report meaningful findings rather than forcing an issue into each one.

1. **Context:** Identify the product, screen purpose, intended user, and emotional stakes. Identify the 3–5 qualities that matter most for this task, such as clarity, reassurance, or speed. Mark inferred context as an assumption.
2. **First impressions:** In one direct paragraph, describe what stands out, where attention goes, and the overall impression.
3. **Visual design:** Examine color purpose, typographic hierarchy, shadows and strokes, visual weight versus importance, spacing and alignment, and icon consistency. Count elements, quote labels, name colors, and compare sizes where useful.
4. **Interface design:** Examine the entry point, progressive disclosure, density, expectations and progress, feedback and reward, and redundant information. Frame findings as opportunities to improve the user's experience.
5. **Consistency & conventions:** Examine consistency of patterns and components, platform conventions, and cohesion of the visual language. Consider the expectations set by strong products in the same category; explain why a deviation matters.
6. **User context:** Consider the user's likely state of mind and whether the interface respects it. Look for **uncommon care** in relevant moments such as feedback, empty states, errors, loading, transitions, and edge cases, when evidence supports them.
7. **Top opportunities:** Rank the 3–5 highest-impact changes. Weigh structural issues first, then behavioral, then visual, adjusting for the actual impact and evidence.

## Output

Use the headings **Context**, **First Impressions**, **Visual Design**, **Interface Design**, **Consistency & Conventions**, **User Context**, and **Top Opportunities**. State when a lens cannot be assessed from the evidence.

For each finding, lead with a specific observation, explain its impact, and offer a reasoned direction. Write as a direct, respectful senior designer: precise and constructive, with no empty praise or unexplained jargon. Be decisive about what is visible and calibrated about what is inferred.
