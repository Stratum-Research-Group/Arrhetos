"""Re-derive the group facts from the generators: |Phi| = 1920, 120 cosets,
level distribution 1,12,32,30,32,12,1, |Theta| = 16."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arrhetos import group

nG, q, levels = group.level_table()
assert nG == 1920, nG
assert len(q) == 120, len(q)
assert levels == {0: 1, 2: 12, 3: 32, 4: 30, 5: 32, 6: 12, 8: 1}, levels
assert len(group.closure(group.THETA_GENS)) == 16
print("|Phi| = %d, %d quotients, levels %s, |Theta| = 16" % (nG, len(q), dict(sorted(levels.items()))))
