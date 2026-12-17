---
title: mmEgoHand: Egocentric Hand Pose Estimation and Gesture Recognition with Head-mounted Millimeter-wave Radar and IMU
authors: Yizhe Lv, Zhijian Wang, Tingting Zhang, Yunpeng Song, Han Ding, Jinsong Han, Fei Wang
institution: Xi'an Jiaotong University; Zhejiang University
summary: Accepted to IEEE TMC, mmEgoHand fuses head-mounted mmWave radar and IMU signals to estimate one- and two-hand poses and recognize eight interaction gestures. The updated study reports 93.46% gesture accuracy in controlled, quasi-stationary conditions, alongside pose-label analysis, participant-level LOSO evaluation, and CPU/Jetson profiling.
theme: Egocentric mmWave Sensing
cover: ./assets/tmc-overview.png
coverAlt: mmEgoHand head-mounted radar and IMU sensing concept for one- and two-hand interaction
eyebrow: IEEE TMC · Accepted
bodyClass: mmegohand-paper
code: https://github.com/airslab2020/mmEgoHand
paper: https://ieeexplore.ieee.org/document/11844121
---

# Overview

**mmEgoHand** has been accepted to **IEEE Transactions on Mobile Computing (TMC)**. It studies a camera-free inference alternative for hand interaction: a head-mounted millimeter-wave radar and an IMU estimate hand pose sequences, which then support gesture recognition. The system handles both **one-hand and two-hand gestures** from a wearer-relative viewpoint.

The evaluation covers **controlled, quasi-stationary sitting, lying, and standing conditions**, with natural head movement. It does not establish tracking performance while walking or turning. A camera is used during data collection to generate MediaPipe-derived pose pseudo labels, but is not an input at inference time.

<figure class="markdown-figure" id="sensing-setup-comparison">
  <a href="./assets/tmc-sensing-setup-comparison.png" target="_blank" rel="noopener"><img src="./assets/tmc-sensing-setup-comparison.png" width="3600" height="2775" alt="Comparison of frontal and egocentric radar sensing for body and hand pose estimation, highlighting mmEgoHand's head-mounted radar and IMU for one- and two-hand interaction" loading="lazy" decoding="async"></a>
  <figcaption>Sensing setup comparison based on Table 1: mmEgoHand combines an egocentric viewpoint with fine-grained one- and two-hand pose estimation.</figcaption>
</figure>

<figure class="markdown-figure">
  <a href="./assets/tmc-overview.png" target="_blank" rel="noopener"><img src="./assets/tmc-overview.png" width="768" height="384" alt="Figure 1: head-mounted radar and IMU estimate hand poses for gesture interaction" decoding="async"></a>
  <figcaption>Figure 1. Egocentric hand perception with head-mounted radar and IMU. Source: the updated TMC manuscript, p. 1.</figcaption>
</figure>

## Authors And Publication

**Yizhe Lv, Zhijian Wang, Tingting Zhang, Yunpeng Song, Han Ding, Jinsong Han, and Fei Wang.** The authors are affiliated with **Xi'an Jiaotong University** and **Zhejiang University**. Fei Wang is the corresponding author: [feynmanw@xjtu.edu.cn](mailto:feynmanw@xjtu.edu.cn).

This page follows the updated TMC manuscript. The [IEEE Xplore article](https://ieeexplore.ieee.org/document/11844121) provides the official publication, while the [public arXiv link](https://arxiv.org/abs/2501.13805) provides the preprint. The [official code and dataset repository](https://github.com/airslab2020/mmEgoHand) consolidates the earlier release.

## At A Glance

| Item | Reported setting or result |
| --- | --- |
| Sensors at inference | TI IWR6843 mmWave radar and a six-channel IMU |
| Target | 21 three-dimensional joints per hand; one- and two-hand interaction |
| Gesture vocabulary | Eight VR-style interaction gestures |
| Participants | 10 unique people, represented by 12 executing-hand settings |
| Recording conditions | Sitting in scene 1, lying in scene 2, standing in scene 3 |
| Input | A 2-second clip, resampled from 40 synchronized samples to 30 network frames |
| Pose MPJPE | 72.73 mm against MediaPipe-derived pseudo labels |
| Gesture accuracy | 93.46% under the main repetition-based protocol |
| Independent-user evaluation | 10-fold participant-level LOSO, reported separately |
| Model size | 293.11M parameters, including checkpoint-compatible legacy parameters |

## Radar Processing And Sensor Fusion

### From Radar Measurements To Heatmaps

The radar records at **20 frames per second**. A shared 256-point range FFT is followed by complex chirp-mean subtraction for static-clutter reduction. Two branches then produce **range-Doppler (RD)** and **range-angle (RA)** representations. Each has shape <code>F × 256 × 64</code>; concatenating them along the feature axis produces <code>F × 256 × 128</code>.

The RD branch averages magnitudes over four receive channels using the first transmit slot. The RA branch stacks the first two transmit slots into eight channels, uses a zero-padded 64-point channel FFT, and averages magnitudes over chirps. The implementation retains all 256 range bins and applies a fixed amplitude scale to RA only. These are heatmap inputs rather than sparse radar point clouds.

<figure class="markdown-figure">
  <a href="./assets/tmc-preprocessing.png" target="_blank" rel="noopener"><img src="./assets/tmc-preprocessing.png" width="768" height="387" alt="Figure 2: shared range processing, separate Doppler and angle FFT branches, and feature concatenation" loading="lazy" decoding="async"></a>
  <figcaption>Figure 2. Radar preprocessing in the released implementation. Source: p. 4.</figcaption>
</figure>

### A Two-Stage Recognition Pipeline

The first stage, **mmHandPose**, maps synchronized radar and IMU inputs to a sequence of estimated hand poses. A downstream classifier then recognizes the gesture from those poses. The camera-based annotation branch supplies training and evaluation targets only.

<figure class="markdown-figure">
  <a href="./assets/tmc-pipeline.png" target="_blank" rel="noopener"><img src="./assets/tmc-pipeline.png" width="1560" height="531" alt="Figure 3: radar and IMU encoders, pose and context decoders, and the separate camera pseudo-label branch" loading="lazy" decoding="async"></a>
  <figcaption>Figure 3. Sensor-to-pose pipeline. Camera-derived labels supervise training; radar and IMU are the inference inputs. Source: p. 5.</figcaption>
</figure>

## Network Design

The radar encoder uses five 3D-CNN stages followed by **six Transformer encoder blocks**. The IMU encoder uses a **two-layer LSTM with hidden size 512**, followed by six Transformer blocks. Both streams use eight attention heads. Their encoded features are combined by a **weighted sum: 0.9 radar + 0.1 IMU**, rather than concatenation.

The **Pose Decoder** contains six blocks and learns spatial pose representations. The **Context Decoder** contains 30 blocks and uses temporal context to refine predictions across the 30 network frames. The model uses **100 hand candidates**, each with 21 keypoints and hand/no-object scores, with Hungarian assignment during training and pose evaluation.

For downstream classification, left and right hands occupy separate 21-joint slots. A missing hand slot is zero-padded, producing a fixed **30 × 42 × 3** pose tensor. The slots use executing-hand metadata in this pipeline; they are not evidence of a separately validated handedness classifier.

<figure class="markdown-figure">
  <a href="./assets/tmc-network.png" target="_blank" rel="noopener"><img src="./assets/tmc-network.png" width="768" height="417" alt="Figure 4: mmWave encoder, IMU encoder, pose decoder, and context decoder architecture" loading="lazy" decoding="async"></a>
  <figcaption>Figure 4. Dual-decoder network architecture. Source: p. 5.</figcaption>
</figure>

The checkpoint-compatible model contains **293.11 million parameters**. Its executed feed-forward blocks use a 1024-dimensional hidden layer; legacy 2048-dimensional projections are retained for checkpoint compatibility but are not used in the forward path. The parameter count therefore describes the supplied full model, not just the active layers.

<figure class="markdown-figure mmegohand-portrait">
  <a href="./assets/tmc-implementation.png" target="_blank" rel="noopener"><img src="./assets/tmc-implementation.png" width="768" height="819" alt="Table 4: encoder and decoder depth, fusion weights, candidate count, input window, optimizer, and training settings" loading="lazy" decoding="async"></a>
  <figcaption>Table 4. Model and training settings, including the distinction between active and registered legacy FFN dimensions. Source: p. 6.</figcaption>
</figure>

## Dataset And Evaluation Protocol

The dataset contains **eight gestures**: click, swipe left, swipe right, swipe up, swipe down, swipe to bottom-right, zoom in, and zoom out. The six click/swipe gestures use one hand; zoom in and zoom out use two. The 10 volunteers contribute **12 participant-hand settings**, not 12 independent participants.

The three recording conditions pair **sitting with scene 1**, **lying with scene 2**, and **standing with scene 3**. Posture and scene are therefore coupled in the experiments, rather than forming nine independently sampled combinations.

<figure class="markdown-figure">
  <a href="./assets/tmc-hardware.png" target="_blank" rel="noopener"><img src="./assets/tmc-hardware.png" width="768" height="249" alt="Figure 5: head-mounted radar and IMU rig and camera annotation setup in sitting, lying, and standing conditions" loading="lazy" decoding="async"></a>
  <figcaption>Figure 5. Collection hardware and the three paired scene/posture conditions. Source: p. 7.</figcaption>
</figure>

| Dataset property | Value |
| --- | --- |
| Initial recordings | 5,760 clips: 3 conditions × 12 hand settings × 8 gestures × 20 repetitions |
| Valid instances after filtering | 5,176 |
| Training / test clips | 4,152 / 1,024 |
| Test repetitions | 5th, 10th, 15th, and 20th within each condition |
| Training repetitions | The remaining 16 repetitions |
| Raw radar / IMU / video rates | 20 Hz / 20 Hz / 20 FPS |
| Network sequence length | 30 frames per 2-second sample |
| Released dataset size | Approximately 26 GB |

The deterministic split keeps complete repetitions disjoint and distributes test trials through the acquisition sequence. However, the same people and conditions occur in both partitions, and nearby repetitions may remain correlated. **The main accuracy is not a cross-person or cross-session result.**

<figure class="markdown-figure">
  <a href="./assets/tmc-dataset-split.png" target="_blank" rel="noopener"><img src="./assets/tmc-dataset-split.png" width="768" height="279" alt="Table 6: 1384 training samples per condition and test counts of 364, 372, and 288, totaling 5176 valid clips" loading="lazy" decoding="async"></a>
  <figcaption>Table 6. Valid sample counts under the repetition-based split. Source: p. 8.</figcaption>
</figure>

## What The Pose Labels Measure

MediaPipe Hand Landmark SDK **0.10.1** supplies 21 three-dimensional world-landmark coordinates per hand. The model learns their camera-view output convention directly from paired radar and IMU recordings. The study does not perform camera-to-radar extrinsic calibration or a rigid coordinate transformation, so predicted poses should **not** be interpreted as calibrated radar-centered reconstructions.

The reported **MPJPE is an unnormalized 3D Euclidean error in millimeters against MediaPipe-derived pseudo labels**. It is not error against independent motion-capture ground truth and is not normalized by palm width or hand length.

The manuscript separately checks **720 manually annotated frames** from selected single-hand swipe sequences. Per-joint 2D errors are normalized by hand height in pixels: their means range from **0.097 to 0.163**, averaging **0.122**. This assesses image-plane label agreement only, not absolute 3D accuracy or two-hand annotation reliability.

<figure class="markdown-figure mmegohand-portrait">
  <a href="./assets/tmc-label-error.png" target="_blank" rel="noopener"><img src="./assets/tmc-label-error.png" width="768" height="741" alt="Table 7: hand-height-normalized 2D annotation discrepancies, separate from model MPJPE" loading="lazy" decoding="async"></a>
  <figcaption>Table 7. Selected-sample 2D pseudo-label quality analysis. These dimensionless values are not model MPJPE. Source: p. 8.</figcaption>
</figure>

<figure class="markdown-figure">
  <a href="./assets/tmc-annotation-check.png" target="_blank" rel="noopener"><img src="./assets/tmc-annotation-check.png" width="768" height="477" alt="Figure 6: manual 2D joint annotations in blue compared with MediaPipe landmarks in red" loading="lazy" decoding="async"></a>
  <figcaption>Figure 6. Manual versus MediaPipe image-plane annotations on selected one-hand examples. Source: p. 8.</figcaption>
</figure>

## Pose Estimation And Gesture Recognition Results

### Pose Estimation

| Method | MPJPE against pseudo labels |
| --- | ---: |
| mmEgoHand, radar + IMU | 72.73 mm |
| mmEgoHand, radar only | 96.42 mm |
| Radar + IMU, without Context Decoder | 109.02 mm |
| Reimplemented mm4Arm, single-hand setting | 165.19 mm |

IMU fusion reduces MPJPE by approximately **24.6%** relative to radar only in the measured quasi-stationary conditions. The Context Decoder ablation supports temporal context within the clip. The mm4Arm comparison uses a separately reimplemented, single-hand-only baseline, rather than an identical one-/two-hand task configuration.

### Pose-Mediated Gesture Recognition

The updated manuscript's **Table 8** reports the following results. Its best pose-mediated classifier, ResNet-50, achieves **93.46% overall accuracy** and **93.19% macro F1**. Macro recall is **93.20%**; it is distinct from overall accuracy.

| Recognition pipeline | Accuracy (%) | Precision (%) | Recall (%) | F1 (%) |
| --- | ---: | ---: | ---: | ---: |
| Pose + ResNet-50 | 93.46 | 93.34 | 93.20 | 93.19 |
| Pose + LSTM | 91.88 | 91.56 | 91.48 | 91.46 |
| Pose + GCN | 87.86 | 87.16 | 87.12 | 87.09 |
| Pose + ViT | 80.23 | 81.39 | 80.19 | 79.28 |
| One-stage mSeeNet | 87.08 | 86.73 | 86.59 | 86.60 |
| One-stage mGesNet | 83.72 | 81.98 | 81.56 | 81.64 |
| One-stage mmGesture | 70.67 | 70.01 | 68.83 | 68.81 |
| One-stage LSTM | 69.98 | 70.58 | 68.35 | 67.80 |
| One-stage ResNet-50 | 61.85 | 61.79 | 61.19 | 60.64 |
| One-stage ViT | 61.41 | 67.12 | 59.77 | 60.75 |

<figure class="markdown-figure">
  <a href="./assets/tmc-main-results.png" target="_blank" rel="noopener"><img src="./assets/tmc-main-results.png" width="1560" height="624" alt="Table 8: pose ablations and updated one-stage versus two-stage gesture recognition results" loading="lazy" decoding="async"></a>
  <figcaption>Table 8. Main comparisons under the repetition-based protocol. Pose errors and classification metrics describe different tasks. Source: p. 9.</figcaption>
</figure>

<figure class="markdown-figure mmegohand-portrait">
  <a href="./assets/tmc-pose-examples.png" target="_blank" rel="noopener"><img src="./assets/tmc-pose-examples.png" width="852" height="1479" alt="Figure 7: RGB reference frames, MediaPipe pseudo labels, and estimated poses for click, swipe down, zoom in, and swipe left" loading="lazy" decoding="async"></a>
  <figcaption>Figure 7. One- and two-hand pose examples. Red and blue markers distinguish displayed hand slots; they are not outputs from a separate handedness classifier. Source: p. 11.</figcaption>
</figure>

Most one-hand gestures are recognized well, while two-hand zoom gestures remain more difficult. The reported class recalls are **79.51% for zoom in** and **88.89% for zoom out**, with confusion between the two directions.

<figure class="markdown-figure mmegohand-portrait">
  <a href="./assets/tmc-confusion.png" target="_blank" rel="noopener"><img src="./assets/tmc-confusion.png" width="771" height="777" alt="Figure 8: eight-class gesture confusion matrix with counts and percentages" loading="lazy" decoding="async"></a>
  <figcaption>Figure 8. Gesture recognition confusion matrix. Source: p. 12.</figcaption>
</figure>

## Hand Counting: A Separate Auxiliary Evaluation

The hand-counting experiment **retrains the pose network with hand-count supervision**. It uses the two highest-scoring candidates and a threshold of **0.05**, selected on a held-out calibration set. The resulting predictions do not use reference keypoints, reference hand counts, or gesture labels.

Across **30,720 frames from 1,024 test clips**, the auxiliary model obtains **91.10% overall accuracy** and **86.63% balanced accuracy**. The main error is predicting one hand when two are present, affecting **21.83%** of the two-hand frames. There are no zero-hand reference examples, so this does not validate no-hand detection. These results should not be conflated with the original pose model's Hungarian-matched evaluation.

<figure class="markdown-figure">
  <a href="./assets/tmc-hand-count.png" target="_blank" rel="noopener"><img src="./assets/tmc-hand-count.png" width="768" height="273" alt="Table 10: auxiliary hand-count confusion matrix, including 95.10 percent one-hand recall and 78.17 percent two-hand recall" loading="lazy" decoding="async"></a>
  <figcaption>Table 10. Auxiliary one-/two-hand counting results from the retrained model. Source: p. 10.</figcaption>
</figure>

## Cross-Person And Few-Shot Evaluation

### Two Different Cross-Person Protocols

**Protocol 1** trains on settings No. 1-8 and tests on No. 9-12 from the participant-hand table. Gesture accuracy increases from **63.11% zero-shot** to **73.99% one-shot** and **83.97% two-shot** after classification-head fine-tuning.

**Protocol 2** is a **10-fold leave-one-subject-out evaluation over the 10 unique participants**. All recordings from the same person, including left- and right-hand settings, stay in the same fold. Mean accuracies are **64.99%, 72.38%, and 76.99%** for zero-, one-, and two-shot settings, respectively. These are averages over participants, not the main repetition-split accuracy.

<figure class="markdown-figure">
  <a href="./assets/tmc-loso-plot.png" target="_blank" rel="noopener"><img src="./assets/tmc-loso-plot.png" width="768" height="495" alt="Figure 9: per-participant zero-shot, one-shot, and two-shot gesture recognition under ten-fold LOSO" loading="lazy" decoding="async"></a>
  <figcaption>Figure 9. Participant-level LOSO accuracy. Few-shot gains vary across people. Source: p. 12.</figcaption>
</figure>

<figure class="markdown-figure">
  <a href="./assets/tmc-loso-results.png" target="_blank" rel="noopener"><img src="./assets/tmc-loso-results.png" width="1560" height="630" alt="Table 13: all ten held-out participants with zero-, one-, and two-shot accuracy, precision, recall, and F1" loading="lazy" decoding="async"></a>
  <figcaption>Table 13. Detailed LOSO results and participant-level means and standard deviations. Source: p. 13.</figcaption>
</figure>

### Cross-Posture/Scene And Cross-Hand Transfer

Holding out each scene/posture condition yields zero-shot accuracies of **54.35%, 51.42%, and 51.41%**. Two-shot calibration raises them to **74.97%, 76.97%, and 74.51%**. Because posture and scene change together, this experiment does not isolate their individual effects.

<figure class="markdown-figure">
  <a href="./assets/tmc-cross-posture.png" target="_blank" rel="noopener"><img src="./assets/tmc-cross-posture.png" width="768" height="570" alt="Table 14: same-condition results and held-out posture/scene transfer before and after few-shot calibration" loading="lazy" decoding="async"></a>
  <figcaption>Table 14. Paired scene/posture transfer experiments. Source: p. 13.</figcaption>
</figure>

Right-to-left hand transfer improves from **28.25% to 73.53%** with two-shot fine-tuning; left-to-right transfer improves from **24.95% to 77.18%**. These splits also introduce user differences, so they are not pure handedness-only tests. The findings motivate examples from both hands and pre-use calibration, rather than calibration-free deployment.

<figure class="markdown-figure">
  <a href="./assets/tmc-cross-hand.png" target="_blank" rel="noopener"><img src="./assets/tmc-cross-hand.png" width="768" height="435" alt="Table 15: left-to-right and right-to-left hand transfer with zero-, one-, and two-shot adaptation" loading="lazy" decoding="async"></a>
  <figcaption>Table 15. Cross-hand results, including the additional cross-person difficulty of these splits. Source: p. 13.</figcaption>
</figure>

## CPU And Jetson Profiling

The updated manuscript profiles the **pose network** on an Intel Core Ultra 9 275HX CPU and Jetson AGX Xavier. Every sample represents a **2-second gesture clip**, and timing uses batch size 1.

| Platform / mode | Pose-network latency per clip |
| --- | ---: |
| CPU, energy-saving | 157.90 ± 0.97 ms |
| CPU, balanced | 118.67 ± 1.66 ms |
| CPU, performance | 94.46 ± 1.31 ms |
| CPU, turbo | 90.24 ± 2.12 ms |
| Jetson AGX Xavier, MODE 10W | 299.87 ± 1.58 ms |
| Jetson AGX Xavier, MODE 15W DESKTOP | 147.29 ± 0.02 ms |
| Jetson AGX Xavier, MAXN | 112.17 ± 1.38 ms |

The full model has **293.11M parameters** and approximately **1118 MB of FP32 weights**. Reported operation counts are **33.09G FLOPs on CPU** and **34.12G on Jetson**, with the small difference attributed to implementation/profiler accounting. The Jetson table averages 100 repeated test-set runs; this is not a 100-seed training study.

These inference times are shorter than the 2-second input duration, but **exclude radar preprocessing, data transfer, and downstream gesture classification/output**. They therefore do not establish the complete interactive latency of a head-mounted system. Likewise, power-mode names are settings, not measurements of total device power.

<figure class="markdown-figure">
  <a href="./assets/tmc-edge-overhead.png" target="_blank" rel="noopener"><img src="./assets/tmc-edge-overhead.png" width="1560" height="369" alt="Table 9: CPU and Jetson model size, operation counts, latency, throughput, memory, power, and profiling notes" loading="lazy" decoding="async"></a>
  <figcaption>Table 9. Network-level computational overhead. CPU and GPU/SOC power figures have different measurement scopes and should not be treated as directly interchangeable whole-device power. Source: p. 10.</figcaption>
</figure>

## Scope And Limitations

- **Motion:** the current evidence covers quasi-stationary interaction, not sustained walking, turning, or large-amplitude body motion. The acquisition prototype remains tethered to a stationary computer.
- **Pose supervision:** all 3D errors are relative to camera-derived pseudo labels. The separate 2D study cannot establish independent 3D ground-truth accuracy.
- **Evaluation:** interleaved repetitions may retain session correlation; independent-session and alternative chronological partitions are not evaluated.
- **Generalization:** cross-user, cross-scene/posture, and cross-hand results reveal substantial domain gaps, with short calibration improving performance.
- **Hardware and privacy:** the current rig is bulky, and miniaturizing the radar can trade off angular resolution and signal quality. Avoiding camera input does not eliminate all privacy risks of radar sensing.

## Resources

- [IEEE Xplore article](https://ieeexplore.ieee.org/document/11844121)
- [Official code and dataset repository](https://github.com/airslab2020/mmEgoHand)
- [arXiv preprint, earlier public version](https://arxiv.org/abs/2501.13805)
- **Publication status:** accepted to IEEE Transactions on Mobile Computing, 2026.

## Citation

```bibtex
@article{lv2026mmegohand,
  title = {mmEgoHand: Egocentric Hand Pose Estimation and Gesture Recognition with Head-mounted Millimeter-wave Radar and IMU},
  author = {Lv, Yizhe and Wang, Zhijian and Zhang, Tingting and Song, Yunpeng and Ding, Han and Han, Jinsong and Wang, Fei},
  journal = {IEEE Transactions on Mobile Computing},
  year = {2026}
}
```
