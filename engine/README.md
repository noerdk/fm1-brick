# The engine and the port

- `fm1-eng/`: the engine crate (`crates/fm1-eng`), its test and diagnosis tools (`src/bin/`),
  `engine-api.patch` (makes upstream's fm1-core internals `pub` for the engine's own workspace)
  and `tools/` (`vendor.sh`, `brick-build.sh`, `asmcheck.sh`, `l1-corpus.sh`).
- `port/`: the Brick port built on the engine: `main.rs`, `Cargo.toml` and `Cargo.lock`,
  `eng-Cargo.toml` (the engine built against the port's core), `build.sh` and the linker wrappers
  `zig-link` and `zig-link-gen`. `font/` holds the font atlas (Barlow and Press Start 2P, both
  SIL OFL 1.1: `font/OFL-Barlow.txt`, `font/OFL-PressStart2P.txt`), embedded at build time.
- `core-vs-upstream-80943d6.patch`: the port's core (fm1-core, fm1-soc and fm1-isa) against
  upstream fm1-emu `80943d6`. The core's old JIT (`jit.rs`), used only with
  `FM1_ENGINE=upstream`, is the port's own.

[docs/building.md](../docs/building.md) puts these together into a build tree.

No firmware, flash saves or profiles generated from firmware runs are included.
