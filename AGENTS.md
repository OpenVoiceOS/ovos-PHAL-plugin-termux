# AGENTS.md

`ovos-PHAL-plugin-termux` is an OpenVoiceOS PHAL plugin for Termux on Android.
It controls the volume and the camera through the `termux-*` commands.

## Map

| Path | Content |
|---|---|
| `ovos_PHAL_plugin_termux/__init__.py` | `TermuxPlugin` (bus handlers), `TermuxControl` (volume through `termux-volume`), `TermuxValidator` (always true). |
| `ovos_PHAL_plugin_termux/version.py` | Version block that `setup.py` reads. |
| `setup.py` | Packaging and the entry point `ovos-PHAL-plugin-termux` in the group `ovos.plugin.phal`. |
| `requirements.txt` | Runtime dependencies, read by `setup.py`. |
| `README.md`, `docs/` | User documentation. |

## Test and lint

The repository has no tests, and it configures no linter. The workflow `.github/workflows/docs.yml` runs `docs/check_examples.py` on pushes and pull requests to `dev`.

Check the documentation against the source:

```bash
python3 docs/check_examples.py
```

The script uses only the standard library.

## Rules

- `setup.py` opens `README.md` and `requirements.txt`, and `MANIFEST.in` ships both.
- `setup.py` reads the four `VERSION_` lines of `version.py`. Keep the block.
- `docs/check_examples.py` compares the configuration keys and defaults, the handled and sent messages, and the data defaults. A change to one of these needs a change to the pages.
- The vibration handlers take no message argument ([issue 6](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux/issues/6)). The check script compares this list too.
- The host needs Termux:API for `termux-volume`, `termux-camera-photo` and `termux-vibrate`. Python cannot install them.
