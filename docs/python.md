# Use from Python

<!-- agent-hint
covers: the WhisperLMSTT class, its methods and the OVOS STT factory
source: ovos_stt_plugin_whisper_lm/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: README.md, docs/models.md
-->

This page is for programs that call the plugin directly.
The [README example](../README.md#example) shows the shortest form.

## Load the plugin from the OVOS configuration

The factory of `ovos-plugin-manager` reads the `stt` section of `mycroft.conf` and loads the module that it names:

```python
from ovos_plugin_manager.stt import OVOSSTTFactory

stt = OVOSSTTFactory.create()
```

## The class

`ovos_stt_plugin_whisper_lm.WhisperLMSTT` takes one dictionary with the keys of the plugin block.
Without a `lang` key, it uses the language of the OVOS session.
The constructor loads the models.

| Member | Result |
|--------|--------|
| `WhisperLMSTT(config)` | Loads the models. It raises `ValueError` when `lm_model` is not set and the language is not `ca`, `es`, `eu` or `gl`. |
| `execute(audio, language=None)` | The transcript as a string. |
| `transcribe(audio, lang=None)` | A list with one pair: the transcript and the confidence `1.0`. |
| `available_languages` | `ca`, `es`, `eu` and `gl`, also when you use your own `lm_model`. |

`audio` is an `AudioData` object of `ovos-plugin-manager`.
The plugin gives it to the pipeline as WAV data.

The `language` argument of `execute` has no effect.
The language model and the language are fixed when the plugin loads.
Audio in another language gives a wrong transcript.
To transcribe two languages, make one instance for each language.

---

[← Prev](models.md) · [Home](index.md)
