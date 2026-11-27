# Fake chdman for tests: prints chdman-style progress lines, writes a non-empty -o file.
import sys
args = sys.argv[1:]
out = args[args.index('-o') + 1]
print('Compressing, 12.5% complete... (ratio=40.0%)')
print('Compressing, 87% complete...')
open(out, 'w').write('chd')
print('Compression complete ...')
