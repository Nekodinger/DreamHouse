"""Pilih set desain lewat env DH_LOT: '520' (5 × 20 m, default), '1110' (11 × 10 m) atau '7592' (7,5 × 9,2 m)."""
import os
_L = os.environ.get("DH_LOT", "520")
if _L == "1110":
    from designs_1110 import *   # noqa
elif _L == "7592":
    from designs_7592 import *   # noqa
    from designs_1110 import finish   # noqa
else:
    from designs_520 import *    # noqa
