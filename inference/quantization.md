# Quantization

This page covers the quantization methods used for the models in the data: llama.cpp's k-quants and i-quants, quantization-aware training (QAT) releases, GPTQ and AWQ, the FP8, MXFP4 and NVFP4 floating-point formats, and NPU quantization on Rockchip. For each it gives the accuracy loss that is reported, and says where none is. Per-model GGUF files for the speech recognizers are on [gguf.md](gguf.md).

## GGUF k-quants and i-quants (llama.cpp)

- llama.cpp quantizes in two steps: convert the model to a high-precision GGUF, then run `llama-quantize`. Accuracy loss is measured as perplexity or KL divergence, and an importance matrix (imatrix) reduces it (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).
- **k-quants** (Q2_K to Q6_K) mix quant types per tensor. **i-quants** (IQ1 to IQ4) came with the importance matrix and are meant for 2- to 4-bit use. Both are documented in the PRs the README links (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).
- Bits per weight for Llama-3.1-8B, from the llama.cpp README (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize):

  | Quant | Bits per weight |
  |---|---:|
  | F16 | 16.0 |
  | Q8_0 | 8.50 |
  | Q4_K_M | 4.89 |
  | Q4_K_S | 4.67 |
  | IQ4_XS | 4.46 |
  | Q3_K_M | 4.00 |
  | IQ2_XXS | 2.38 |

  The same table shows text generation speed rising as bits fall, from 29 tokens/s at F16 to 72 at Q4_K_M and about 80 at IQ2_XXS; the README does not name the hardware.
- Newer options: `--target-bpw` and `--target-size` pick a quant type for each tensor to hit a size budget and can score tensors with a measured KL probe, and a `PTQ1_0` ternary format was added (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).
- Multimodal projectors (`mmproj`) are small, and llama.cpp advises keeping them at bf16 or q8 because their quality sets the quality of the LLM's input (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize). Examples: Qwen3.5-0.8B mmproj-F16 is 205 MB and Gemma 4 E2B's projector is 987 MB [hf-unsloth-qwen3-5-0-8b-gguf](../references/sources.md#hf-unsloth-qwen3-5-0-8b-gguf) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf).
- Unsloth says its "Dynamic 2.0" GGUFs beat other quants, but the pages read give no figures (makers' claim) [hf-unsloth-qwen3-5-9b-gguf](../references/sources.md#hf-unsloth-qwen3-5-9b-gguf). It rates its Llama 4 Scout quants from "Ok" (1-bit) to "Best" (Q4_K_XL), also without figures (makers' claim) [hf-unsloth-llama-4-scout-gguf](../references/sources.md#hf-unsloth-llama-4-scout-gguf).

### In speech recognizers

On the core ASR models, transcribe.cpp's Q4_K_M files cost at most about 0.2 WER points on LibriSpeech test-clean against Q8_0, except Qwen3-ASR-1.7B (1.62% → 1.81%) (independent measurement) [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b). NVIDIA's converter keeps the pointwise-convolution weights of cache-aware RNN-T models in F16 in Q8_0 exports, because quantizing them caused long runs of blank output (verified) [github-nvidia-nemo-speech-cpp-conversion](../references/sources.md#github-nvidia-nemo-speech-cpp-conversion). Details on [gguf.md](gguf.md).

## Quantization-aware training releases

| Release | Method | Reported loss | Evidence |
|---|---|---|---|
| Gemma 3 QAT (2025-04-18) | about 5,000 training steps with the unquantized model's probabilities as targets | 54% less perplexity loss at Q4_0, measured with llama.cpp's perplexity tool; weights-only memory 1B 2 GB → 0.5 GB, 4B 8 GB → 2.6 GB | makers' claim [google-blog-gemma-3-qat](../references/sources.md#google-blog-gemma-3-qat) |
| Gemma 4 QAT (2026-06-05) | Q4_0 checkpoints; a separate mobile format for E2B and E4B with static activations, per-channel scales, 2-bit quantization of some token-generating parts and compressed embeddings and KV cache, bringing E2B to about 1 GB | no number; "higher quality than PTQ baselines" | makers' claim [google-blog-gemma-4-qat](../references/sources.md#google-blog-gemma-4-qat) |
| Llama 3.2 ExecuTorch builds | SpinQuant (rotation plus GPTQ) and QLoRA (QAT plus LoRA, then DPO); 4-bit groupwise weights (group 32), 8-bit embeddings and output layer | BFCL V2 25.7 → 15.9 (1B, SpinQuant) and 67.0 → 60.1 (3B, SpinQuant); QLoRA kept more (23.7 and 63.5); on a OnePlus 12 CPU decode about 2.5 times faster and memory about 40-50% lower | makers' claim [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) |
| LFM3-1.7B "QAD-Q4_0" GGUF | not explained on the card | none | verified that the 1,049.6 MB file exists [hf-liquidai-lfm3-1-7b-gguf](../references/sources.md#hf-liquidai-lfm3-1-7b-gguf) |
| Kimi K3 | trained with quantization awareness from the SFT stage, to MXFP4 weights and MXFP8 activations | none separate | verified [hf-moonshotai-kimi-k3](../references/sources.md#hf-moonshotai-kimi-k3) |

Google publishes the Gemma 3 QAT GGUFs itself: 1B is 1,003.5 MB, and 4B is 3,155.1 MB plus an 851.3 MB projector [hf-google-gemma-3-1b-it-qat-gguf](../references/sources.md#hf-google-gemma-3-1b-it-qat-gguf) [hf-google-gemma-3-4b-it-qat-gguf](../references/sources.md#hf-google-gemma-3-4b-it-qat-gguf). The official Gemma 4 Q4_0 GGUFs are 3,349.5 MB (E2B) and 5,154.9 MB (E4B), larger than the effective parameter count suggests because the per-layer embeddings are included (verified) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf).

## GPTQ and AWQ

- **GPTQ** is a one-shot, post-training method that quantizes weights to 3-4 bits using approximate second-order information. Its authors report "negligible" accuracy loss and 3.25x (A100) and 4.5x (A6000) speed-ups (makers' claim) [arxiv-2210-17323](../references/sources.md#arxiv-2210-17323).
- **AWQ** keeps 4-bit weights but scales up the roughly 1% of channels that matter most, found from activation statistics, with no backpropagation. Its authors report more than 3x speed-up over HF FP16 on desktop and mobile GPUs (makers' claim) [arxiv-2306-00978](../references/sources.md#arxiv-2306-00978).
- A study of over 500,000 evaluations of Llama-3.1 models (vendor-affiliated, peer study) found FP8 W8A8 "effectively lossless", INT8 W8A8 losing about 1-3% with tuning, and INT4 weight-only (W4A16, GPTQ-style) competitive with 8-bit. For vLLM, W4A16 is the cheapest for synchronous serving and W8A8 for continuous batching (independent measurement) [arxiv-2411-02355](../references/sources.md#arxiv-2411-02355).

## FP8, MXFP4 and NVFP4

- **MXFP4** is the OCP microscaling format: 4-bit E2M1 values that share one power-of-two E8M0 scale per block (verified) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4).
- In gpt-oss only the MoE expert weights are MXFP4; attention, router, embeddings and lm_head stay bf16 (verified) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4). OpenAI trained gpt-oss with MXFP4 experts and ran all its evaluations at that precision, so the published figures already include the quantization and there is no "full precision" score to lose against (verified) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b).
- Checkpoints are 12.8 GiB for 20b and 60.8 GiB for 120b [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925); ggml-org's GGUFs keep MXFP4 at 12,109.6 MB and 63,387.3 MB [hf-ggml-org-gpt-oss-gguf](../references/sources.md#hf-ggml-org-gpt-oss-gguf) (verified).
- Transformers runs MXFP4 with Triton kernels on CUDA (compute capability 7.5 and up), on XPU and on CPU. Otherwise it dequantizes to bf16, which roughly quadruples expert memory. MXFP4 weights cannot be fine-tuned without dequantizing (verified) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4).
- Other releases with 4- or 8-bit floating-point weights (verified): Mistral 5 Nano ships MXFP4 after MXFP8 pretraining [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano); Kimi K3 ships MXFP4 from QAT [hf-moonshotai-kimi-k3](../references/sources.md#hf-moonshotai-kimi-k3); DeepSeek-V4.1-Flash mixes FP8 and BF16, with an FP4 KV cache [hf-deepseek-v4-1-flash](../references/sources.md#hf-deepseek-v4-1-flash); LFM3 has FP8 and NVFP4 repositories [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b).
- NVIDIA's NeMo-Speech.cpp converter can write NVFP4 and MXFP4 GGUFs of its speech models (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models); no WER figures for them were found.
- Hypothesis, not a measurement: on CPU boards these floating-point formats matter less than GGUF integer quants, because llama.cpp's ARM kernels are built around its own Q4/Q8 blocks; the exception is gpt-oss, whose GGUF keeps MXFP4. No measurement of MXFP4 CPU speed on ARM was found.

## NPU quantization on Rockchip

- RKLLM 2.0.0 added W4A8 and W4A16 on RK3588, where older versions supported only W8A8. In Rockchip's table, W4A8 roughly matches W4A16 on decode speed and uses the least memory; W8A8 prefills faster but decodes about 25-40% slower (makers' claim) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) [tinycomputers-rk3588-npu](../references/sources.md#tinycomputers-rk3588-npu).
- Rockchip's speech examples in rknn_model_zoo are FP16 with fixed-length inputs (verified) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo).
- [micro-root](../systems/micro-root.md) runs Canary's encoder products, cross-attention keys and values, and subsampling in INT8 on the RK3588 NPU, Whisper medium's large projections in FP16, and Qwen3-ASR's products in FP16, because an exact INT8 convolution tile was slower than the CPU (verified) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme).

## What accuracy loss is reported

| Method | Reported loss | Kind |
|---|---|---|
| GGUF Q4_K_M on core ASR models | at most about 0.2 WER points on LibriSpeech test-clean, except Qwen3-ASR-1.7B (1.62% → 1.81%) | independent measurement |
| Gemma 3 QAT Q4_0 | 54% less perplexity loss at Q4_0 | makers' claim |
| Gemma 4 QAT | no number | makers' claim |
| Llama 3.2 SpinQuant / QLoRA | BFCL V2 25.7 → 15.9 (1B) and 67.0 → 60.1 (3B) with SpinQuant | makers' claim |
| GPTQ | "negligible" | makers' claim |
| FP8 W8A8, INT8 W8A8, W4A16 on Llama-3.1 | lossless; about 1-3%; competitive with 8-bit | independent measurement |
| MXFP4 in gpt-oss | included in all published figures | verified |
| Rockchip W4A8, W4A16, W8A8 | none published | open question |
| Unsloth Dynamic 2.0 | no figures | makers' claim |

## Sources

[github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize) [hf-unsloth-qwen3-5-0-8b-gguf](../references/sources.md#hf-unsloth-qwen3-5-0-8b-gguf) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf) [hf-unsloth-qwen3-5-9b-gguf](../references/sources.md#hf-unsloth-qwen3-5-9b-gguf) [hf-unsloth-llama-4-scout-gguf](../references/sources.md#hf-unsloth-llama-4-scout-gguf) [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) [github-nvidia-nemo-speech-cpp-conversion](../references/sources.md#github-nvidia-nemo-speech-cpp-conversion) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [google-blog-gemma-3-qat](../references/sources.md#google-blog-gemma-3-qat) [hf-google-gemma-3-1b-it-qat-gguf](../references/sources.md#hf-google-gemma-3-1b-it-qat-gguf) [hf-google-gemma-3-4b-it-qat-gguf](../references/sources.md#hf-google-gemma-3-4b-it-qat-gguf) [google-blog-gemma-4-qat](../references/sources.md#google-blog-gemma-4-qat) [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) [hf-liquidai-lfm3-1-7b-gguf](../references/sources.md#hf-liquidai-lfm3-1-7b-gguf) [hf-moonshotai-kimi-k3](../references/sources.md#hf-moonshotai-kimi-k3) [arxiv-2210-17323](../references/sources.md#arxiv-2210-17323) [arxiv-2306-00978](../references/sources.md#arxiv-2306-00978) [arxiv-2411-02355](../references/sources.md#arxiv-2411-02355) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b) [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925) [hf-ggml-org-gpt-oss-gguf](../references/sources.md#hf-ggml-org-gpt-oss-gguf) [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano) [hf-deepseek-v4-1-flash](../references/sources.md#hf-deepseek-v4-1-flash) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) [tinycomputers-rk3588-npu](../references/sources.md#tinycomputers-rk3588-npu) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme)

## Open questions

- Rockchip publishes no accuracy loss for its W4A8, W4A16 and W8A8 quantizations.
- What "QAD" means in Liquid AI's QAD-Q4_0 GGUF; the card does not explain it.
- No measurement of MXFP4 CPU speed on ARM.
- No WER figures for NVFP4 or MXFP4 speech-model GGUFs.

Last verified: 2027-01-01
