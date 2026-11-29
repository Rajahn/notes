from irep2 import *
import sys
ps=tuple(int(t) for t in sys.argv[1].split(','))
print(full(ps,'S',pool,verbose=True))
