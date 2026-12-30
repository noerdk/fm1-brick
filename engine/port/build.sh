#!/bin/sh
# build.sh [extra rustflags] [target dir]: the port for the Brick (aarch64 Linux, glibc 2.34, PIE)
cd "$(dirname "$0")"
# (Debian's arm64 SDL library in ../sdl-arm64, for link metadata only: docs/building.md)
lib=$(cd ../sdl-arm64/usr/lib/aarch64-linux-gnu && pwd)
# (Cargo's registry path is rewritten so that no home folder ends up in the binary)
reg="${CARGO_HOME:-$HOME/.cargo}/registry/src"
RUSTC=$(rustup which --toolchain stable rustc) CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER="$PWD/${ZL:-zig-link}" \
  RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Lnative=$lib --remap-path-prefix=$reg=/cargo/registry/src $1" \
  rustup run stable cargo build --locked --offline --release --target aarch64-unknown-linux-gnu --target-dir "${2:-target}"
