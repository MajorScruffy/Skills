---
name: fan-out
description: Spawn a separate Rex tab and agent session for each actionable item in the previous message. Use only when the user asks to fan out items into separate tabs/sessions or invokes /fan-out.
argument-hint: "Optional: item subset, agent CLI, directory, or extra instructions"
---

# Fan out

Turn the previous agent message into one fresh, independent agent tab per actionable item.

## 1. Extract items

Read the immediately preceding agent message and list its distinct actionable items (1 or more). Apply any user arguments to filter items, override the agent CLI or working directory, or add instructions.

If there are zero actionable items, or it is unclear what counts as a separate item, ask before opening tabs.

Done when every item has a short tab label and a target working directory.

## 2. Draft self-contained prompts

Each spawned agent starts fresh with no conversation history. For every item, write a prompt that includes:

- The working directory path.
- The exact task, constraints, and relevant file paths from the previous message.
- For any skill, the explicit `Read <path>/SKILL.md and follow it for <cwd>.` instruction so the spawned agent loads the right file even across CLIs.

Done when each prompt stands on its own for an agent that has never seen this thread.

## 3. Open Rex shell tabs

Use the `rex` skill to verify your connection and session (`rex whoami --json`). If Rex is unavailable, report that and ask whether to use subagents instead.

For each item, open a plain interactive shell tab without stealing focus:

```sh
rex window new "$label" -c "$cwd" --focus=false --json
```

Omit `-- COMMAND` and `--keep-open` so each agent inherits the user's real shell environment and drops back to a usable prompt when it exits. Record each returned `window_id` and `block_ids[0]`.

Done when every item has one shell tab with its window ID and block ID recorded.

## 4. Launch and verify

Use the current session's agent CLI unless the user asked for another. Pass the prompt with its interactive initial-prompt flag (for `agy`, use `agy -i`; check `<cli> --help` if unsure) and keep the default permission mode unless the user explicitly asked to auto-approve. Safely shell-quote the prompt so quotes inside it cannot break the command.

Send the command and press Enter in each tab:

```sh
rex send -b "$block" "$cmd" && rex send-key -b "$block" enter
```

Capture each tab once with `rex capture -b "$block" --trim` to confirm the agent launched and received its prompt without shell or CLI errors.

Done when every tab's capture shows the agent running on its assigned item (or records the exact error).

## 5. Report

Print a compact table with tab label, window ID, block ID, and initial status. Note when multiple launched agents share the same repo or worktree.
