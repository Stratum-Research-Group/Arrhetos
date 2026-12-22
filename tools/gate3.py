"""Gate three: c2 and mu from the tuple alone, checked against the published 5.513891."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arrhetos.analytic import RVTuple
from arrhetos.measure import measure

t = RVTuple(16, 17, 19, 15, 12, 11, 9, 13)
m = measure(t)
print("tuple      ", t.as_tuple())
print("primed     ", t.primed())
print("M,N,Q      ", m["MNQ"], " (paper 19, 18, 17)")
print("c0         %.8f   (paper 47.15472079)" % m["c0"])
print("c1         %.8f   (paper 48.46940964)" % m["c1"])
print("int OmegaE %.8f   (paper 18.04470204)" % m["int_OmegaE"])
print("int OmegaE'%.8f   (paper  6.14298325)" % m["int_OmegaE2"])
print("c2         %.8f   (paper 29.81231469)" % m["c2"])
print("c0 - c2    %.8f" % m["gap"])
print("mu         %.8f   (paper  5.513891)" % m["mu"])
print("intervals  ", m["n_intervals"], "(paper 5, 17)")
