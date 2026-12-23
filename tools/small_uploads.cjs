// Loaded before wrangler by tools/deploy.sh: requests of 8 MiB, two at a time, instead of three of 40 MiB, which break off on a slow line. Changes nothing on disk.
const fs = require('fs'), read = fs.readFileSync;
fs.readFileSync = function (p, ...a) {
  const r = read.call(this, p, ...a);
  if (typeof r !== 'string' || !/wrangler-dist[\\/]cli\.js$/.test(String(p))) return r;
  return r.replace(/var MAX_BUCKET_SIZE = 40 \* 1024 \* 1024;/, 'var MAX_BUCKET_SIZE = 8 * 1024 * 1024;').replace(/var BULK_UPLOAD_CONCURRENCY = 3;/, 'var BULK_UPLOAD_CONCURRENCY = 2;').replace(/var MAX_UPLOAD_ATTEMPTS = 5;/, 'var MAX_UPLOAD_ATTEMPTS = 12;');
};
