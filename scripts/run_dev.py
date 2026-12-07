"""Development slice (seeds 0 to 2), run before the seal: the baseline check and the discriminating-power check."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from runner import PKG, run  # noqa: E402

if __name__ == "__main__":
    run(PKG, "dev", [0, 1, 2], require_seal=False)
