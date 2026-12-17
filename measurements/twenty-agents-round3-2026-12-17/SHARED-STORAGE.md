# Content-addressed lossless storage

Subsequent workers use shared/runner_store.py. It is the same mathematical/native executor as runner_gzip, but identical .npy payloads share gzip blobs through hard links in round3/audio-store. Every blob is checked by SHA256 of its decompressed exact .npy bytes. Each trial still has all indexed audio/H0,H1/NNN.npy.gz paths, complete arrays, and raw sample hashes; no lossy operation or score change. The new runner hashes itself prospectively. Earlier runners remain immutable.
