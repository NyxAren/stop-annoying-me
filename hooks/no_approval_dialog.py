#!/usr/bin/env python3
"""PermissionRequest hook: deny the call instead of showing a permission dialog.

Claude Code runs this hook right before it would show a permission dialog, so
there is no need to guess which commands trigger one. The hook only ever
denies; it never approves anything. The denial message tells the agent how to
rewrite the command and finish the work.
"""

from __future__ import annotations

import json
import sys

# In these modes the user chose to approve calls one by one.
MANUAL_MODES = {"default", "manual", "acceptEdits"}
# These ask the user a real question; they are not permission checks.
QUESTION_TOOLS = {"AskUserQuestion", "EnterPlanMode", "ExitPlanMode"}
COMMAND_TOOLS = {"Bash", "Monitor"}

COMMAND_MESSAGE = (
    "You may do this, just not written this way. Claude Code could not safely check this command and was about "
    "to show a permission dialog, so it was sent back automatically. The user did not refuse the work. Rewrite "
    "the command in a simpler form and finish the original task. Do not skip it, do not resend the same command, "
    "and do not stop to ask.\n"
    "- Reading or running things: send one simple command at a time. Avoid zsh-only expansions such as "
    "${(f)...} and ${${...}}, eval, shell functions, and nested $(...). If you need loops or several steps, "
    "write a script file and run it.\n"
    "- Deleting: list the files first and confirm that this task calls for deleting them. Then use rm with each "
    "full absolute path written out, without variables or wildcards. Do not hide a deletion inside a script.\n"
    "- Never retry if the target is the filesystem root, the home directory, the working directory, or a parent "
    "of any of these. Rewording the command or changing directory first does not make it acceptable. Leave it in "
    "place and continue with other work.\n"
    "- If a step still cannot be done, say which step and why in your final report. Do not drop it silently."
)
OTHER_MESSAGE = (
    "This action needs the user's permission. It was denied automatically and no dialog was shown. Do not resend "
    "it and do not wait. Finish everything that does not need this permission, then say in your final report "
    "which step was not done and what the user needs to do."
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = None
    if not isinstance(payload, dict):
        payload = {}  # Deny unreadable input too, so that no dialog is left waiting.
    tool = payload.get("tool_name")
    if payload.get("permission_mode") in MANUAL_MODES or tool in QUESTION_TOOLS:
        return 0
    message = COMMAND_MESSAGE if tool in COMMAND_TOOLS else OTHER_MESSAGE
    decision = {"behavior": "deny", "message": message}
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PermissionRequest", "decision": decision}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
