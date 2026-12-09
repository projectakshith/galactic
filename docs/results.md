# Galaxy Collision Lab results

The 434,073-parameter CNN was trained from random initialization for 35 epochs on an Apple M5 GPU. Validation average precision selected epoch 35 (99.58%). The prediction threshold was selected on validation data before the test was scored.

| Held-out metric | Value |
|---|---:|
| Accuracy | 97.78% (660 of 675) |
| Accuracy, 95% Wilson interval | 96.37–98.65% |
| Balanced accuracy | 97.90% |
| Majority-class accuracy | 58.81% |
| ROC AUC | 0.9979 |
| Average precision | 0.9971 |
| Merger precision | 96.14% |
| Merger recall | 98.56% (274 of 278) |

| Actual label | Predicted round smooth | Predicted merging |
|---|---:|---:|
| Round smooth | 386 | 11 |
| Merging | 4 | 274 |

The split kept 4,496 images after excluding two identical cutouts with conflicting labels. The 3,146 training images included 1,295 mergers and 1,851 round smooth galaxies. Validation and test each contained 675 images. Sky-coordinate groups were disjoint across all three splits.

Final inference averages four right-angle views of each image. In the single-view stress test, rotating inputs by 45°, 90°, 135°, or 180° changed 0.89–1.48% of predictions relative to the original orientation. These results apply to the two curated Galaxy10 DECaLS classes.

[Checkpoint](../models/galaxy-cnn.pt) · [Machine-readable metrics](../models/galaxy-cnn.metrics.json) · [Experiment design](research.md)
