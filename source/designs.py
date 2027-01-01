"""Pilih set desain lewat env DH_LOT: '1110' (lahan 11 × 10 m) atau '520' (lahan 5 × 20 m, default)."""
import os
if os.environ.get("DH_LOT", "520") == "1110":
    from designs_1110 import *   # noqa
else:
    from designs_520 import *    # noqa
