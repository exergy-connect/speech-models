# Systems

This folder puts models together into deployable systems: what runs where, how much memory it takes, and what latency the published figures support. Unlike the single-model pages, these pages reason about combinations, so most of their conclusions are this collection's own and are labelled as such.

| Page | What it covers |
|---|---|
| [local-voice-assistant.md](local-voice-assistant.md) | End-to-end architectures for a local voice assistant, cascaded and full-duplex, with three reference stacks (an embedded ARM board with an NPU, a laptop CPU, a single consumer GPU), their memory, published stage latencies and risks. Written by hand. |
| [micro-root.md](micro-root.md) | micro-root's own voice pipeline on its boards: what it runs today and how. micro-root is a private repository; this page is the public description. |
| [canary-alternatives.md](canary-alternatives.md) | The adjacent possible for micro-root's recognizer: each model that could replace Canary-1B v2, with what it would gain, lose and cost on the Orange Pi 5B and the T480. Generated from the xFrame data by `tools/build_pages.py`; edit the data, not the page. |

Related pages:

- [../speech/realtime-pipeline.md](../speech/realtime-pipeline.md): each stage of the voice pipeline on its own.
- [../speech/asr.md](../speech/asr.md), [../speech/tts.md](../speech/tts.md), [../multimodal/language-models.md](../multimodal/language-models.md): the models for each stage.
- [../benchmarks/micro-root-measurements.md](../benchmarks/micro-root-measurements.md): figures measured on micro-root's own hardware.

## Open questions

- None of the stacks in [local-voice-assistant.md](local-voice-assistant.md) has been measured as one system; their latency and memory totals are estimates built from per-stage figures.

Last verified: 2027-01-01
