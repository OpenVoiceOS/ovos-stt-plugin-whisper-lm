# Models and languages

<!-- agent-hint
covers: model selection rules, language support, own KenLM models, rescoring values
source: ovos_stt_plugin_whisper_lm/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md, docs/python.md
-->

This page tells which Whisper model and which language model the plugin loads.
It also tells how to use your own models.

## How the plugin selects the models

The plugin reads the keys and the language one time, when it loads.
The key `lm_model` controls the selection.

```mermaid
flowchart TD
    A{"lm_model set?"} -- no --> B{"language is ca, es, eu or gl?"}
    B -- no --> E["ValueError"]
    B -- yes --> C["5gram-{lang}.bin from HiTZ/whisper-lm-ngrams<br/>model, or zuazo/whisper-medium-{lang}"]
    A -- yes --> D["your lm_model, from lm_repo when set<br/>model, or openai/whisper-large-v3-turbo"]
```

Without `lm_model`, the plugin replaces your `lm_repo` value with `HiTZ/whisper-lm-ngrams`.
Set `lm_repo` only together with `lm_model`.

## Languages

`{lang}` is the first subtag of the language tag, so `es-CO` and `es-ES` both give `es`.
This table shows the automatic selection, without `lm_model`.

| Language | N-gram file | Whisper model |
|----------|-------------|---------------|
| `pt-PT` | not supported | not supported |
| `pt-BR` | not supported | not supported |
| `es-CO` | `5gram-es.bin` | `zuazo/whisper-medium-es` |
| `fr-FR` | not supported | not supported |
| `it-IT` | not supported | not supported |
| `de-DE` | not supported | not supported |
| `nl-NL` | not supported | not supported |
| `da-DK` | not supported | not supported |
| `kab` | not supported | not supported |
| `hi-IN` | not supported | not supported |
| `bn-IN` | not supported | not supported |
| `mwr` | not supported | not supported |
| `ca` | `5gram-ca.bin` | `zuazo/whisper-medium-ca` |
| `es` | `5gram-es.bin` | `zuazo/whisper-medium-es` |
| `eu` | `5gram-eu.bin` | `zuazo/whisper-medium-eu` |
| `gl` | `5gram-gl.bin` | `zuazo/whisper-medium-gl` |

The n-gram files are large.
The [model repository](https://huggingface.co/HiTZ/whisper-lm-ngrams) holds `5gram-eu.bin` (11.1 GB), `5gram-gl.bin` (9.0 GB), `5gram-ca.bin` (20.4 GB) and `5gram-es.bin` (13.9 GB).

## Set the models

This block names the Basque models and values explicitly:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-whisper-lm",
    "ovos-stt-plugin-whisper-lm": {
      "lang": "eu",
      "model": "zuazo/whisper-medium-eu",
      "lm_repo": "HiTZ/whisper-lm-ngrams",
      "lm_model": "5gram-eu.bin",
      "lm_alpha": 0.33582369,
      "lm_beta": 0.68825565,
      "use_cuda": true
    }
  }
}
```

## Use your own n-gram model

Give the path of a KenLM file in `lm_model`, and do not set `lm_repo`:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-whisper-lm",
    "ovos-stt-plugin-whisper-lm": {
      "lm_model": "/path/to/your-5gram.bin"
    }
  }
}
```

To download the file from Hugging Face, set `lm_repo` to the repository and `lm_model` to the file name.

With `lm_model` set, the plugin does not limit the language.
The Whisper model must support it.
The default model is then `openai/whisper-large-v3-turbo`.
Set `model` to use another Whisper model.

## Rescoring values

The defaults of `lm_alpha` and `lm_beta` are the values of the Basque n-gram example on the [`whisper-lm-transformers` project page](https://pypi.org/project/whisper-lm-transformers/).
The same page lists the `whisper_lm_optimizer_with_hf` script of that package, which optimizes the language model settings.

## Large language models

The plugin has no key for a large language model.
The `whisper-lm-transformers` pipeline takes one through its `llm_model` argument, and the plugin does not pass that argument.
Set `lm_model` to a KenLM model only.

---

[Home](index.md) · [Next →](python.md)
