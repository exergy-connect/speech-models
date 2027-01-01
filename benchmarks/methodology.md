# Benchmarking methodology for speech recognition

This page gives a reproducible method for comparing ASR models on identical audio inputs and identical hardware, and says how to record the results in `xframe/data`. The aim is a comparison that holds up when repeated, not a one-off ranking; see [README.md](README.md) for why rankings do not transfer between setups.

## What has a reference method and what does not

| Metric | Reference method in the sources | Status |
|---|---|---|
| WER, CER | Open ASR Leaderboard normalizer and scoring | published method [open-asr-leaderboard-normalizer](../references/sources.md#open-asr-leaderboard-normalizer) |
| RTFx, RTF | Open ASR Leaderboard definition; Rockchip reports RTF | published definition [open-asr-leaderboard-normalizer](../references/sources.md#open-asr-leaderboard-normalizer) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo) |
| Noise robustness | Whisper's SNR protocol with added white and pub noise | published method [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356) |
| Names and key words | Individual Word Error Rate on Earnings-22; entity sets on the leaderboard | published method [arxiv-2203-15591](../references/sources.md#arxiv-2203-15591) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard) |
| Peak RAM | `getrusage` maximum resident set size | documented system call [man7-getrusage](../references/sources.md#man7-getrusage) |
| First-partial latency | none | **no published reference method**; definition below is this collection's |
| Final latency | none | **no published reference method**; definition below is this collection's |
| Interim stability | Shangguan et al.'s approach; exact formula not read | approach only [arxiv-2006-01416](../references/sources.md#arxiv-2006-01416) |
| Peak VRAM | none read | **no published sampling method** |
| CPU and GPU utilization | none | **no published reference method** |
| Keyword error rate on your own list | none | **no published reference method** |

## 1. Fixed inputs and environment

- **Pin everything.** Pin dataset revisions (the leaderboard uses commit SHAs), the container image for each model family, and the runtime version. Store raw hypotheses, so scores can be recomputed when the normalizer changes (verified) [open-asr-leaderboard-submit-utils](../references/sources.md#open-asr-leaderboard-submit-utils) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard).
- **One processing path.** Use the same pre- and post-processing for every dataset, as ESB does (verified) [arxiv-2210-13352](../references/sources.md#arxiv-2210-13352).
- **One input format.** Resample all audio once to 16 kHz mono PCM, which the reference models read: Silero VAD takes 8 or 16 kHz [github-snakers4-silero-vad](../references/sources.md#github-snakers4-silero-vad), Smart Turn 16 kHz mono [github-pipecat-ai-smart-turn](../references/sources.md#github-pipecat-ai-smart-turn), transcribe.cpp's Canary 16 kHz mono [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary) (verified).
- **Record the setup.** CPU model and thread count, GPU or NPU and driver, clock or frequency settings (Rockchip's figures assume maximum NPU frequency [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo)), precision and runtime version.
- **Warm up.** Run warm-up steps before timing; the leaderboard forces 10 when torch.compile is used. Leave model load time out of RTFx, and report it separately (verified) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard).

## 2. Accuracy: WER and CER

- **Normalize first**, with the Open ASR normalizer (verified) [open-asr-leaderboard-normalizer](../references/sources.md#open-asr-leaderboard-normalizer):
  - English: lower-case; remove non-speech tags and symbols; remove filler words (uh, um, hmm ...); expand contractions; turn spelled-out numbers into digits; use US spelling; collapse spaced acronyms ("b b c" becomes "bbc"); map name variants.
  - Multilingual: lower-case, strip punctuation, diacritics optional.
  - It comes from Whisper's normalizer, which its authors warn may be tuned to Whisper's output style (verified) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356).
- **Score** WER in percent per dataset. Use CER for zh and ko, as the leaderboard does. An average is the unweighted mean of per-dataset WERs (verified) [open-asr-leaderboard-normalizer](../references/sources.md#open-asr-leaderboard-normalizer) [hf-space-open-asr-leaderboard-app](../references/sources.md#hf-space-open-asr-leaderboard-app).
- **Per language.** Report each language separately, not only the average. Datasets: FLEURS (102 languages, parallel read speech) [arxiv-2205-12446](../references/sources.md#arxiv-2205-12446), MLS (8 languages, audiobooks) [arxiv-2012-03411](../references/sources.md#arxiv-2012-03411) and Common Voice (crowdsourced; give the release) [arxiv-1912-06670](../references/sources.md#arxiv-1912-06670). The leaderboard's multilingual track covers only the languages each model supports (Parakeet v3 on 6, Qwen3-ASR-1.7B on 8), so compare models only on the languages both cover (verified) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard).

## 3. Speed: RTF and RTFx

- **RTFx** = total audio seconds / total transcription seconds, pooled over the splits (verified) [open-asr-leaderboard-normalizer](../references/sources.md#open-asr-leaderboard-normalizer) [hf-space-open-asr-leaderboard-app](../references/sources.md#hf-space-open-asr-leaderboard-app).
- **RTF** = 1/RTFx, as Rockchip's zoo reports it [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo).
- **Always give the batch size.** Leaderboard RTFx is measured at large batches (64 in the paper) on data-center GPUs, so it says little about batch-1 latency on a laptop or board (verified that batch size and GPU are part of the setup) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961).
- The leaderboard paper does not say what "transcription time" leaves out (open question).

## 4. Latency in streaming: first partial, final, stability

These definitions are this collection's; no source gives a reference method for them.

- **First-partial latency**: time from the first audio sample sent to the first non-empty partial transcript. Also report the look-ahead or chunk setting, as the cache-aware paper reports latency per look-ahead [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279). Qwen3-ASR calls this time to first token and reports 92 ms at best (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- **Final latency**: time from the end of speech, taken from the reference timestamp or the VAD end point, to the final transcript of the utterance. Include VAD and end-of-turn delays: faster-whisper's default drops only silences over 2 s [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper), and Smart Turn runs about 65 ms after silence in its cloud test [github-pipecat-ai-smart-turn](../references/sources.md#github-pipecat-ai-smart-turn). Whisper-Streaming's 3.3 s is a latency of this kind (makers' claim) [arxiv-2307-14743](../references/sources.md#arxiv-2307-14743).
- **Stability**: log every partial hypothesis with a timestamp and count how many previously shown words change later, at word and segment level, following Shangguan et al., who show that quality gains can come at a cost in stability (verified, the approach) [arxiv-2006-01416](../references/sources.md#arxiv-2006-01416).
- **Keep speed and latency apart.** Measure latency at batch 1 with real-time audio pacing (audio sent no faster than real time), and RTFx separately; the two answer different questions (hypothesis, from the different setups above).

## 5. Memory and utilization

- **Peak RAM**: the maximum resident set size. `getrusage` gives `ru_maxrss` in KiB. For child processes it reports the largest child, not the process tree, so measure the process that runs the model (verified) [man7-getrusage](../references/sources.md#man7-getrusage).
- **Peak VRAM**: sample the device's memory use during the whole run, for example through NVML. faster-whisper reports this figure as "VRAM Usage" [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper); no source on the exact sampling method was read (open question).
- **CPU and GPU utilization**: sample at fixed intervals, for example 100 ms, and give both the mean and the peak. Record thread counts; faster-whisper's CPU figures use 8 threads [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper). The interval is a suggestion, not from a source.

## 6. Background noise

- **Whisper's protocol.** Add white noise and pub noise (Audio Degradation Toolbox) to LibriSpeech test-clean at SNRs from 40 dB down to −10 dB, computing SNR from each clip's signal power, and plot WER against SNR. Whisper overtook LibriSpeech-trained models below about 10 dB SNR of pub noise (verified) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356).
- **Noise sources.** MUSAN provides music, twelve-language speech and technical and non-technical noises under a Creative Commons licence [arxiv-1510-08484](../references/sources.md#arxiv-1510-08484). Mix its noise categories at fixed SNRs, for example 20, 10, 5, 0 and −5 dB, with a fixed random seed. The SNR grid and seed are a suggestion, not from a source.
- **Real noisy speech.** The leaderboard's English set now includes URGENT 2024, in noisy and clean variants (verified) [open-asr-leaderboard-submit-utils](../references/sources.md#open-asr-leaderboard-submit-utils).

## 7. Names, numbers and technical vocabulary

- **Earnings-22**: 119 hours of accented earnings calls; it proposes Individual Word Error Rate, to follow how particular key words are recognized (verified) [arxiv-2203-15591](../references/sources.md#arxiv-2203-15591).
- **SPGISpeech**: its references are fully formatted, with numbers and abbreviations, so it tests formatting once normalization is removed (verified) [arxiv-2104-02014](../references/sources.md#arxiv-2104-02014).
- **Leaderboard entity sets** (verified) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard):
  - Voice Arena Entity: 931 recordings of 133 entity-dense sentences (names, addresses, brands, technical terms, dates, amounts, codes, emails, URLs) in 7 accents.
  - VoiceCodeBench: 300 workplace recordings, scored by exact entity match (CTEM) with a pinned LLM judge.
- Report these apart from WER: the normalizer turns number words into digits, which can hide formatting errors.
- **Your own list.** Also measure keyword error rate on a list of the names and terms the application needs. This is a suggestion; no standard reference was read.

## Procedure

1. **Prepare the audio.** Download the chosen test sets at pinned revisions. Convert every file once to 16 kHz mono 16-bit PCM WAV and keep the converted files; every model reads the same files. For noise tests, mix noise into copies at the chosen SNRs with a fixed seed and keep those files too.
2. **Prepare references.** Keep the raw reference text and, separately, the normalized reference produced by the Open ASR normalizer. For the entity and formatting checks, keep the unnormalized reference as well.
3. **Fix the machine.** Use one machine for all models. Write down CPU, GPU or NPU, driver, operating system, frequency governor, thread count, runtime and its version, model file and precision. Close other workloads.
4. **Load and warm up.** Time the model load and record it. Run ten warm-up utterances that are not scored.
5. **Offline pass, for accuracy and RTFx.** Transcribe every file at a stated batch size. Record total audio seconds and total transcription seconds. Save each raw hypothesis with its file id.
6. **Streaming pass, for latency and stability.** For models that stream, play each file into the model in real time, in chunks of the stated size, at batch 1. Log every partial hypothesis with a wall-clock timestamp. Record the time of the first non-empty partial and of the final transcript, and the reference (or VAD) end-of-speech time.
7. **Sample resources.** During both passes sample RSS, device memory and CPU/GPU utilization at a fixed interval; keep `ru_maxrss` of the model process.
8. **Score.** Normalize hypotheses, compute WER per dataset and language (CER for zh and ko), the unweighted mean, RTFx, first-partial and final latency (median and a high percentile), revised-word counts from the partial logs, and keyword or entity error rates.
9. **Record.** Enter each figure in the data as below, with its setup string, and keep the raw hypotheses and logs with the run.

## Recording results in the data

Each figure is one `model_result` in the model's `results` array (see `xframe/model/model-model.json`):

| Field | Content |
|---|---|
| `metric.name` | `wer`, `cer` (percent), `rtfx` (seconds of audio per second), `rtf`, `first_partial_ms`, `final_ms`, `peak_ram_mb`, `vram_mb`; the schema also has `bleu`, `comet`, `load_s` and `score` |
| `metric.value` | the number |
| `metric.setup` | conditions: precision, runtime, cores or threads, batch size, chunk size, clip length, normalization |
| `benchmark_id` | the test set, from `references.json` (for example `librispeech-test-clean`, `fleurs`, `earnings22`); omit it for a micro-root fixture |
| `hardware_id` | the hardware, from `references.json` (for example `t480-cpu`, `orange-pi-5b-npu`) |
| `evidence` | `published` (makers or a leaderboard), `independent` (a third party), `micro_root` (micro-root's boards) or `estimate` (worked out here) |
| `source_id` | the source the figure comes from, from `sources.json` |
| `note` | caveats |

Published and measured figures go in separate result rows, never in one averaged value; the generated pages [published-results.md](published-results.md) and [micro-root-measurements.md](micro-root-measurements.md) keep them apart.

## Open questions

- What the Open ASR Leaderboard's "transcription time" leaves out.
- How faster-whisper samples its "VRAM Usage" figure.
- The exact formula of Shangguan et al.'s stability metric.
- CHiME-style far-field data was not read for this page.

Last verified: 2027-01-01
