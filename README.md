# Exergy ∞ Speech Models

A sourced, maintainable study of open-weight models for speech recognition and real-time voice interaction, and of the language, speech-output and multimodal models around them. The whole study is [xFrame](https://github.com/exergy-connect/xFrame.ai) data, browsed in a Continuous UI adapted from [Exergy ∞ Cooking](https://github.com/exergy-connect/cooking). It is meant to inform model choice for micro-root, whose voice commands run on NVIDIA Canary-1B v2 today.

The site is at https://exergy-connect.github.io/speech-models/; its files are in `docs/`. Locally, run the consolidator as [AGENTS.md](AGENTS.md#consolidating) says, which writes the data under `docs/data/`, then open `docs/continuous.html` in a modern browser.

## What is in it

The data is in `xframe/data/`, in one folder per area of the study:

| Folder | Records |
|---|---|
| `models/` | 77 open-weight models, each with the twelve parts of a profile: identity and provenance, architecture, parameters, modalities and languages, input limits, licence, weights and quantizations (official, community or micro-root's own), runtimes, results, limitations, deployment recommendations, sources and the day they were checked |
| `architectures/` | 25 architectures, and 11 topics on encoder-decoders, transducers and TDT, CTC, speech LLMs, decoder-only models, codec language models, TTS, classifiers, streaming and chunked inference, and language identification and translation |
| `benchmarks/` | 25 test sets and leaderboards, 15 metrics with how to measure each on identical audio and hardware, and topics on the benchmarking method |
| `inference/` | 36 runtimes, 20 quantization schemes, and topics on runtimes, GGUF files and quantization |
| `speech/` | The 10 stages of a voice pipeline, and topics on the ASR field, the real-time pipeline and speech synthesis |
| `multimodal/` | Topics on language models, audio and omni models, tool calling and structured output |
| `systems/` | micro-root's connector and three reference stacks (embedded board, laptop CPU, consumer GPU), 17 alternatives to micro-root's Canary, the hardware results were measured on, and topics on local voice assistants and micro-root |
| `references/` | 370 sources, organizations and families, languages and licences |

A topic is a list of findings: 979 in all. Each finding is one statement with its sources, tagged with the models, architectures, runtimes, metrics, quantizations, pipeline stages, hardware and benchmarks it is about, so every record shows what is known about it. Every finding and every result says what kind of claim it is: verified in a source, a makers' claim, an independent measurement, a measurement on micro-root's boards, an estimate made here, this collection's recommendation, or an open question.

## Continuous view

The model views are those of Cooking and Physics: Timeline (lanes by kind, by release date, coloured by parameter count), Orbit (the same family, then the same architecture, then shared runtimes), Grid and Spectrum (sortable by release date, parameters, weights size, English WER, languages or speed), and Map, which crosses two facets such as architecture and size. The **Fits** menu dims models too large for an Orange Pi 5B, a laptop or a GPU; the **Language** menu dims models that do not list a language; the **Licence** menu dims models under another kind of licence (public domain, permissive, Creative Commons, copyleft, custom or restricted) or another licence. The green heart likes a model, kept in your browser only. Open a card for the whole profile and every finding about the model.

The **Adjacent possible** view ([?view=canary](https://exergy-connect.github.io/speech-models/continuous.html?view=canary)) places every alternative to micro-root's Canary-1B v2 by its time for a 2 s command on the Orange Pi 5B and the weights it would load, marked as measured on micro-root, published or estimated. Opening one shows what the switch would gain, lose and cost.

The **Study** view ([?view=study](https://exergy-connect.github.io/speech-models/continuous.html?view=study)) lays out the topics by area with the architectures, runtimes, metrics, quantization schemes, pipeline stages, systems, benchmarks and hardware. Opening a topic shows its findings with their evidence, sources and the records they are about; opening any other record shows its fields and every finding about it.

Browser agents can use every control through [WebMCP](https://webmachinelearning.github.io/webmcp/) tools; [AGENTS.md](AGENTS.md#agents-on-the-site-webmcp) lists them.

## Contributing

Corrections, new models and new findings are welcome, one model or one topic per pull request. [AGENTS.md](AGENTS.md#contributing) has the steps; contributors are anonymous unless they ask to be named.

## Credits

Interaction ideas from Chuanqi Sun's [Continuous UI for Generative Media](https://github.com/chuanqisun/continuous-ui), by way of Exergy ∞ Physics and Cooking. Facts belong to their sources, cited on every record.
