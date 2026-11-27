// Fake chdman verify failing on a corrupt file.
console.log('Verifying, 40.0% complete...');
console.error('error: SHA1 mismatch');
process.exit(1);
