"""Post-edit reminder for project-local Haze models. Input and output use stdio JSON."""
import json
import re
import sys
from pathlib import Path

EDIT = {"edit", "write", "multiedit", "create", "str_replace", "apply_patch"}
LINK = re.compile(r"\bhaze:\s*([A-Za-z0-9_./-]+\.hz)\b")
SOURCE = {".py", ".ts", ".tsx", ".js", ".mjs", ".rs", ".go", ".java", ".cs", ".cpp", ".c", ".lean"}


def reminder(root, event):
    if not isinstance(event, dict) or str(event.get("tool_name", event.get("toolName", ""))).lower() not in EDIT:
        return ""
    args = event.get("tool_input", event.get("toolArgs", {}))
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            args = {"input": args}
    if not isinstance(args, dict):
        return ""
    paths = [args.get("file_path", args.get("path"))]
    if isinstance(args.get("input"), str):
        paths += re.findall(r"^\*\*\* (?:Add File|Update File|Move to): (.+)$", args["input"], re.M)
    models = set()
    for raw in paths[:32]:
        if not isinstance(raw, str) or "\0" in raw:
            continue
        path = (root / raw).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            continue
        if path.suffix == ".hz":
            models.add(path)
        elif path.suffix in SOURCE and path.stat().st_size <= 256 * 1024:
            for name in LINK.findall(path.read_text(encoding="utf-8", errors="replace")):
                target = (root / name).resolve()
                if target.is_relative_to(root):
                    models.add(target)
    names = [p.relative_to(root).as_posix() for p in sorted(models)]
    return ("Recheck these Haze models against the edit: " + ", ".join(names[:16]) +
            ". Keep the original bounds and report the checker's verdict.") if names else ""


if __name__ == "__main__":
    try:
        data = sys.stdin.buffer.read(262145)
        if len(data) > 262144:
            raise ValueError("hook input exceeds 256 KiB")
        event = json.loads(data)
        note = reminder(Path.cwd().resolve(), event)
        if note:
            specific = {"hookEventName": "PostToolUse", "additionalContext": note}
            print(json.dumps({"hookSpecificOutput": specific} if "tool_name" in event else {"additionalContext": note}))
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"haze-agent-hooks: {exc}", file=sys.stderr)
        sys.exit(1)
