# Dataset and experiment design

[Galaxy10 DECaLS](https://zenodo.org/records/10845026) contains real telescope cutouts labeled through Galaxy Zoo volunteer votes. We use the 2,645 round smooth galaxies as class 0 and the 1,853 merging galaxies as class 1. The task measures agreement with these two curated visual categories. Performance applies to this dataset and class pair.

Use a fixed, approximately 70/15/15 stratified group split. Keep nearby targets together using their sky coordinates and the diagonal of the widest image cutout. This keeps potentially overlapping cutouts out of different splits. Remove exact duplicates at original image resolution before splitting and exclude all copies of an image if its labels disagree. Augment training images only. Select checkpoints by validation average precision, select a classification threshold using validation balanced accuracy, and evaluate the final model once on the held-out test split. Report accuracy, balanced accuracy, average precision, ROC AUC, class-wise precision and recall, and confusion counts. Compare with the majority-class baseline.

Galaxy orientation is arbitrary. Train with rotations and flips, then average the same model's logits over four right-angle views at inference. Evaluate the unaveraged prediction on held-out images at several orientations to show how sensitive the model is to rotation. Use a compact residual CNN with randomly initialized weights so the experiment can run in Colab. The published 10-class scores use a different task and split.

## Sources

- [Galaxy10 DECaLS data and label counts](https://astronn.readthedocs.io/en/stable/galaxy10.html)
- [Galaxy morphology with rotation-invariant CNNs](https://doi.org/10.1093/MNRAS/STV632)
- [Rotation robustness on Galaxy10 DECaLS](https://arxiv.org/abs/2311.01500)
