 ## Process this file with automake to produce Makefile.in

MAINTAINERCLEANFILES = Makefile.in

# Libs for Ngspice are irrelevant here.

LIBS =

# Verilator support: files installed to script directory and below.

initdatadir = $(pkgdatadir)/scripts
initdata_DATA = vlnggen

initdata1dir = $(pkgdatadir)/scripts/src
initdata1_DATA = verilator_shim.cpp verilator_main.cpp

initdata2dir = $(pkgdatadir)/scripts/src/ngspice
initdata2_DATA = ../../include/ngspice/cosim.h \
		 ../../include/ngspice/miftypes.h \
                 ../../include/ngspice/cmtypes.h \
		 ./coroutine.h ./coroutine_cosim.h ./coroutine_shim.h

# Icarus VPI integration is excluded from this fork (GPL-2.0-or-later).
