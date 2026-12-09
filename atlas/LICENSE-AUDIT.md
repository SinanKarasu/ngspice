# Atlas ngspice fork: license audit

Baseline: SourceForge master / imr/ngspice commit
`a80f6e3e9` (the two remotes matched when checked on 2026-12-08).
GitHub fork: https://github.com/SinanKarasu/ngspice

This is a source and build audit, not a claim that the entire repository is
BSD-only. Original notices and upstream history are retained.

## GPL removals

- `src/xspice/icm/table`: GPL-2.0-or-later table2D/table3D models and
  associated interpolation implementation. No table.cm is built or loaded.
- `src/xspice/verilog/vpi.c`: GPL-2.0-or-later Icarus VPI integration.
  Its shared-library targets and installation rules are removed.
- `src/xspice/vhdl/ghdl_vpi.c`: GPL-2.0-or-later GHDL VPI integration.
  GHDL helper installation is removed.
- `src/xspice/icm/GNUmakefile.in`: upstream's GPL-2.0-or-later model-build
  orchestration is replaced by a new BSD-3-Clause make entry point and shell
  builder. This fork requires out-of-tree builds.
- Corresponding Windows table projects and Icarus build/install steps are removed.
  Windows builds have not been validated.

Built-in XSPICE digital gates and analog/digital bridges remain. Verilator
helper sources remain; their external toolchain and generated models require
separate review if used. Removing Icarus/GHDL does not remove native digital
simulation.

## LGPL remains: policy decision pending

- Tcl interface: `src/tclspice.c` (LGPLv2 per its header).
- Parameter expression processing: `src/frontend/numparam`, including
  `mystring.c`, `spicenum.c`, `xpressn.c` (LGPLv2-or-later).
- KLU directory, notably COLAMD (LGPL; see individual notices).

The audited build disables Tcl and KLU, but **numparam is still linked**.
It is therefore not a GPL/LGPL-free binary. Removing numparam requires a
replacement or an explicitly reduced netlist language; deleting it alone
would break the frontend. No LGPL code has been relabeled.

## Other retained terms and dependencies

- Core: upstream Modified BSD, plus public-domain XSPICE and Sparse's MIT-style
  terms. See COPYING and individual headers.
- OSDI and cppduals: MPL-2.0. MPL is not removed by a GPL-only cleanup.
- Documentation/license inventory: CC-BY-SA where upstream specifies it.
- Autotools and parser-generation build support may have GPL notices and
  output exceptions. These build tools are not simulator runtime dependencies;
  this fork does not claim to remove every GPL string from the source tree.
- GNU Readline and FFTW are excluded explicitly from the build below.
- External device-model libraries are not covered by this audit.

## Reproduce the macOS shared-library build

Requires Autoconf, Automake, GNU Libtool (`glibtoolize` on macOS), Flex,
and modern Bison. Apple-provided Bison 2.3 is too old.

```sh
./autogen.sh
mkdir -p /tmp/ngspice-atlas-build
cd /tmp/ngspice-atlas-build
BISON=/opt/homebrew/opt/bison/bin/bison \
YACC='/opt/homebrew/opt/bison/bin/bison -y' \
/Volumes/GitHubDeveloper/ProjectsGitHub/ngspice/configure \
  --with-ngshared --enable-xspice --disable-klu --disable-openmp \
  --without-readline --without-fftw3 --without-x \
  --prefix=/tmp/ngspice-atlas-install
make -j8 BISON=/opt/homebrew/opt/bison/bin/bison
make install
```

History still contains upstream removed files, as expected for a normal fork.

## Validation on macOS / Apple Silicon

- Shared library and six retained code-model families compiled successfully.
- `python3 atlas/check-licenses.py`: identified GPL components absent;
  notice scan passed, with explicit LGPL inventory.
- `python3 atlas/smoke.py /tmp/ngspice-atlas-build`: parameterized DC divider
  returned 5 V; transient ADC / native digital inverter / DAC produced expected
  complementary output levels.
- `otool -L`: shared library linked only macOS libSystem and libc++ (in addition
  to its own install name). This does not exclude statically linked LGPL code.
- Full upstream regression suite and Windows builds have not been run.

A missing `<stdlib.h>` include in the upstream SEE generator model was added
so that the retained model compiles with modern Clang.
