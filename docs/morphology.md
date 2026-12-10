# Galaxy type

The morphology CNN learns all ten visual classes in [Galaxy10 DECaLS](https://zenodo.org/records/10845026). The source has 17,736 telescope cutouts labeled from Galaxy Zoo volunteer classifications. The [dataset card](https://huggingface.co/datasets/matthieulel/galaxy10_decals) shows the images and class IDs.

Exact duplicate handling removed 121 rows, including all images in 60 duplicate groups where the labels conflicted. Grouping potentially overlapping sky cutouts before splitting left 12,329 training images, 2,643 validation images, and 2,643 test images. Cigar-shaped smooth galaxies are the smallest class, with 232 training images and 51 test images.

The residual CNN has 1,220,386 parameters. It learns from 96×96 images with random rotations, reflections, and small brightness changes. The loss uses mild inverse-frequency class weighting. The run uses AdamW with a one-cycle schedule and an exponential moving average of the weights. Validation macro F1 selects the checkpoint. Each prediction averages the logits from four right-angle views of the same image.

The output describes visual morphology in the selected dataset. The web app displays the three highest-scoring labels because some classes, such as tight and loose spirals, can share visible features.

## Held-out results

The training run finished 45 epochs on an Apple M5 GPU. Validation macro F1 selected epoch 38.

| Metric | Value |
|---|---:|
| Top-1 accuracy | 86.30% |
| Top-3 accuracy | 97.84% |
| Macro F1 | 83.85% |
| Balanced accuracy | 85.02% |
| Majority-class accuracy | 14.98% |

| Galaxy type | Test images | Recall |
|---|---:|---:|
| Disturbed | 157 | 46.50% |
| Merging | 276 | 91.67% |
| Round smooth | 396 | 94.95% |
| In-between smooth | 303 | 94.06% |
| Cigar-shaped smooth | 51 | 92.16% |
| Barred spiral | 304 | 86.84% |
| Unbarred tight spiral | 273 | 78.39% |
| Unbarred loose spiral | 390 | 79.49% |
| Edge-on without bulge | 213 | 92.96% |
| Edge-on with bulge | 280 | 93.21% |

[Trained checkpoint](../models/galaxy-morphology.pt) · [Full metrics and confusion matrix](../models/galaxy-morphology.metrics.json)

## Example images and survey differences

The Galaxy type examples are the lowest-index test images for the round smooth, barred spiral, and edge-on without bulge classes. The model classified the round smooth and edge-on examples correctly and mislabeled the barred spiral example as edge-on with bulge. The app shows the dataset labels on the example buttons.

The previous Merger check examples use Legacy Surveys DR10 images. The ten-class model labeled both as edge-on with bulge. Fetching the same coordinates through the DR8 rendering used by the [Galaxy10 data downloader](https://github.com/henrysky/Galaxy10/blob/master/downloader_gzdes_c_des_dr8.py) moved the late merger NGC 2623 into the three highest-scoring labels and classified NGC 1132 as in-between smooth. The held-out scores above measure Galaxy10-style images. These two external checks show that the survey cutout and rendering can affect predictions.
