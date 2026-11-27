# Fake slow chdman: writes the output then hangs; the cancel path must kill it and clean up.
import sys, time
args = sys.argv[1:]
out = args[args.index('-o') + 1]
open(out, 'w').write('x')
time.sleep(30)
