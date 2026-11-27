# Fake chdman verify failing on a corrupt file.
import sys
print('Verifying, 40.0% complete...')
print('error: SHA1 mismatch', file=sys.stderr)
sys.exit(1)
