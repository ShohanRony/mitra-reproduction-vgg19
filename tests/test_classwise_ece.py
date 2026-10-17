import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.classwise_ece import classwise_ece


class ClasswiseEceTest(unittest.TestCase):
    def test_perfectly_calibrated_synthetic_example_is_near_zero(self):
        # 10 classes, 1000 examples; for each class k, exactly P(predicted==k)=confidence
        # of the mass predicted class k is actually class k (equal-mass calibrated by
        # construction) -> each one-vs-rest curve should be near-perfectly calibrated.
        rng = np.random.default_rng(0)
        n, k = 2000, 10
        labels = rng.integers(0, k, size=n)
        probs = np.full((n, k), (1 - 0.9) / (k - 1))
        probs[np.arange(n), labels] = 0.9
        result = classwise_ece(probs, labels, n_classes=k)
        self.assertLess(result["classwise_ece_mean"], 0.02)

    def test_confidently_wrong_every_class_gives_large_ece(self):
        n, k = 200, 10
        labels = np.zeros(n, dtype=int)
        probs = np.zeros((n, k))
        probs[:, 1] = 1.0  # always confidently predicts class 1, true label always 0
        result = classwise_ece(probs, labels, n_classes=k)
        self.assertGreater(result["classwise_ece_mean"], 0.1)


if __name__ == "__main__":
    unittest.main()
