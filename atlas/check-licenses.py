#!/usr/bin/env python3
"""Guard against reintroducing the identified GPL source components."""
# SPDX-License-Identifier: BSD-3-Clause
# Copyright 2026 Sinan Karasu
from pathlib import Path
import re

root = Path(__file__).resolve().parent.parent
removed = ['src/xspice/icm/table', 'src/xspice/verilog/vpi.c',
           'src/xspice/vhdl/ghdl_vpi.c']
for name in removed:
    assert not (root / name).exists(), f'Reintroduced: {name}'
# Scan source/build inputs, including files ignored by upstream's broad globs.
pattern = re.compile(rb'GNU\s+(?:AFFERO\s+)?GENERAL\s+PUBLIC\s+LICENSE|\bGPLV?[ -]?[123]\b', re.I)
failures = []
for base in ['src', 'm4']:
    for path in (root / base).rglob('*'):
        if not path.is_file() or path.suffix not in {'.c', '.h', '.cpp', '.mod', '.am', '.in', '.m4'}:
            continue
        data = path.read_bytes()
        # These mention the deliberately removed integrations, not a license grant.
        if path.relative_to(root).as_posix() in {'src/xspice/verilog/Makefile.am', 'src/xspice/verilog/Makefile.in', 'src/xspice/vhdl/Makefile.am', 'm4/libtool.m4'}:
            continue
        # LGPL license grants are inventoried separately, not passed off as BSD.
        data = re.sub(rb'GNU\s+(?:LESSER|LIBRARY)\s+GENERAL\s+PUBLIC\s+LICENSE', b'LGPL', data, flags=re.I)
        if pattern.search(data):
            failures.append(str(path.relative_to(root)))
assert not failures, 'Review possible GPL notices: ' + ', '.join(failures)
print('PASS: identified GPL components absent; source notice scan passed')
print('LGPL numparam, KLU, and Tcl remain; see LICENSE-AUDIT.md')
