# Contributing

Thanks for helping. Bug reports, firmware test results, documentation fixes and pull requests are
all welcome.

## The one rule: no firmware

FM-1 firmwares belong to their makers. Never attach a firmware package (`.fwsc`), a flash save,
a dump, a screen capture of a firmware or a profile trained on one to an issue or a pull
request. Name the firmware and its version instead (or its hub id), and say where you got it.
The same goes for anything that describes a firmware's code: report what you see and hear, not
what the firmware does inside.

## Reporting a bug

Open an issue with the **Bug report** form. The most useful things to include are:

- the device (Brick or Brick Pro), the KNULLI version, and the port's version;
- the firmware and its version;
- what you did, what happened, and what you expected;
- the log: `ports/fm1/fm1.log` (the last five runs are kept as `fm1.log.1` to `fm1.log.4`). The
  log contains no firmware data. Look it over before you post it, all the same.

For speed problems, the `Performance:` lines in the log ("x real time", "missed guest refills")
say most of it.

## Reporting a firmware's result

Ran a firmware that is not in the README's table? Open an issue with the **Firmware report**
form: name, version, whether it runs at real time (the `Performance:` lines), and anything that
looks or sounds wrong.

## Pull requests

1. Open an issue first for anything larger than a fix, so that we can agree on the approach.
2. Build and test as described in [docs/building.md](docs/building.md) and
   [docs/testing.md](docs/testing.md). The port builds on a Mac for testing, and
   `FM1_TEST_SCRIPT` drives it from a script.
3. Changes to the engine must keep it exact: run the lockstep checks in `engine/fm1-eng`, and
   compare against upstream fm1-emu where the docs say so.
4. Keep commits focused, and say in the description what you measured and on what.
5. Update the documentation that your change affects (`port/CONTROLS.md` for controls, 
   `docs/configuration.md` for switches, `CHANGELOG.md` under "Unreleased").

By contributing, you agree that your contribution is licensed under the MIT licence of this
repository.

## Code of conduct

This project follows the [code of conduct](CODE_OF_CONDUCT.md). Be kind.
