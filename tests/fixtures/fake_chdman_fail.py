# Fake failing chdman: error line, partial output, exit 1.
import sys
args = sys.argv[1:]
out = args[args.index('-o') + 1]
print('Compressing, 12.5% complete... (ratio=40.0%)')
print('error: broken image', file=sys.stderr)
open(out, 'w').write('x')
sys.exit(1)
