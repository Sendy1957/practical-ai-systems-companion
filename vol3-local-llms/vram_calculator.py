#!/usr/bin/env python3
"""Zero-Dependency Local LLM VRAM & KV-Cache Sizing Calculator.

Companion CLI to Book 3: Local LLMs in Practice — Alexandru Tudorica.
Implements the practical sizing formulas from Part I & Appendix A to catch
silent GPU-to-CPU offload spills before downloading a 40 GB GGUF checkpoint.

Example:
  python vram_calculator.py --params 14 --quant Q4_K_M --ctx 16384 --parallel 2 --gpu-vram 16 --bandwidth 504 --rag
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass

# Empirical GB-per-billion-parameters multipliers (includes GGUF metadata + quantization block overhead)
QUANT_GB_PER_B: dict[str, float] = {
    "Q3_K_M": 0.48,
    "Q4_K_M": 0.60,
    "Q5_K_M": 0.71,
    "Q6_K": 0.82,
    "Q8_0": 1.06,
    "FP16": 2.00,
}

# Approximate KV-cache bytes per token per billion params for modern GQA models (Llama 3 / Qwen 2.5 / Mistral)
# Calibrated to ~1.0–2.5 GB at 16K context with Q8_0 KV cache on 7B–32B dense checkpoints.
KV_CACHE_MULT: dict[str, float] = {
    "fp16": 2.0,
    "q8_0": 1.0,
    "q4_0": 0.55,
}


@dataclass(frozen=True)
class SizingReport:
    params_b: float
    quant: str
    context_tokens: int
    kv_cache_type: str
    parallel_slots: int
    weights_gb: float
    kv_cache_gb: float
    runtime_scratch_gb: float
    rag_models_gb: float
    total_vram_gb: float
    gpu_vram_gb: float
    headroom_gb: float
    fits_100pct_gpu: bool
    estimated_tok_per_sec: float | None
    recommendation: str


def estimate_vram(
    params_b: float,
    quant: str,
    ctx: int,
    kv_type: str,
    parallel: int,
    gpu_vram: float,
    bandwidth_gbs: float | None,
    include_rag: bool,
) -> SizingReport:
    quant_upper = quant.upper()
    kv_lower = kv_type.lower()

    if quant_upper not in QUANT_GB_PER_B:
        raise ValueError(f"Unsupported quant '{quant}'. Choose from: {', '.join(QUANT_GB_PER_B)}")
    if kv_lower not in KV_CACHE_MULT:
        raise ValueError(f"Unsupported kv-type '{kv_type}'. Choose from: {', '.join(KV_CACHE_MULT)}")

    weights_gb = round(params_b * QUANT_GB_PER_B[quant_upper], 2)

    # Practical GQA KV-cache formula: ~0.095 GB per 1K context per 10B params at Q8_0 (scales by slot count)
    kv_per_slot_gb = (ctx / 1024.0) * (params_b / 10.0) * 0.095 * KV_CACHE_MULT[kv_lower]
    kv_cache_gb = round(max(0.25, kv_per_slot_gb * parallel), 2)

    # CUDA / Metal compute graphs and activation scratch buffers (~1.5 GB small models, ~2.0 GB larger)
    runtime_scratch_gb = 1.5 if params_b <= 14 else 2.0
    rag_models_gb = 1.2 if include_rag else 0.0

    total_vram_gb = round(weights_gb + kv_cache_gb + runtime_scratch_gb + rag_models_gb, 2)
    headroom_gb = round(gpu_vram - total_vram_gb, 2)
    fits = headroom_gb >= 0.0

    est_tps: float | None = None
    if bandwidth_gbs is not None and bandwidth_gbs > 0:
        # Memory-bandwidth-bound decode roof (~72% practical utilization on modern CUDA/Metal kernels)
        raw_tps = (bandwidth_gbs * 0.72) / max(weights_gb, 0.5)
        if not fits:
            # Partial CPU spill degrades token throughput drastically (often 4x-8x slower)
            raw_tps *= 0.22
        est_tps = round(raw_tps, 1)

    if fits and headroom_gb >= 1.5:
        rec = "SAFE FIT: 100% GPU resident with comfortable KV-cache headroom."
    elif fits:
        rec = "TIGHT FIT: Fits in VRAM, but monitor `ollama ps` closely; avoid raising num_ctx or NUM_PARALLEL."
    else:
        rec = (
            f"VRAM OVERFLOW by {abs(headroom_gb):.2f} GB: Partial CPU offload will crush speed to ~3-8 tok/s. "
            "Fix: enable OLLAMA_FLASH_ATTENTION=1 + OLLAMA_KV_CACHE_TYPE=q8_0, lower NUM_PARALLEL to 1, "
            "reduce num_ctx, or step down one quantization tier."
        )

    return SizingReport(
        params_b=params_b,
        quant=quant_upper,
        context_tokens=ctx,
        kv_cache_type=kv_lower,
        parallel_slots=parallel,
        weights_gb=weights_gb,
        kv_cache_gb=kv_cache_gb,
        runtime_scratch_gb=runtime_scratch_gb,
        rag_models_gb=rag_models_gb,
        total_vram_gb=total_vram_gb,
        gpu_vram_gb=gpu_vram,
        headroom_gb=headroom_gb,
        fits_100pct_gpu=fits,
        estimated_tok_per_sec=est_tps,
        recommendation=rec,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Estimate GPU VRAM / Unified Memory requirements for local GGUF LLMs."
    )
    parser.add_argument("--params", type=float, required=True, help="Model size in billions (e.g. 8, 14, 32, 70)")
    parser.add_argument(
        "--quant",
        default="Q4_K_M",
        choices=list(QUANT_GB_PER_B.keys()),
        help="Weight quantization format (default: Q4_K_M)",
    )
    parser.add_argument("--ctx", type=int, default=16384, help="Context window num_ctx (default: 16384)")
    parser.add_argument(
        "--kv-type",
        default="q8_0",
        choices=list(KV_CACHE_MULT.keys()),
        help="KV cache quantization (default: q8_0)",
    )
    parser.add_argument("--parallel", type=int, default=1, help="Concurrent OLLAMA_NUM_PARALLEL slots (default: 1)")
    parser.add_argument("--gpu-vram", type=float, required=True, help="Usable GPU VRAM or Apple Unified Memory in GB")
    parser.add_argument(
        "--bandwidth",
        type=float,
        default=None,
        help="Optional GPU memory bandwidth in GB/s (e.g. 504 for RTX 4070, 1008 for RTX 4090, 400 for M3 Max)",
    )
    parser.add_argument(
        "--rag",
        action="store_true",
        help="Reserve +1.2 GB for resident embeddings + reranker (nomic-embed-text + bge-reranker-v2-m3)",
    )
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.params <= 0 or args.ctx <= 0 or args.parallel <= 0 or args.gpu_vram <= 0:
        print("Error: --params, --ctx, --parallel, and --gpu-vram must all be positive numbers.", file=sys.stderr)
        return 2

    report = estimate_vram(
        params_b=args.params,
        quant=args.quant,
        ctx=args.ctx,
        kv_type=args.kv_type,
        parallel=args.parallel,
        gpu_vram=args.gpu_vram,
        bandwidth_gbs=args.bandwidth,
        include_rag=args.rag,
    )

    if args.json:
        print(json.dumps(asdict(report), indent=2))
        return 0 if report.fits_100pct_gpu else 1

    print(f"=== Local LLM VRAM Estimate ({report.params_b:g}B {report.quant}) ===")
    print(f"  Model Weights      : {report.weights_gb:6.2f} GB")
    print(f"  KV Cache ({report.kv_cache_type:4s})    : {report.kv_cache_gb:6.2f} GB  (ctx={report.context_tokens}, parallel={report.parallel_slots})")
    print(f"  CUDA/Metal Scratch : {report.runtime_scratch_gb:6.2f} GB")
    if report.rag_models_gb > 0:
        print(f"  RAG Embed+Reranker : {report.rag_models_gb:6.2f} GB")
    print("  ----------------------------------------")
    print(f"  TOTAL ESTIMATED    : {report.total_vram_gb:6.2f} GB / {report.gpu_vram_gb:.2f} GB usable")
    print(f"  HEADROOM           : {report.headroom_gb:+6.2f} GB")
    if report.estimated_tok_per_sec is not None:
        print(f"  EST. DECODE SPEED  : ~{report.estimated_tok_per_sec} tok/s")
    print(f"  VERDICT            : {report.recommendation}")
    return 0 if report.fits_100pct_gpu else 1


if __name__ == "__main__":
    raise SystemExit(main())
