# Exergy ∞ Speech Models

A sourced, maintainable study of open-weight models for speech recognition and real-time voice interaction, and of the language, speech-output and multimodal models around them. The data is modelled with [xFrame](https://github.com/exergy-connect/xFrame.ai) and browsed in a Continuous UI adapted from [Exergy ∞ Cooking](https://github.com/exergy-connect/cooking). It is meant to inform model choice for [micro-root](systems/micro-root.md), whose voice commands run on NVIDIA Canary-1B v2 today.

The site is at https://exergy-connect.github.io/speech-models/; its files are in `docs/`. Locally, run the consolidator as [AGENTS.md](AGENTS.md#consolidating) says, which writes the data under `docs/data/`, then open `docs/continuous.html` in a modern browser.

## What is in it

- **77 models**: 36 for speech recognition and translation (Canary, Parakeet, Nemotron streaming, Whisper, Qwen3-ASR, Moonshine, SenseVoice, Kyutai STT, Voxtral, Granite Speech, Omnilingual and others), 8 for the voice pipeline (VAD, diarization, turn detection), 10 for speech output, speech-to-speech and audio understanding, and 23 language and multimodal models from 0.8B to frontier size.
- **For each model**: maker and provenance, architecture, parameters, modalities and languages, input limits, licence, every notable set of weights and quantizations (official, community or micro-root's own), the runtimes that run it, published benchmarks and measurements, known limitations and deployment recommendations, with sources and the day they were checked. [models/](models/README.md) has a twelve-part profile of each, generated from the data.
- **Evidence kept apart**: every figure is marked as a makers' claim, an independent measurement, a measurement on micro-root's boards, or an estimate made here. See [references/](references/README.md).
- **370 sources**: papers, model cards, repositories, documentation, leaderboards and micro-root's own benchmarks.
- **36 runtimes, 25 benchmarks, 25 architectures, 25 machines** that the models and results point at.

## Topics

| Folder | What it covers |
|---|---|
| [models/](models/README.md) | One profile per model, generated from the data |
| [architectures/](architectures/README.md) | Encoder-decoder, transducer and TDT, CTC, speech LLMs, decoder-only, codec language models, TTS, classifiers; streaming and chunked inference; language identification and translation |
| [benchmarks/](benchmarks/README.md) | A reproducible method for comparing models on identical audio and hardware, and the recorded results |
| [inference/](inference/README.md) | Runtimes (GGUF and llama.cpp, whisper.cpp, NeMo-Speech.cpp, ONNX Runtime, TensorRT, CPU, WebAssembly, NPUs), GGUF files, quantization |
| [speech/](speech/README.md) | The ASR field, the real-time voice pipeline, text to speech |
| [multimodal/](multimodal/README.md) | Language models, audio and omni models, tool calling and structured output |
| [systems/](systems/README.md) | End-to-end voice assistants, micro-root's pipeline, and the alternatives to Canary |
| [references/](references/README.md) | Every source, and what each kind of claim means |

## Continuous view

The same views as Cooking and Physics: Timeline (lanes by kind, by release date, coloured by parameter count), Orbit (the same family, then the same architecture, then shared runtimes), Grid and Spectrum (sortable by release date, parameters, weights size, English WER, languages or speed), and Map, which crosses two facets such as architecture and size. Search covers names, makers, architectures, languages and runtimes; the **Fits** menu dims models too large for an Orange Pi 5B, a laptop or a GPU; the **Language** menu dims models that do not list a language. The green heart likes a model, kept in your browser only. Open a card for the whole profile.

The **Adjacent possible** view ([?view=canary](https://exergy-connect.github.io/speech-models/continuous.html?view=canary)) places every alternative to micro-root's Canary-1B v2 by its time for a 2 s command on the Orange Pi 5B and the weights it would load, marked as measured on micro-root, published or estimated. Opening one shows what the switch would gain, lose and cost. [systems/canary-alternatives.md](systems/canary-alternatives.md) has the same comparison as a page.

Browser agents can use every control through [WebMCP](https://webmachinelearning.github.io/webmcp/) tools; [AGENTS.md](AGENTS.md#agents-on-the-site-webmcp) lists them.

## Contributing

Corrections and new models are welcome, one model per pull request. [AGENTS.md](AGENTS.md#contributing-a-model) has the steps; contributors are anonymous unless they ask to be named.

## Credits

Interaction ideas from Chuanqi Sun's [Continuous UI for Generative Media](https://github.com/chuanqisun/continuous-ui), by way of Exergy ∞ Physics and Cooking. Model facts belong to their sources, cited on every profile.
