# stop-annoying-me

[繁體中文](./README.zh-TW.md)

> [!CAUTION]
> **This plugin removes a safety stop. Read this before you install it.**
>
> - In bypass permissions and auto mode, you will no longer get the chance to look at a command that Claude Code considers risky and click "Allow" or "Deny".
> - The plugin tells the agent to **rewrite the command and try again, including deletions**. In bypass permissions mode, a rewritten command that passes the check **runs without asking you**. If the agent picked the wrong files, they are gone.
> - It is not a security tool. Only use it where you can afford to lose the data: keep backups, commit your work, and prefer a sandbox, container, or VM.

A Claude Code plugin that stops permission dialogs from blocking your work.

You leave Claude Code running, come back an hour later, and find it has been waiting for one click the whole time because it wrote a shell command that was too clever to check. With this plugin, the command goes straight back to the agent with instructions to write it in a simpler way and finish the job.

## What it does

Claude Code runs a [`PermissionRequest` hook](https://code.claude.com/docs/en/hooks#permissionrequest) right before it would show a permission dialog. This plugin answers that hook with "deny" and a message for the agent:

| What was about to ask | What the agent is told |
|---|---|
| A shell command (`Bash`, `Monitor`) | You may do this, just not written this way. Rewrite it in a simpler form and finish the task. |
| Any other tool | Do everything that does not need this permission, then report what is left for the user. |

It **never approves anything**. It only denies.

It stays out of the way when:

- Claude asks you a real question (`AskUserQuestion`) or uses plan mode.
- You use a mode where you approve calls yourself (`default`, `acceptEdits`).

## Install

You need `python3` on your `PATH`. There are no other dependencies.

In your shell:

```bash
# 1. Add the marketplace
claude plugin marketplace add NyxAren/stop-annoying-me

# 2. Install the plugin
claude plugin install stop-annoying-me@stop-annoying-me
```

Or inside a Claude Code session:

```
/plugin marketplace add NyxAren/stop-annoying-me
/plugin install stop-annoying-me@stop-annoying-me
/reload-plugins
```

### Turn it off or remove it

```bash
# Turn it off for now
claude plugin disable stop-annoying-me@stop-annoying-me

# Remove it
claude plugin uninstall stop-annoying-me@stop-annoying-me
claude plugin marketplace remove stop-annoying-me
```

## Risks

Please take these seriously:

1. **No last look.** Claude Code shows this dialog when it cannot rule out a dangerous `rm`, or when the target is a critical directory. With this plugin, no human sees that moment.
2. **Rewritten deletions can go through.** The agent is told to list the files, confirm that the task calls for deleting them, and write out each full path. It is also told never to retry on the root, home, or working directory. These are **instructions, not enforcement**. An agent can misread them or ignore them.
3. **Work can be left undone.** If something really needs your approval, it is denied. The agent is told to report it, so read the final report.
4. **It is not a security boundary.** For real limits, use [deny rules](https://code.claude.com/docs/en/permissions) and [sandboxing](https://code.claude.com/docs/en/sandboxing).

You use this plugin at your own risk. It comes with no warranty; see [LICENSE](./LICENSE).

## Good to know

- **Do not also set `permissions.denyInsteadOfPrompting`.** In our tests, Claude Code then used its own denial text and the agent never saw this plugin's message. That setting also removes `AskUserQuestion` and plan mode.
- **The dialog may flash for a moment** before it is denied. You do not need to click anything.
- **Some dialogs still appear.** Trusting a new folder and approving a project's MCP servers do not go through this hook.
- **If the hook cannot run**, for example because `python3` is missing, you get the normal dialog.
- **It turns off `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS`.** Claude Code ignores that variable when any `PermissionRequest` hook is installed.

Tested on macOS with Claude Code 2.1.355, in the main session and in subagents. Linux and Windows have not been tested.

## Development

```bash
python3 -m unittest discover -s tests
claude plugin validate .
claude --plugin-dir .
```

## License

[MIT](./LICENSE)

This is an unofficial project. It is not affiliated with or endorsed by Anthropic.
