---
title: Diversity through Bounded Agreement: A Controlled Geometric Regularizer in Multimodal Learning
authors: Zixuan Xia, Hao Wang, Pengcheng Weng, Yanyu Qian, Yangxin Xu, William Dan, Fei Wang
institution: University of Neuchâtel; University of Bern; Nanyang Technological University; Xi'an Jiaotong University
theme: Multimodal Learning
summary: DAGR combines modality-wise representation diversity with bounded cross-modal agreement. Published in TMLR, December 2026, it is evaluated on seven benchmarks spanning classification, clustering, retrieval, and RF-based human activity recognition, without architectural changes or additional inference-time computation.
cover: ./assets/tmlr-framework.png
coverAlt: DAGR training objective and geometric properties, combining intra-modal dispersion with bounded cross-modal agreement
eyebrow: TMLR · December 2026
bodyClass: dagr-paper
paper: https://openreview.net/pdf?id=KTyoKXSnva
---

# Overview

How much should multimodal representations agree? Balancing losses or gradients can help different modalities learn, but it does not directly determine the geometry of their intermediate representations. Features within a modality can become overly concentrated, while forcing paired modalities into exact alignment can suppress potentially useful differences.

**DAGR<sup>†</sup>** addresses this through **modality-wise diversity under bounded cross-modal agreement**. Its training-time objective encourages representations to remain diverse within each modality and penalizes paired cross-modal distances only when they exceed a tolerance. Once a pair is sufficiently close, the agreement penalty has zero gradient. The regularizer requires **no architectural changes, no additional trainable parameters, and no additional inference-time computation**.

The paper is published in **Transactions on Machine Learning Research (TMLR), December 2026**. [Read the paper](https://openreview.net/pdf?id=KTyoKXSnva) or visit its [OpenReview record](https://openreview.net/forum?id=KTyoKXSnva).

<figure class="markdown-figure">
  <a href="./assets/tmlr-framework.png" target="_blank" rel="noopener"><img src="./assets/tmlr-framework.png" width="1314" height="456" alt="Figure 1: DAGR adds diversity and bounded agreement losses to an existing multimodal training pipeline" decoding="async"></a>
  <figcaption>Figure 1. DAGR's training objective and geometric properties. Diversity acts within modalities; the finite agreement radius controls when paired representations attract each other. Source: the TMLR paper, p. 2.</figcaption>
</figure>

## Authors And Affiliations

**Zixuan Xia<sup>1,*</sup>, Hao Wang<sup>4,*</sup>, Pengcheng Weng<sup>2,4,*</sup>, Yanyu Qian<sup>3,4</sup>, Yangxin Xu<sup>4</sup>, William Dan<sup>4</sup>, and Fei Wang<sup>4,†</sup>**

1. Institute of Computer Science, University of Neuchâtel, Switzerland.
2. Department of Informatics, University of Bern, Switzerland.
3. College of Computing and Data Science, Nanyang Technological University, Singapore.
4. AIRS Lab, School of Software Engineering, Xi'an Jiaotong University, China.

**Equal contribution:** Zixuan Xia, Hao Wang, and Pengcheng Weng. **Corresponding author:** Fei Wang, [feynmanw@xjtu.edu.cn](mailto:feynmanw@xjtu.edu.cn).

## At A Glance

| Aspect | Scope |
| --- | --- |
| Core question | How can modalities agree without forcing their representations to coincide? |
| Method | Within-modality RBF uniformity plus a finite-radius, squared-hinge agreement penalty |
| Integration | Training-time regularization of normalized intermediate representations |
| Benchmarks | CREMA-D, Kinetics-Sounds, URFunny, CUBICC, Flickr30K, COCO, XRF55 |
| Tasks | Classification, clustering, and cross-modal retrieval |
| Sensing evaluation | WiFi, mmWave, and RFID under X-Fi and COMPASS |
| Deployment | Existing inference architecture is unchanged |

## Method: Diversity Without Exact Alignment

### Modality-Wise Diversity

For regularization, each intermediate representation is normalized to the unit sphere. An RBF-based uniformity objective is computed separately within each modality, discouraging representations from concentrating in a small region. This is a modality-wise geometric objective, not a requirement to push every sample from every modality apart indiscriminately.

Normalization is used for computing the regularizer; it does not replace the original task model or its prediction head. The selected intermediate representations must have the same dimensionality.

### Bounded Cross-Modal Agreement

For two paired, normalized representations, let <em>d</em> be their Euclidean distance and <em>τ</em> the allowed discrepancy. The pairwise penalty is:

<div class="dagr-equation" role="math" aria-label="Agreement loss equals the square of the maximum of zero and distance minus the tolerance radius">
  <em>ℓ</em><sub>a</sub>(<em>d</em>) = [max(0, <em>d</em> − <em>τ</em>)]<sup>2</sup>
</div>

- **Inside the radius:** when <em>d</em> ≤ <em>τ</em>, there is no agreement force.
- **Outside the radius:** attraction grows with the excess distance.
- **At τ = 0:** the penalty becomes ordinary squared-distance alignment.
- **At τ = 2:** the agreement term is disabled because distances between unit-normalized vectors cannot exceed 2.

The radius is a **distance budget**, not a target distance. It removes alignment pressure for sufficiently close pairs rather than simply weakening attraction everywhere. The agreement term is averaged over paired samples and modality pairs; when only one modality is available, it is set to zero while the diversity term remains.

### Training And Radius Selection

The fixed-weight objective adds the diversity and agreement losses to the original task loss. An optional DGL-based Pareto weighting scheme combines their gradients; inactive gradients are handled explicitly so that a zero agreement gradient does not automatically eliminate an active diversity contribution.

The paper also evaluates an adaptive radius: the median paired distance in each mini-batch is smoothed with an exponential moving average. This reduces the need to search for a fixed radius, although tuned fixed radii perform better in the reported CREMA-D and Kinetics-Sounds experiments.

## Seven Benchmarks, Three Task Families

### Audio-Visual And Three-Modal Recognition

Adding DAGR to DGL improves multimodal accuracy from **77.65% to 79.40% on CREMA-D** and from **75.44% to 77.15% on Kinetics-Sounds**. On the language-audio-visual **URFunny** benchmark, the reported multimodal F1 increases from **68.27 to 69.11**. These are absolute gains of 1.75, 1.71, and 0.84 percentage points, respectively.

<figure class="markdown-figure">
  <a href="./assets/tmlr-classification.png" target="_blank" rel="noopener"><img src="./assets/tmlr-classification.png" width="1422" height="606" alt="Table 1: audio, visual, and multimodal results on CREMA-D and Kinetics-Sounds, and multimodal F1 on URFunny" loading="lazy" decoding="async"></a>
  <figcaption>Table 1. Classification and F1 results. CREMA-D and Kinetics-Sounds results use three seeds; unimodal branches are evaluated from the jointly trained checkpoint by zeroing the other modality's embedding. Source: p. 5.</figcaption>
</figure>

### Image-Text Clustering

On **CUBICC**, adding DAGR to DCMEM raises joint clustering accuracy from **86.7% to 90.2%**, NMI from **78.4 to 79.7**, and ARI from **72.2 to 74.6**. Image-only and caption-only representations also improve. The CUBICC configuration uses **τ = 0**, so this result supports the combined regularization framework, not a specific advantage of a positive agreement radius.

<figure class="markdown-figure">
  <a href="./assets/tmlr-clustering.png" target="_blank" rel="noopener"><img src="./assets/tmlr-clustering.png" width="1422" height="600" alt="Table 2: CUBICC image-only, caption-only, and joint clustering ACC, NMI, and ARI" loading="lazy" decoding="async"></a>
  <figcaption>Table 2. Clustering results using the DCMEM framework. Source: p. 5.</figcaption>
</figure>

### CLIP-Based Retrieval

The retrieval experiments evaluate both directions on **Flickr30K** and **COCO**. Flickr30K image-to-text R@1 increases from **86.2 to 87.2**, while text-to-image R@1 increases from **72.9 to 75.1**. On COCO, the corresponding changes are **79.9 to 81.9** and **65.0 to 68.0**. Recall@5 and Recall@10 also improve in the reported table.

<figure class="markdown-figure">
  <a href="./assets/tmlr-retrieval.png" target="_blank" rel="noopener"><img src="./assets/tmlr-retrieval.png" width="1422" height="426" alt="Table 3: CLIP versus CLIP plus DAGR for image-to-text and text-to-image retrieval on Flickr30K and COCO" loading="lazy" decoding="async"></a>
  <figcaption>Table 3. Image-text retrieval, reported as Recall@1, Recall@5, and Recall@10. Source: p. 6.</figcaption>
</figure>

## XRF55: Multimodal Human Activity Recognition

The sensing experiments use **mmWave, WiFi, and RFID** from [XRF55](https://aiotgroup.github.io/XRF55/), covering all seven nonempty modality combinations. DAGR is added separately to **X-Fi** and [COMPASS](../compass-complete-multimodal-fusion-via-proxy-tokens-and-shared-spaces-for-ubiquitous-sensing/index.html), retaining each framework's training setup.

| Configuration | X-Fi baseline | X-Fi + DAGR | COMPASS baseline | COMPASS + DAGR |
| --- | ---: | ---: | ---: | ---: |
| mmWave | 82.33 | 83.57 | 88.55 | 90.56 |
| WiFi | 64.62 | 67.36 | 77.27 | 83.59 |
| RFID | 41.60 | 42.54 | 44.23 | 49.18 |
| mmWave + WiFi | 89.92 | 90.74 | 91.86 | 94.38 |
| mmWave + RFID | 83.76 | 85.84 | 89.91 | 90.58 |
| WiFi + RFID | 67.49 | 67.95 | 74.55 | 80.82 |
| All three | 90.09 | 91.01 | 90.45 | 95.00 |
| Average across seven configurations | 74.26 | 75.57 | 79.55 | 83.44 |

All values are accuracy (%). The average gains are **+1.31 points for X-Fi** and **+3.89 points for COMPASS**; these averages combine seven modality configurations and should not be confused with the all-three-modality result. Appendix Table 13 lists three seeds for X-Fi and one seed for COMPASS, so the two columns do not have identical repeat-count evidence.

<figure class="markdown-figure">
  <a href="./assets/tmlr-xrf55.png" target="_blank" rel="noopener"><img src="./assets/tmlr-xrf55.png" width="1422" height="567" alt="Table 4: all seven XRF55 modality configurations under X-Fi and COMPASS, with their DAGR variants and absolute gains" loading="lazy" decoding="async"></a>
  <figcaption>Table 4. XRF55 results under two multimodal sensing frameworks. Source: p. 6.</figcaption>
</figure>

## Representation Geometry

The paper measures class separation, nearest-neighbor purity, participation-ratio effective rank, paired drift, and agreement-band violations. These diagnostics distinguish a broad representation space from indiscriminate dispersion. On URFunny with AGM, for example, effective rank increases from **12.58 to 14.20** while paired drift decreases from **1.42 to 0.49**.

<figure class="markdown-figure">
  <a href="./assets/tmlr-geometry.png" target="_blank" rel="noopener"><img src="./assets/tmlr-geometry.png" width="1422" height="366" alt="Table 5: class separation, kNN purity, effective rank, paired drift, band violations, and task metrics" loading="lazy" decoding="async"></a>
  <figcaption>Table 5. Geometry diagnostics on CREMA-D and URFunny. The task scores in this diagnostic table are single-run values, separate from the main benchmark averages. Source: p. 7.</figcaption>
</figure>

<figure class="markdown-figure">
  <a href="./assets/tmlr-tsne.png" target="_blank" rel="noopener"><img src="./assets/tmlr-tsne.png" width="1410" height="636" alt="Figure 2: class-wise CREMA-D t-SNE representations comparing DGL and DGL with DAGR" loading="lazy" decoding="async"></a>
  <figcaption>Figure 2. Qualitative representation visualization, complementing the numerical geometry diagnostics. Source: p. 7.</figcaption>
</figure>

## Plug-In Generality And Robustness

### Across Optimization Methods

On CREMA-D, adding DAGR improves **17 of 18** backbone-modality settings across six optimization methods; the remaining audio-only case decreases by 0.17 points. On URFunny, all nine evaluated methods improve in F1-Macro, with gains ranging from **0.30 to 4.63 points**.

<figure class="markdown-figure">
  <a href="./assets/tmlr-generality.png" target="_blank" rel="noopener"><img src="./assets/tmlr-generality.png" width="1410" height="645" alt="Figure 4: DAGR added to six CREMA-D optimization baselines and nine URFunny methods" loading="lazy" decoding="async"></a>
  <figcaption>Figure 4. Cross-framework evaluation on two- and three-modal benchmarks. Source: p. 9.</figcaption>
</figure>

### Training-Time Modality Imbalance

The imbalance experiment reduces audio or visual availability during training and evaluates on a **fully observed test set**. Under 20% audio availability, multimodal accuracy improves by **2.2 points** and the audio-only branch by **4.1 points**. Results become mixed under extreme audio scarcity, so regularization should not be interpreted as a replacement for missing supervision.

<figure class="markdown-figure">
  <a href="./assets/tmlr-modality-imbalance.png" target="_blank" rel="noopener"><img src="./assets/tmlr-modality-imbalance.png" width="1413" height="609" alt="Figure 5: performance when audio or visual observations are masked during training, with complete test inputs" loading="lazy" decoding="async"></a>
  <figcaption>Figure 5. Training-time asymmetric modality availability, with standard deviations over three seeds. This differs from the test-time degradation experiments in the appendix. Source: p. 9.</figcaption>
</figure>

### Noisy Image-Text Correspondence

Here, training pairs are randomly mismatched while retrieval is evaluated on clean test pairs. The full CLIP + DAGR framework improves over CLIP at every reported corruption level. However, a matched comparison of exact and bounded agreement gives noise-averaged mean R@1 values of **77.87 and 77.94**. The framework's robustness gains therefore cannot be attributed to the finite radius alone.

<figure class="markdown-figure">
  <a href="./assets/tmlr-noisy-correspondence.png" target="_blank" rel="noopener"><img src="./assets/tmlr-noisy-correspondence.png" width="1413" height="684" alt="Figure 6: clean-test retrieval under increasing fractions of mismatched image-text training pairs" loading="lazy" decoding="async"></a>
  <figcaption>Figure 6. Correspondence-corruption robustness on Flickr30K and COCO, a distinct protocol from missing input modalities. Source: p. 10.</figcaption>
</figure>

## What The Controlled Experiments Show

### Exact Versus Bounded Agreement

Table 6 holds the dispersion regularizer and training setup fixed while varying agreement. Under agreement weights of **0.5, 2, and 8**, a radius of 0.5 yields mean CREMA-D accuracy gains of **0.71, 2.73, and 1.99 points** over exact alignment, respectively, across five paired seeds. The larger improvements under stronger alignment pressure support the motivation for limiting excessive attraction.

These results are configuration-dependent. Additional comparisons in Appendix Table 14 have confidence intervals that include zero; a positive radius is not established as universally superior to exact alignment.

<figure class="markdown-figure">
  <a href="./assets/tmlr-radius-controls.png" target="_blank" rel="noopener"><img src="./assets/tmlr-radius-controls.png" width="1422" height="399" alt="Table 6: radius sensitivity and five-seed controlled exact versus bounded alignment comparisons" loading="lazy" decoding="async"></a>
  <figcaption>Table 6. Agreement-radius controls, distinct from the main benchmark configurations. Source: p. 11.</figcaption>
</figure>

<figure class="markdown-figure">
  <a href="./assets/tmlr-adaptive-radius.png" target="_blank" rel="noopener"><img src="./assets/tmlr-adaptive-radius.png" width="1422" height="294" alt="Table 7: fixed and online adaptive radii versus DGL on CREMA-D and Kinetics-Sounds" loading="lazy" decoding="async"></a>
  <figcaption>Table 7. Adaptive radius estimation improves over DGL without a fixed-radius search, but trails the tuned fixed-radius setting. Source: p. 11.</figcaption>
</figure>

### Alternative Objectives And Component Ablations

The comparison includes naive alignment, VICReg-style regularization, Barlow Twins-style decorrelation, unit-sphere normalization, and a task-adapted UniAlign-style objective. DAGR has the highest multimodal accuracy on CREMA-D in this table, while **Barlow Twins-style performs best on Kinetics-Sounds**. The relative ranking depends on the dataset.

<figure class="markdown-figure">
  <a href="./assets/tmlr-objective-controls.png" target="_blank" rel="noopener"><img src="./assets/tmlr-objective-controls.png" width="1422" height="519" alt="Table 8: comparison with five alternative geometric objectives under the DGL backbone" loading="lazy" decoding="async"></a>
  <figcaption>Table 8. Objective-level controls with means and standard deviations. Source: p. 12.</figcaption>
</figure>

The component ablation separately enables diversity, agreement, and both. Their combination gives the highest multimodal accuracy on the two audio-visual datasets and the highest clean/noise-averaged Flickr30K mean R@1 in this comparison. Individual unimodal branches can favor a single term, and the combined gain over diversity alone is small on Kinetics-Sounds.

<figure class="markdown-figure">
  <a href="./assets/tmlr-component-ablation.png" target="_blank" rel="noopener"><img src="./assets/tmlr-component-ablation.png" width="1422" height="489" alt="Table 9: separate and combined diversity and agreement losses for classification and retrieval" loading="lazy" decoding="async"></a>
  <figcaption>Table 9. Component ablations. Flickr30K Noise Avg. averages 0%, 20%, 40%, and 60% correspondence corruption. Source: p. 12.</figcaption>
</figure>

## Training Cost And Deployment

The regularizer uses vectorized tensor operations and introduces **no additional trainable parameters**. Computing the auxiliary terms can increase training time: the paper reports moderate overhead on CREMA-D and CUBICC and nearly unchanged runtime on XRF55. The regularizer is disabled at inference, leaving the original model's deployment computation unchanged.

<figure class="markdown-figure">
  <a href="./assets/tmlr-runtime.png" target="_blank" rel="noopener"><img src="./assets/tmlr-runtime.png" width="1422" height="465" alt="Figure 8: baseline and DAGR training runtime on CREMA-D, XRF55, and CUBICC" loading="lazy" decoding="async"></a>
  <figcaption>Figure 8. Training-runtime comparisons using matched hardware and settings within each dataset. Batch sizes are 64 for CREMA-D/CUBICC and 128 for XRF55. Source: p. 27.</figcaption>
</figure>

## Scope And Limitations

- Evidence primarily covers **medium-scale discriminative tasks**; large-scale foundation models and generative applications remain future work.
- A better effective rank or reduced paired drift does not directly prove that all task-relevant modality-specific information has been preserved.
- The benefit of bounded agreement depends on the task, regularization strength, and radius. It is not a universal replacement for exact alignment.
- Better benchmark robustness does not establish deployment safety. Human sensing and emotion recognition still require privacy protection, informed consent, and careful treatment of surveillance risks.

## Resources

- [TMLR paper PDF](https://openreview.net/pdf?id=KTyoKXSnva)
- [OpenReview publication record](https://openreview.net/forum?id=KTyoKXSnva)
- [Earlier arXiv versions](https://arxiv.org/abs/2601.21670)
- [XRF55 dataset](https://aiotgroup.github.io/XRF55/)
- [COMPASS paper page](../compass-complete-multimodal-fusion-via-proxy-tokens-and-shared-spaces-for-ubiquitous-sensing/index.html)

## Citation

```bibtex
@article{xia2026diversity,
  title = {Diversity through Bounded Agreement: A Controlled Geometric Regularizer in Multimodal Learning},
  author = {Xia, Zixuan and Wang, Hao and Weng, Pengcheng and Qian, Yanyu and Xu, Yangxin and Dan, William and Wang, Fei},
  journal = {Transactions on Machine Learning Research},
  year = {2026},
  url = {https://openreview.net/forum?id=KTyoKXSnva}
}
```
