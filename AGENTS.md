# ovos-stt-plugin-whisper-lm

An OpenVoiceOS speech-to-text plugin that runs Whisper with a KenLM language model through `whisper-lm-transformers`.

## Map

| Path | Content |
|------|---------|
| `ovos_stt_plugin_whisper_lm/__init__.py` | `WhisperLMSTT`, the whole plugin |
| `ovos_stt_plugin_whisper_lm/version.py` | The version. The release workflows write it. |
| `pyproject.toml` | Dependencies and the `opm.stt` entry point |
| `test/test_stt.py` | Class shape, language set and entry point. No model loads. |
| `docs/` | User pages and `check_examples.py` |
| `.github/workflows/` | CI, from `OpenVoiceOS/gh-automations` |

## Test and lint

`build-tests.yml` installs the package with the `test` extra and runs `test/`:

```bash
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test
```

The workflow installs KenLM from a source commit before the package.
`kenlm` 0.3.0 from PyPI does not compile on Python 3.13 or later.

`lint.yml` runs ruff:

```bash
ruff check .
```

After a change to the config keys, the defaults, the languages or the entry point, run this check.
It uses the standard library only.

```bash
python3 docs/check_examples.py
```

## Rules that CI enforces

- `test/test_stt.py`: `available_languages` is exactly `ca`, `es`, `eu`, `gl`.
- `test/test_stt.py`: the entry point `ovos-stt-plugin-whisper-lm` resolves to `WhisperLMSTT`.
- `test/test_stt.py`: `execute` takes `audio` and `language`.
- `license_check.yml` and `pip_audit.yml` run on pull requests to `dev`.

## Rules from the code

- Keep `import whisper_lm_transformers`. The import registers the `whisper-with-lm` pipeline.
- Keep the tests free of model downloads. A `WhisperLMSTT` instance downloads models.
