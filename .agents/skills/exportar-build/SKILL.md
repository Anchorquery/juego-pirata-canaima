---
name: exportar-build
description: Exporta Pirata de Canaima a un ejecutable de Windows y comprueba que arranca. Úsala cuando el autor pida un .exe, una build de prueba o preparar una demo.
---

# Exportar una build de Windows

`<godot>` = `C:\Users\Pruebas\AppData\Local\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`

1. Tests en verde: `<godot> --headless --path . -s addons/gut/gut_cmdln.gd`. Si fallan, no exportes.
2. Exporta (preset "Windows Desktop" de `export_presets.cfg`, sin `tests/` ni GUT):
   ```
   mkdir builds\windows
   <godot> --headless --path . --export-release "Windows Desktop" builds/windows/PirataDeCanaima.exe
   ```
   Para una build con consola y errores visibles usa `--export-debug`.
3. Prueba de humo: `builds/windows/PirataDeCanaima.exe --headless --quit-after 300`. Debe salir con código 0 y sin `SCRIPT ERROR` (las fugas de RID al salir son normales en modo headless).
4. Informa del tamaño del `.exe` y de cualquier aviso. `builds/` no se sube a Git.
5. Si falta una plantilla de exportación, están en `%APPDATA%\Godot\export_templates\4.7.2.stable\`; LimboAI solo trae binarios de Windows y Linux x86_64 (ver `docs/guia-addons.md`).
