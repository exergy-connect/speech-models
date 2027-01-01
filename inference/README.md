# Inference

This folder covers how the models in [models/](../models/README.md) are run: the runtimes and hardware back ends, the GGUF files that exist for the core speech recognizers, and the quantization methods that shrink them. The runtime records behind these pages are in `xframe/data/references.json` (`runtime`).

| Page | Content |
|---|---|
| [runtimes.md](runtimes.md) | The deployment landscape: ggml and llama.cpp, whisper.cpp, NeMo-Speech.cpp, transcribe.cpp, ONNX Runtime and sherpa-onnx, NVIDIA's TensorRT, Riva and NIM, CPU-only use, the browser, and NPUs; ends with a table of which runtime runs which ASR family |
| [gguf.md](gguf.md) | Official and community GGUF files for each core ASR model, their quantization levels and measured WER cost, and [micro-root](../systems/micro-root.md)'s own Q8_0 Canary file |
| [quantization.md](quantization.md) | k-quants and i-quants, quantization-aware training, GPTQ and AWQ, FP8, MXFP4 and NVFP4, and NPU quantization on Rockchip, with the accuracy loss that is reported |

Two points run through all three pages:

- A converted or quantized file is not the checkpoint the model card describes, and a figure measured on one runtime does not transfer to another; see [../benchmarks/README.md](../benchmarks/README.md).
- Official (maker-published) and community conversions are kept apart, as the `status` field of each weights record does (`official`, `community`, `micro_root`).

## Open questions

Each page lists its own. The main gaps are whether micro-root's and transcribe.cpp's Canary GGUF layouts match, whether sherpa-onnx has Qwen3-ASR or RKNN builds of the core models, and the missing accuracy figures for Rockchip's NPU quantizations.

Last verified: 2027-01-01
