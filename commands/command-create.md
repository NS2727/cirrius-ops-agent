---
description: "Create a new Claude Code slash command from a user request"
---

# Create Claude Command

## Feature: $ARGUMENTS

## Context (INPUT)

You are creating a new Claude Code slash command for this development framework. Commands follow the **INPUT → PROCESS → OUTPUT** structure:

- **INPUT**: What context does the agent need to succeed?
- **PROCESS**: What steps should the agent follow?
- **OUTPUT**: What format should the response take?

### Command File Requirements

- Location: `.claude/commands/<command-name>.md`
- Format: Markdown with optional YAML frontmatter
- Frontmatter options:
  ```yaml
  ---
  description: "Brief description shown in command list"
  ---
  ```
- Use `$ARGUMENTS` to capture user input passed to the command

### Reference: Existing Command Patterns

Study these patterns from the codebase:

**Simple command structure:**
```markdown
---
description: "What this command does"
---

# Command Title

## Context (INPUT)

<What the agent needs to know: tech stack, patterns, constraints>

## Process (PROCESS)

<Step-by-step instructions for the agent to follow>

1. First step
2. Second step
3. Third step

## Output Format (OUTPUT)

<How the response should be structured>
```

**Command with arguments:**
```markdown
---
description: "Command description"
---

# Command Title

## Target: $ARGUMENTS

<Rest of command using $ARGUMENTS as input>
```

## Process (PROCESS)

### Step 1: Understand the Request

Analyze the user's request to identify:
- **Purpose**: What problem does this command solve?
- **Trigger**: When should a user invoke this command?
- **Inputs**: What information does the command need?
- **Outputs**: What should the command produce?

### Step 2: Design the Command Structure

Based on the request, determine:

1. **Command name**: Use kebab-case, be descriptive but concise
   - Good: `review-security`, `generate-tests`, `analyze-deps`
   - Bad: `do-thing`, `helper`, `misc`

2. **INPUT section**: What context is essential?
   - Tech stack or domain knowledge
   - Patterns to follow
   - Constraints or requirements
   - References to files or documentation

3. **PROCESS section**: What steps achieve the goal?
   - Clear, numbered steps
   - Specific actions (analyze, create, validate)
   - Decision points if applicable

4. **OUTPUT section**: What does the user get back?
   - Structured format (lists, tables, code blocks)
   - Required fields or sections
   - Level of detail

### Step 3: Write the Command

Create a complete command file that:
- Uses clear, direct language
- Provides enough context for the agent to succeed
- Includes specific, actionable steps
- Defines a consistent output format

### Step 4: Save the Command

Write the command to: `.claude/commands/<command-name>.md`

## Output Format (OUTPUT)

After creating the command, report:

```
## Command Created

**File**: `.claude/commands/<command-name>.md`
**Purpose**: <one-line description>

### Usage

`/<command-name> <arguments if any>`

### Summary

<Brief explanation of what the command does and when to use it>
```