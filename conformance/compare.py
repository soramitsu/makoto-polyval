"""Compare POLYVAL field arithmetic and separately padded segments on each Makoto backend with RustCrypto 0.7.3."""

import argparse
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def output(*command, data=None):
    return subprocess.check_output(command, cwd=HERE, input=data).splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", default="kamotsu")
    parser.add_argument("--backend", choices=("both", "interpreter", "native"), default="both")
    args = parser.parse_args()
    expected = output("cargo", "run", "--quiet", "--locked", "--offline")
    if len(expected) != 384 or any(len(line.split()) != 32 for line in expected):
        raise ValueError("unexpected reference output dimensions")
    for backend in ("native", "interpreter"):
        if args.backend not in ("both", backend):
            continue
        if backend == "native":
            subprocess.run([args.kamotsu, "build"], cwd=HERE, check=True)
            command = [HERE / "target/debug/polyval_vectors"]
        else:
            command = [args.kamotsu, "run"]
        # Each interpreter invocation stays inside the normal instruction budget.
        actual = []
        for batch in range(24):
            actual.extend(output(*command, data=bytes([batch])))
        if actual != expected:
            raise ValueError(f"{backend} POLYVAL differs from RustCrypto")
        print(f"{backend} matched RustCrypto polyval 0.7.3 on 384 digests and 384 field doublings.", flush=True)


if __name__ == "__main__":
    main()
