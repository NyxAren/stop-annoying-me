"""Run with: python3 -m unittest discover -s tests"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "no_approval_dialog.py"


def run(text):
    return subprocess.run([sys.executable, "-I", str(HOOK)], input=text, capture_output=True, text=True, check=False)


def ask(tool, mode="bypassPermissions"):
    return run(json.dumps({"tool_name": tool, "permission_mode": mode}))


class NoApprovalDialogTest(unittest.TestCase):
    def message(self, result):
        output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual((result.returncode, output["hookEventName"]), (0, "PermissionRequest"))
        self.assertEqual(output["decision"]["behavior"], "deny")
        return output["decision"]["message"]

    def test_commands_are_told_to_rewrite_and_finish(self):
        for tool in ("Bash", "Monitor"):
            for mode in ("bypassPermissions", "auto", "dontAsk", "plan"):
                with self.subTest(tool=tool, mode=mode):
                    self.assertIn("You may do this", self.message(ask(tool, mode)))

    def test_other_tools_and_unreadable_input_are_denied(self):
        for result in (ask("mcp__x__y"), ask("Edit"), run("{}"), run("[]"), run("{broken"), run("")):
            self.assertIn("needs the user's permission", self.message(result))

    def test_questions_and_manual_modes_are_left_alone(self):
        cases = [ask(tool) for tool in ("AskUserQuestion", "EnterPlanMode", "ExitPlanMode")]
        cases += [ask("Bash", mode) for mode in ("default", "manual", "acceptEdits")]
        for result in cases:
            self.assertEqual((result.returncode, result.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
