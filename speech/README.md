# Speech

This folder covers speech recognition, speech synthesis and the audio processing around them. The pages are written by hand from the research notes and the xFrame data; every figure links to its entry in [../references/sources.md](../references/sources.md).

| Page | What it covers |
|---|---|
| [asr.md](asr.md) | Open-weight speech recognition: the six models compared most closely (Canary-1B v2, Parakeet TDT 0.6B v3, Whisper large-v3-turbo, Qwen3-ASR-0.6B, Nemotron Speech Streaming EN and Nemotron 3.5), the wider field by hardware class, language coverage and licences that limit commercial use. |
| [realtime-pipeline.md](realtime-pipeline.md) | The complete interactive voice pipeline: latency budget, first partials and revisions, end-of-turn detection, VAD, Opus and sample rates, diarization, timestamps, noise, and cascades against full-duplex models. |
| [tts.md](tts.md) | Text-to-speech models (Kokoro, Piper, Kyutai TTS, Chatterbox, Orpheus, CSM): size, languages, licence, first-audio latency and what runs on small boards. |

Related pages elsewhere:

- [../models/README.md](../models/README.md): one profile per model, generated from the data.
- [../benchmarks/published-results.md](../benchmarks/published-results.md) and [../benchmarks/micro-root-measurements.md](../benchmarks/micro-root-measurements.md): result tables, with published and micro-root figures kept apart.
- [../multimodal/audio-and-omni.md](../multimodal/audio-and-omni.md): speech-to-speech and audio-understanding models.
- [../systems/local-voice-assistant.md](../systems/local-voice-assistant.md): the pieces assembled into deployable stacks.

Each page marks its claims as *(verified)*, *(makers' claim)*, *(independent measurement)*, *(measured on micro-root)* or *(estimate)*, and ends with the open questions that could not be settled.

## Open questions

Questions that cut across the pages in this folder:

- The current Open ASR Leaderboard table could not be read, so every leaderboard average here is a card figure or from the leaderboard paper [hf-open-asr-leaderboard-versions](../references/sources.md#hf-open-asr-leaderboard-versions).
- No source measures recognition of names, numbers or technical vocabulary, or the pronunciation of them in TTS.
- Few figures exist for RK3588 boards; most small-board figures are from a Raspberry Pi 4 or 5.

Last verified: 2027-01-01
