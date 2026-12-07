# Haze agent hooks

Haze Agent Hooks is a post-edit reminder for coding agents. When an agent changes code, the hook names the Haze models (`.hz` files) that describe its behavior. The agent can then rerun the requirements affected by the edit.

## Link code to its model

Put a repository-relative reference such as `# haze: models/delivery.hz` in the source file that implements the policy. Editing that file produces a reminder for `models/delivery.hz`. Editing a `.hz` file directly produces a reminder for the model itself. You can add a reference before writing the model.

## Enable the post-edit hook

From the root of your project (Python 3.10+):

```sh
git clone --branch v0.1.0 https://github.com/ritabratamaiti/haze-agent-hooks.git tools/haze-agent-hooks
```

Add this entry to the existing `hooks` object in `.claude/settings.json`, preserving any other hooks:

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Edit|Write|MultiEdit",
      "hooks": [{"type": "command", "command": "python tools/haze-agent-hooks/hook.py"}]
    }]
  }
}
```

Run the hook with the project root as its working directory and the Python command used on your machine. It reads the local edit event and returns model paths over stdio. It runs neither the edited source nor the checker. To act on the reminder, run `haze --json models/delivery.hz` or have the agent use [Haze Skills](https://github.com/ritabratamaiti/haze-skills) or [Haze MCP](https://github.com/ritabratamaiti/haze-mcp).

`python -m unittest -v` in this repository exercises the hook's stdio contract. [Made with Haze](https://haze-lang.pages.dev/made-with-haze/) · [License](LICENSE.md)
