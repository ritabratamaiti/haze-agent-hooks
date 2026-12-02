# Haze agent hooks

Link a function to the model that describes it with a comment such as `# haze: models/delivery.hz`. After an agent edits the function, this local hook reminds it to check the model. It also recognizes edits to `.hz` files themselves. It does not execute edited code, start a model provider, or send file contents anywhere.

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

Use the Python command appropriate for your machine. Run the hook with the project root as its working directory. Links are repository-relative; a model mentioned in a comment need not exist yet. Only the names are returned. This standalone reminder needs no development build of Haze. To perform the actual check, use [Haze skills](https://github.com/ritabratamaiti/haze-skills) or [Haze MCP](https://github.com/ritabratamaiti/haze-mcp).

`python -m unittest -v` in this repository exercises the hook's stdio contract. [Made with Haze](https://haze-lang.pages.dev/made-with-haze/) · [License](LICENSE.md)
