# Whisper-LM STT plugin for OpenVoiceOS

<!-- agent-hint
covers: what the plugin does, installation, the mycroft.conf block, the config keys, a Python example and credits
source: ovos_stt_plugin_whisper_lm/__init__.py, pyproject.toml, .github/workflows/build-tests.yml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text plugin runs a Whisper model with a KenLM n-gram language model.
The language model changes the score of the transcripts that Whisper proposes.
The plugin uses [whisper-lm-transformers](https://github.com/hitz-zentroa/whisper-lm-transformers).
It selects the models automatically for Catalan (`ca`), Spanish (`es`), Basque (`eu`) and Galician (`gl`).

## Install

```bash
uv pip install --prerelease=allow ovos-stt-plugin-whisper-lm
```

The `--prerelease=allow` flag is necessary because release 0.0.5 requires an `ovos-plugin-manager` version below 2.0.0.
The flag selects a release that works with `ovos-plugin-manager` 2.

Install the plugin in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

The `kenlm` package on PyPI contains source code only, so the install compiles it and needs a C++ compiler.
The `kenlm` 0.3.0 source does not compile on Python 3.13 or later.
For n-gram models, the [`whisper-lm-transformers` project page](https://pypi.org/project/whisper-lm-transformers/) asks for a recent KenLM from the KenLM source repository.

The plugin also needs the `ffmpeg` program on the `PATH`.
The pipeline uses it to decode the audio.

## Configuration

Put this block in `mycroft.conf`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-whisper-lm",
    "ovos-stt-plugin-whisper-lm": {
      "use_cuda": false
    }
  }
}
```

With this block, the language comes from the global `lang` key.
It must be a `ca`, `es`, `eu` or `gl` tag, for example `eu-ES`.
For another language, set `lm_model`, or the plugin raises `ValueError` when it loads.

| Key | Default | Effect |
|-----|---------|--------|
| `model` | `zuazo/whisper-medium-<lang>`, or `openai/whisper-large-v3-turbo` when you set `lm_model` | The Whisper model. |
| `lm_model` | `5gram-<lang>.bin` | The KenLM model. A file path, or a file name in `lm_repo`. |
| `lm_repo` | not set | The Hugging Face repository that holds `lm_model`. Without `lm_model`, the plugin uses `HiTZ/whisper-lm-ngrams`. |
| `lm_alpha` | `0.33582369` | A rescoring value that the plugin gives to the Whisper-LM pipeline. |
| `lm_beta` | `0.68825565` | A second rescoring value for the same pipeline. |
| `use_cuda` | `false` | `true` runs the pipeline on a CUDA GPU. Without CUDA, the plugin logs an error and uses the CPU. |
| `lang` | the global `lang` | The language of the audio. The plugin uses the first subtag and reads it when it loads. |

With the automatic selection, the first load downloads the two models from Hugging Face.
[Models and languages](docs/models.md) tells how the plugin selects them and how to use your own.

## Example

The example transcribes a Basque recording in the file `speech.wav`.

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_whisper_lm import WhisperLMSTT

stt = WhisperLMSTT({"lang": "eu"})

with AudioFile("speech.wav") as source:
    audio = source.read()

print(stt.execute(audio))
```

## Documentation

| Page | What you get there |
|------|--------------------|
| [Models and languages](docs/models.md) | Model selection, language support, your own language model |
| [Use from Python](docs/python.md) | The class, its methods and the OVOS factory |
| [STT plugins reference](https://openvoiceos.github.io/beta-technical-manual/stt-plugins-reference/) | The entry for this plugin in the OVOS technical manual |

## Credits

[TigreGotico](https://tigregotico.pt) developed this plugin for OpenVoiceOS under the [ILENIA](https://proyectoilenia.es) project.

![ILENIA logo](img.png)

> The Ministerio para la Transformación Digital y de la Función Pública funded this plugin, and the Plan de Recuperación, Transformación y Resiliencia funded it through NextGenerationEU, within the [ILENIA](https://proyectoilenia.es) project, reference 2022/TL22/00215337.

![HiTZ logo](img_1.png)

[HiTZ](https://huggingface.co/HiTZ/whisper-lm-ngrams) provides the pretrained n-gram models.
The Creative Commons Attribution 4.0 International License (CC BY 4.0) covers them.
You may use, modify and distribute these models if you credit the original creators.
[Xabier Zuazo](https://huggingface.co/zuazo) provides finetuned Whisper models for the four languages.

```
@misc{dezuazo2025whisperlmimprovingasrmodels,
      title={Whisper-LM: Improving ASR Models with Language Models for Low-Resource Languages},
      author={Xabier de Zuazo and Eva Navas and Ibon Saratxaga and Inma Hernáez Rioja},
      year={2025},
      eprint={2503.23542},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2503.23542},
}
```

## License

[Apache-2.0](LICENSE)
