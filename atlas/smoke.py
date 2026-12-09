#!/usr/bin/env python3
"""Exercise the shared API, parameter frontend, and native mixed-signal models."""
# SPDX-License-Identifier: BSD-3-Clause
# Copyright 2026 Sinan Karasu
import ctypes as C
from pathlib import Path
import sys

build = Path(sys.argv[1]).resolve()
lib = C.CDLL(str(build / 'src/.libs/libngspice.dylib'))
messages = []
@C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p)
def output(message, ident, user):
    messages.append(message.decode(errors='replace'))
    return 0
lib.ngSpice_Init(output, None, None, None, None, None, None)
lib.ngSpice_Command.argtypes = [C.c_char_p]
lib.ngSpice_Circ.argtypes = [C.POINTER(C.c_char_p)]
class Vector(C.Structure):
    _fields_ = [('name', C.c_char_p), ('type', C.c_int), ('flags', C.c_short),
                ('real', C.POINTER(C.c_double)), ('complex', C.c_void_p), ('length', C.c_int)]
lib.ngGet_Vec_Info.argtypes = [C.c_char_p]
lib.ngGet_Vec_Info.restype = C.POINTER(Vector)
def command(text):
    lib.ngSpice_Command(text.encode())
def circuit(lines):
    messages.clear()
    array = (C.c_char_p * (len(lines) + 1))(*(line.encode() for line in lines), None)
    lib.ngSpice_Circ(array)
def values(name):
    result = lib.ngGet_Vec_Info(name.encode())
    assert result, '\n'.join(messages)
    v = result.contents
    assert v.length > 0 and v.real, '\n'.join(messages)
    return list(v.real[:v.length])

circuit(['Parameterized voltage divider', '.param r=1k', 'V1 in 0 10',
         'R1 in out {r}', 'R2 out 0 {r}', '.op', '.end'])
command('op')
assert abs(values('v(out)')[-1] - 5) < 1e-9, messages
print('PASS: DC divider and .param expression (5 V)')
command('destroy all')
for family in ['analog', 'digital']:
    command(f'codemodel {build}/src/xspice/icm/{family}/{family}.cm')
circuit(['Mixed-signal inverter', 'V1 in 0 PULSE(0 1 0 1n 1n 200n 400n)',
         'R1 in 0 1k', 'A1 [in] [din] adc', '.model adc adc_bridge(in_low=0.2 in_high=0.8)',
         'A2 din dout inv', '.model inv d_inverter(rise_delay=1n fall_delay=1n)',
         'A3 [dout] [out] dac', '.model dac dac_bridge(out_low=0 out_high=1)',
         'R2 out 0 10k', '.tran 1n 1u', '.end'])
command('run')
times, inputs, outputs = values('time'), values('v(in)'), values('v(out)')
for target, expected in [(100e-9, 0), (300e-9, 1)]:
    index = min(range(len(times)), key=lambda i: abs(times[i] - target))
    assert abs(outputs[index] - expected) < 0.05, (times[index], inputs[index], outputs[index], messages)
print('PASS: transient ADC -> native digital inverter -> DAC')
