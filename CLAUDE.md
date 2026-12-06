@AGENTS.md

## Solo para Claude Code
- GodotPrompter está instalado como plugin `godot-prompter@skillsmith` (ámbito de proyecto, `.claude/settings.json`).
- Los MCP `godot-ai` y `godot-lsp` de `.mcp.json` hay que aprobarlos la primera vez que se abre el proyecto.
- Las skills de `.claude/skills/` son copias de `.agents/skills/` que hace el hook de inicio: edita las originales.
- Los hooks están en `.claude/settings.json`.
