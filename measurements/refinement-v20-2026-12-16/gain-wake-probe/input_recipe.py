"""Literal prefix replacement. No numeric import or data read at module import."""
from pathlib import Path
import hashlib
import common as c


def construct(original, prefix):
    import numpy as np
    assert original.dtype == np.float32 and original.shape == (c.OLD_FRAMES, 2)
    assert np.isfinite(original).all() and np.all(original[:c.OLD_PREFIX].view(np.uint32) == 0)
    assert prefix in c.PREFIXES
    return np.concatenate((np.zeros((prefix, 2), np.float32), original[c.OLD_PREFIX:]), axis=0)


def run():
    c.authorize("inputs"); authorization = c.snapshot("inputs")
    import numpy as np
    from scipy.io import wavfile
    original_path = c.original_input()
    assert c.sha(original_path) == c.references()["input_file"]["sha256"]
    rate, original = wavfile.read(original_path)
    assert rate == c.RATE and original.dtype == np.float32 and original.shape == (c.OLD_FRAMES, 2)
    assert np.isfinite(original).all() and np.all(original[:c.OLD_PREFIX].view(np.uint32) == 0)
    root = c.OUT / "inputs"; root.mkdir(exist_ok=False)
    files, rows = {}, []
    suffix_sha = hashlib.sha256(original[c.OLD_PREFIX:].tobytes()).hexdigest()
    for prefix in c.PREFIXES:
        destination = c.input_path(prefix); destination.parent.mkdir(exist_ok=False)
        values = construct(original, prefix)
        if prefix == c.OLD_PREFIX:
            # Exact container copy as well as exact PCM; retain the original control.
            with destination.open("xb") as stream: stream.write(original_path.read_bytes())
            assert c.sha(destination) == c.sha(original_path)
        else:
            assert not destination.exists()
            wavfile.write(destination, c.RATE, values)
        observed_rate, observed = wavfile.read(destination)
        assert observed_rate == c.RATE and observed.dtype == np.float32 and observed.shape == (c.frames(prefix), 2)
        assert observed.tobytes() == values.tobytes()
        assert np.all(observed[:prefix].view(np.uint32) == 0)
        assert observed[prefix:].tobytes() == original[c.OLD_PREFIX:].tobytes()
        assert {p.name for p in destination.parent.iterdir()} == {"probe.wav"}
        files[str(destination)] = c.sha(destination)
        rows.append({"prefix_frames": prefix, "path": str(destination), "sha256": c.sha(destination),
                     "frames": c.frames(prefix), "suffix_raw_sha256": suffix_sha,
                     "positivezero_prefix_and_literal_suffix_verified": True})
    metadata = c.OUT / "INPUT-BYTES-LOCK.json"
    c.dump(metadata, {"rows": rows, "original_input_path": str(original_path),
                     "original_input_sha256": c.sha(original_path), "suffix_raw_sha256": suffix_sha,
                     "no_new_signal_or_pilot": True, "original_control_complete_bytes_exact": True})
    files[str(metadata)] = c.sha(metadata)
    c.write_receipt("inputs", authorization, True, files, input_count=8,
                    input_inventory=c.inventory(root),
                    original_control_complete_bytes_exact=True)
