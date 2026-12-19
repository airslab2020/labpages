---
title: VP-VAE: Rethinking Vector Quantization via Adaptive Vector Perturbation
authors: Linwei Zhai, Mingzhi Lin, Han Ding, Cui Zhao, Fei Wang, Ge Wang, Zhi Wang, Wei Xi
institution: Xi'an Jiaotong University
theme: Discrete Representation Learning
summary: Accepted to ICLR 2027, VP-VAE replaces training-time quantization with latent perturbations that prepare the decoder for later discretization. Its adaptive MH-based implementation and lightweight FSP variant improve image and audio reconstruction, with evaluation on cross-dataset generalization and downstream image generation.
cover: ./assets/paper-reconstructions.png
coverAlt: Original images and reconstructions from VQ-VAE, SimVQ, FSQ, TokenBridge, FSP, and VP-VAE at a target capacity of 4096
eyebrow: ICLR 2027 · Accepted
bodyClass: vpvae-paper
code: https://github.com/zhai-lw/VP-VAE
paper: https://openreview.net/pdf?id=QoOG74NKO9
---

# Overview

Can an autoencoder learn useful discrete tokens without optimizing a codebook during training? **VP-VAE** approaches quantization from the decoder's viewpoint: replacing a latent vector with a code mainly introduces a local reconstruction error. Rather than jointly training an encoder and a moving codebook through surrogate gradients, VP-VAE trains the decoder to tolerate carefully designed latent perturbations and specifies the discrete tokenizer separately for inference.

The perturbations must satisfy two requirements: **scale alignment** with the error expected at the target codebook capacity, and **distribution consistency** with the learned latent space. The paper develops two implementations: a general **Metropolis-Hastings (MH)** mechanism with post-training K-Means, and **Finite Scalar Perturbation (FSP)**, a lightweight alternative under approximately uniform, bounded latents.

Accepted to **ICLR 2027**. Read the [OpenReview paper](https://openreview.net/pdf?id=QoOG74NKO9) or the [arXiv preprint](https://arxiv.org/abs/2602.17133).

## Authors And Affiliation

**[Linwei Zhai](https://openreview.net/profile?id=~Linwei_Zhai1)<sup>1</sup>, [Mingzhi Lin](https://openreview.net/profile?id=~Mingzhi_Lin1)<sup>1</sup>, [Han Ding](https://openreview.net/profile?id=~Han_Ding1)<sup>1</sup>, [Cui Zhao](https://openreview.net/profile?id=~Cui_Zhao1)<sup>1</sup>, [Fei Wang](https://openreview.net/profile?id=~Fei_Wang17)<sup>1</sup>, [Ge Wang](https://openreview.net/profile?id=~Ge_Wang4)<sup>1</sup>, [Zhi Wang](https://openreview.net/profile?id=~Zhi_Wang31)<sup>1</sup>, and [Wei Xi](https://openreview.net/profile?id=~Wei_Xi1)<sup>1</sup>**

<sup>1</sup> Xi'an Jiaotong University, China ([xjtu.edu.cn](https://www.xjtu.edu.cn/)).

## At A Glance

| Aspect | Scope |
| --- | --- |
| Problem | Training instability and codebook collapse in discrete representation learning |
| Principle | Replace training-time quantization with scale-aligned, distribution-consistent perturbations |
| General implementation | Adaptive MH perturbations; K-Means codebook after training |
| Lightweight implementation | FSP with bounded scalar perturbations and interval-centroid decoding |
| Image experiments | COCO reconstruction with a VQGAN encoder-decoder; zero-adaptation transfer to ImageNet |
| Audio experiments | LibriSpeech compression with an SQCodec encoder-decoder; zero-adaptation transfer to Common Voice |
| Target capacities | 256, 1024, 4096, and 16384; scalar methods use nearby factorized codebook sizes |

## From Quantization To Perturbation

### General MH-Based VP-VAE

Tokens are projected into a low-dimensional latent bottleneck. A FIFO queue of recent latent vectors supports nearest-neighbor estimates of the local density and perturbation scale. The radius depends on the target capacity: a larger codebook implies smaller cells and correspondingly smaller expected quantization errors.

An MH accept-reject step favors perturbations consistent with the empirical latent density, accounting for the position-dependent proposal radius. A latent normalization regularizer stabilizes the distances used by the estimator. After training, **K-Means constructs the codebook**; inference uses nearest-centroid lookup, with **no MH sampling**.

### Lightweight FSP

With an approximately uniform bounded latent prior, density estimation can be replaced by a support check. FSP applies centered uniform perturbations scaled by each dimension's bin width and rejects proposals outside the valid range. At inference, it maps each scalar to its interval's **centroid**, rather than rounding to a boundary-inclusive grid as in FSQ.

FSP requires neither nearest-neighbor density estimation nor post-training clustering. Its uniform-source justification assumes the latent prior is approximately satisfied; the activation must be paired with a matching pre-activation variance constraint.

<figure class="markdown-figure">
  <a href="./assets/paper-mechanism.png" target="_blank" rel="noopener"><img src="./assets/paper-mechanism.png" width="1518" height="388" alt="Figure 1: training perturbation scales versus inference quantization errors, distribution consistency with and without MH, and output distributions of FSQ and FSP" loading="lazy" decoding="async"></a>
  <figcaption>Figure 1. Mechanism-level evidence for scale alignment, distribution consistency, and the FSP decoding rule. Source: the conference manuscript, p. 8. Open the image for the full-resolution plots.</figcaption>
</figure>

## Image And Audio Reconstruction

Within each modality, methods share the encoder-decoder, reconstruction losses, optimizer, and training budget, differing in their quantization or perturbation modules. The experiments do not use a discriminator. **CVU** is code-usage perplexity divided by codebook size, measuring balance rather than simply counting codes used at least once.

At a nominal capacity of **4096**, the following results illustrate the comparison. FSQ and FSP use a factorized capacity of **4375**, so these are nearby-capacity comparisons, not identical codebook sizes.

| Method | Actual capacity | COCO PSNR (dB) | COCO SSIM | LibriSpeech PESQ | LibriSpeech STOI |
| --- | ---: | ---: | ---: | ---: | ---: |
| SimVQ | 4096 | 24.8338 | 0.7455 | 1.2519 | 0.3972 |
| FSQ | 4375 | 24.4481 | 0.7273 | 2.3821 | 0.9182 |
| FSP | 4375 | 24.8914 | 0.7473 | 2.5206 | 0.9257 |
| VP-VAE (MH) | 4096 | 24.6418 | 0.7481 | 2.4314 | 0.9214 |

FSP has the highest COCO PSNR at every reported capacity, while VP-VAE and FSP occupy the top two positions for audio PESQ and STOI. This is **not a sweep of every image metric**: SimVQ has the best COCO LPIPS and rFID in the reported comparisons. Coupled VQ-VAE and SimVQ exhibit severe codebook collapse on the audio setup; these failures are specific to the tested backbones and training protocol.

<figure class="markdown-figure">
  <a href="./assets/paper-main-results.png" target="_blank" rel="noopener"><img src="./assets/paper-main-results.png" width="1544" height="803" alt="Table 1: complete in-domain image and audio reconstruction results across four nominal codebook capacities" loading="lazy" decoding="async"></a>
  <figcaption>Table 1. COCO and LibriSpeech results, including reconstruction metrics and normalized code-usage perplexity. The manuscript reports rKID scaled by 10<sup>3</sup>; dashes indicate training failure. Source: p. 7.</figcaption>
</figure>

<figure class="markdown-figure">
  <a href="./assets/paper-reconstructions.png" target="_blank" rel="noopener"><img src="./assets/paper-reconstructions.png" width="1060" height="585" alt="Figure 2: original images and qualitative reconstructions, including an unseen ImageNet sample in the bottom row" loading="lazy" decoding="async"></a>
  <figcaption>Figure 2. Qualitative reconstruction at a nominal capacity of 4096. The bottom row is an out-of-distribution ImageNet example; the other rows illustrate different image characteristics. Source: p. 20.</figcaption>
</figure>

## Generalization And Downstream Generation

**Cross-dataset reconstruction:** models trained on COCO and LibriSpeech are evaluated on ImageNet and Common Voice, respectively, **without adaptation**. At capacity 16384, MH-based VP-VAE reaches **25.4548 dB PSNR on ImageNet** and **2.1565 PESQ / 0.8990 STOI on Common Voice**. These are reconstruction tests under distribution shift, not joint image-audio modeling or semantic recognition benchmarks.

**Autoregressive generation:** frozen tokenizers feed identical 18-layer Transformers trained on COCO, evaluated with 5,000 generated samples. VP-VAE achieves the lowest reported **KID (20.6388)** and FSP the highest **Recall (0.7542)**, while SimVQ has the lowest **FID (13.2357)** and VQ-VAE the lowest **NLL (8.9396)**. This experiment shows a fidelity-diversity-predictability trade-off rather than one method winning every metric. Generation KID is separate from reconstruction rKID.

## Efficiency And Scope

The general MH implementation pays for density estimation during training: the isolated module takes **6.42-79.83 ms** per batch of 1,024 latent tokens across target capacities, versus **1.36-1.48 ms** for FSP. Inference drops sampling and uses nearest-centroid lookup or scalar discretization; these module timings are **not end-to-end codec latency**.

The paper demonstrates image and audio tokenization using separate modality-specific backbones. It does not establish a single jointly trained multimodal tokenizer. The MH implementation's training cost and FSP's bounded, approximately uniform latent assumption are distinct practical considerations.

## Resources

- [OpenReview paper](https://openreview.net/pdf?id=QoOG74NKO9)
- [OpenReview record](https://openreview.net/forum?id=QoOG74NKO9)
- [arXiv preprint](https://arxiv.org/abs/2602.17133)
- [Public example code](https://github.com/zhai-lw/VP-VAE)

## Citation

```bibtex
@inproceedings{zhai2027vpvae,
  title = {{VP-VAE}: Rethinking Vector Quantization via Adaptive Vector Perturbation},
  author = {Zhai, Linwei and Lin, Mingzhi and Ding, Han and Zhao, Cui and Wang, Fei and Wang, Ge and Wang, Zhi and Xi, Wei},
  booktitle = {International Conference on Learning Representations},
  year = {2027},
  url = {https://openreview.net/forum?id=QoOG74NKO9}
}
```
