#!/bin/sh
# SPDX-License-Identifier: BSD-3-Clause
# Copyright 2026 Sinan Karasu
# Compile model manifests with cmpp, then link each model family.
set -eu
source_dir=$(cd "$1" && pwd)
build_root=$(cd "$2" && pwd)
if [ "$source_dir" = "$PWD" ]; then
    echo 'Use an out-of-tree build.' >&2
    exit 1
fi
source_root=$(cd "$source_dir/../../.." && pwd)
compiler=${CC:-cc}
processor=${CMPP:-../cmpp/cmpp}
if [ ! -x "$processor" ]; then processor=../cmpp/cmpp; fi
mkdir -p atlas-common
for common in dstring msline_common tline_common; do
    case "$common" in
        dstring) input="$source_root/src/misc/dstring.c" ;;
        *) input="$source_dir/../tlines/$common.c" ;;
    esac
    $compiler ${CFLAGS:-} -I"$source_root/src/include" -I"$build_root/src/include" -I"$source_dir/../tlines" -c "$input" -o "atlas-common/$common.o"
done
for family in analog digital spice2poly xtradev xtraevt tlines; do
    mkdir -p "$family"
    # cmpp -p returns the number of paths; 255 denotes an error.
    models=$("$processor" -p "$source_dir/$family/modpath.lst") || { status=$?; [ "$status" -ne 255 ] || exit 1; }
    nodes=$("$processor" -p "$source_dir/$family/udnpath.lst") || { status=$?; [ "$status" -ne 255 ] || exit 1; }
    CMPP_IDIR="$source_dir/$family" CMPP_ODIR="$family" "$processor" -lst
    objects='atlas-common/dstring.o atlas-common/msline_common.o atlas-common/tline_common.o'
    for model in $models; do
        mkdir -p "$family/$model"
        CMPP_IDIR="$source_dir/$family/$model" CMPP_ODIR="$family/$model" "$processor" -ifs
        CMPP_IDIR="$source_dir/$family/$model" CMPP_ODIR="$family/$model" "$processor" -mod
        for generated in cfunc ifspec; do
            object="$family/$model/$generated.o"
            $compiler ${CFLAGS:-} -I"$source_root/src/include" -I"$build_root/src/include" -I"$family" -I"$source_dir/$family" -I"$source_dir/$family/$model" -I"$source_dir/../tlines" -c "$family/$model/$generated.c" -o "$object"
            objects="$objects $object"
        done
    done
    for node in $nodes; do
        mkdir -p "$family/$node"
        object="$family/$node/udnfunc.o"
        $compiler ${CFLAGS:-} -I"$source_root/src/include" -I"$build_root/src/include" -I"$family" -I"$source_dir/$family" -I"$source_dir/$family/$node" -c "$source_dir/$family/$node/udnfunc.c" -o "$object"
        objects="$objects $object"
    done
    $compiler ${CFLAGS:-} -I"$source_root/src/include" -I"$build_root/src/include" -I"$family" -c "$source_dir/dlmain.c" -o "$family/dlmain.o"
    $compiler ${CFLAGS:-} ${CM_LDFLAGS:--shared} $objects "$family/dlmain.o" -lm -o "$family/$family.cm"
done
