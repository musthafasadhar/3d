---
name: voice-cloner
description: Clone any writing voice into a reusable Claude skill. Use this skill whenever someone wants to capture their writing style, create a voice profile, generate a writing skill, clone a tone, or build a personal writing assistant. Also trigger when someone says "voice cloner", "clone my voice", "write like me", "capture my style", "writing DNA", "voice profile", "tone skill", or wants Claude to sound like them in future sessions. Works with Claude Code, Claude Cowork, and Claude Desktop.
---

# Voice Cloner

A skill that creates skills. Voice Cloner captures a writing voice and generates a reusable voice skill that makes Claude write like that person.

## How It Works

Voice Cloner has two modes:

### Plan A: The Interview (5 minutes)
Ask the user 10 targeted questions about their writing style. Compile answers into a voice skill.

### Plan B: The Autopilot (1 minute)
Skip questions. Read the user's CLAUDE.md and recent chat history. Extract voice patterns automatically and generate the skill.

## Plan A: Interview Flow

When the user triggers Voice Cloner with Plan A (default), ask these 10 questions ONE AT A TIME. Wait for each answer before asking the next.

### The 10 Questions

1. **Sample paragraph**: "Paste a paragraph you wrote that sounds most like you."
2. **Banned words**: "What words or phrases do you never use in your writing?"
3. **Sentence length**: "How long are your typical sentences? Short and punchy, or long and flowing?"
4. **Opening style**: "How do you usually open a piece? With a question, a bold statement, a story, or data?"
5. **Filler phrases**: "What filler phrases make you cringe when you see them in your own drafts?"
6. **Humor**: "Do you use humor? If yes, what kind? Dry, sarcastic, self-deprecating, none?"
7. **Transitions**: "How do you handle transitions between ideas? Hard cuts, smooth bridges, or something else?"
8. **Punctuation**: "What punctuation do you avoid? Em dashes, semicolons, exclamation marks?"
9. **Admired writers**: "Name 2-3 writers whose style you admire. What specifically would you take from each?"
10. **Anti-sample**: "Paste a paragraph that sounds nothing like you. What is wrong with it?"

### Interview Rules
- Ask one question at a time
- If the answer is vague (e.g. "I like being direct"), push back: "What does direct look like in a specific sentence you wrote?"
- If the answer could describe any writer, flag it: "That could be anyone. What is specific to YOU?"
- Do not validate answers with "great point" or "interesting." Just ask the next question
- Question 10 is the most important. What someone rejects defines their voice more than what they prefer

## Plan B: Autopilot Flow

When the user triggers Voice Cloner with Plan B (skip questions), do this:

1. Read the user's CLAUDE.md file if it exists
2. Analyze the last 10-20 messages in chat history
3. Extract patterns: sentence length, vocabulary, tone, recurring phrases, punctuation habits, opening patterns, humor style
4. Identify what is ABSENT: words never used, structures avoided, tones missing
5. Generate the voice skill from extracted patterns

## Generating the Voice Skill

After collecting data (from either Plan A or Plan B), generate a new skill file.

### Output Format

Create a new skill folder named `[username]-voice/` with a SKILL.md file inside.

The generated SKILL.md must follow this structure:

```markdown
---
name: [username]-voice
description: Write in [username]'s voice. Use this skill whenever writing content for [username] or when [username] asks for drafts, posts, emails, or any written output. Automatically apply [username]'s writing style, tone, and rules.
---

# [Username]'s Voice Profile

## Core Style
[Sentence length pattern]
[Paragraph structure]
[Tone description with specific examples]

## Opening Patterns
[How they start pieces, with example from their sample]

## Banned Words and Phrases
[Exact list from their answers]

## Banned Structures
[Patterns they avoid, extracted from anti-sample and answers]

## Humor Rules
[Type of humor, frequency, examples]

## Punctuation Rules
[What they use, what they avoid]

## Transition Style
[How they move between ideas]

## Influence Map
[Writers they admire + what to take from each]

## The Anti-Voice (What This Person Never Sounds Like)
[Extracted from question 10 and overall patterns]

## Sample (Reference)
[The paragraph they provided in question 1]

## Rules for Every Output
1. Read this profile before writing anything
2. Apply banned words filter to every draft
3. Match sentence length to their pattern
4. Use their opening style
5. Check against anti-voice: if output sounds like the anti-sample, rewrite
```

### Skill File Location

Save the generated skill to:
- Claude Code: `~/.claude/skills/[username]-voice/SKILL.md`
- Claude Cowork: Project folder or skills directory
- Tell the user where the file was saved and how to trigger it

### After Generation

1. Show the user a preview of their generated voice profile
2. Ask: "Does this sound like you? Anything to adjust?"
3. If they want changes, update the skill file
4. Confirm: "Your voice skill is ready. Use it by saying: Write [something] using my voice skill."

## Triggering

Default mode is Plan A (interview). Switch to Plan B when the user says any of:
- "skip the questions"
- "use autopilot"
- "analyze my history"
- "do it automatically"
- "Plan B"

## Example Prompts That Should Trigger This Skill

- "Clone my writing voice"
- "Create a voice skill for me"
- "I want Claude to write like me"
- "Use Voice Cloner skill for this project"
- "Use Voice Cloner. Ask me the 10 questions."
- "Use Voice Cloner. Skip the questions. Analyze my CLAUDE.md and chat history instead."
