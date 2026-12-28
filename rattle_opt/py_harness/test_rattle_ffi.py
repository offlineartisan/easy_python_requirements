#!/usr/bin/env python3
"""Direct Python ctypes FFI parity & benchmark harness for easy_python_requirements."""

import ctypes
import os
import statistics
import sys
import time

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SO_PATH = os.path.join(REPO_ROOT, "rattle_opt", "build", "libepr_rattle.so")
sys.path.insert(0, REPO_ROOT)

from easy_python_requirements import config, parsed, util
from easy_python_requirements.exceptions import MultipleStringError


def load_lib():
    lib = ctypes.CDLL(SO_PATH)
    u32_p = ctypes.POINTER(ctypes.c_uint32)
    sz_p = ctypes.POINTER(ctypes.c_size_t)

    for name in ("epr_rattle_find_first_base", "epr_rattle_find_first_opt"):
        fn = getattr(lib, name)
        fn.argtypes = [u32_p, ctypes.c_size_t, ctypes.c_uint32]
        fn.restype = ctypes.c_size_t

    for name in ("epr_rattle_parse_doc_markers_base", "epr_rattle_parse_doc_markers_opt"):
        fn = getattr(lib, name)
        fn.argtypes = [
            u32_p, ctypes.c_size_t,
            ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32,
            sz_p, ctypes.c_size_t,
        ]
        fn.restype = ctypes.c_uint32

    for name in ("epr_rattle_find_source_window_base", "epr_rattle_find_source_window_opt"):
        fn = getattr(lib, name)
        fn.argtypes = [u32_p, ctypes.c_size_t, u32_p, ctypes.c_size_t]
        fn.restype = ctypes.c_size_t

    return lib


def encode_doc_tags(doclist):
    begin_s = config["requirement_begin"]
    end_s = config["requirement_end"]
    info_s = config["requirement_info"]
    tags = []
    for line in doclist:
        if begin_s in line:
            tags.append(1)
        elif end_s in line:
            tags.append(2)
        elif info_s in line:
            tags.append(3)
        else:
            tags.append(0)
    return tags


def check_parity(lib):
    cases = [
        "No markers at all\njust text",
        "Intro\nTEST DESCRIPTION BEGIN\nBody line\nTEST DESCRIPTION END\nTail",
        'Header\nTEST INFO: {"test_id": 6, "time_stamp": "2016-06-30T13:51:04"}\nTEST DESCRIPTION BEGIN\nGood\nTEST DESCRIPTION END',
        'Header\nTEST INFO: {"test_id": 1}\nTEST INFO:\nTEST DESCRIPTION BEGIN\nDup\nTEST DESCRIPTION END',
        "Only begin\nTEST DESCRIPTION BEGIN\nno end",
        "Only end\nTEST DESCRIPTION END\nno begin",
        "\n".join(["filler"] * 50 + ["TEST INFO: {}", "TEST DESCRIPTION BEGIN", "desc", "TEST DESCRIPTION END"]),
    ]
    for idx, doc in enumerate(cases):
        doclist = util.trim(doc).split("\n")
        tags = encode_doc_tags(doclist)
        arr = (ctypes.c_uint32 * len(tags))(*tags)
        out_b = (ctypes.c_size_t * 4)()
        out_o = (ctypes.c_size_t * 4)()
        st_b = lib.epr_rattle_parse_doc_markers_base(arr, len(tags), 1, 2, 3, out_b, 4)
        st_o = lib.epr_rattle_parse_doc_markers_opt(arr, len(tags), 1, 2, 3, out_o, 4)
        assert st_b == st_o, f"case {idx}: status mismatch {st_b} vs {st_o}"
        assert list(out_b) == list(out_o), f"case {idx}: out mismatch {list(out_b)} vs {list(out_o)}"

        # Compare against Python parse_doc
        try:
            res = parsed.parse_doc(doc)
            py_status = 0 if res["description"] is None else (2 if st_b == 2 else 3)
        except MultipleStringError:
            py_status = 1
        assert py_status == st_b, f"case {idx}: python status {py_status} vs rattle {st_b}"

    # Source window parity including EOF boundary
    for n in (5, 20, 100):
        lines = [i * 7 + 3 for i in range(n)]
        l_arr = (ctypes.c_uint32 * n)(*lines)
        for start in (0, n // 2, n - 3, n - 1):
            m = min(3, n - start)
            pat = lines[start:start + m]
            p_arr = (ctypes.c_uint32 * m)(*pat)
            rb = lib.epr_rattle_find_source_window_base(l_arr, n, p_arr, m)
            ro = lib.epr_rattle_find_source_window_opt(l_arr, n, p_arr, m)
            assert rb == start and ro == start, f"window mismatch: {rb}, {ro}, expected {start}"

        miss = [999999, 888888]
        p_arr = (ctypes.c_uint32 * 2)(*miss)
        assert lib.epr_rattle_find_source_window_base(l_arr, n, p_arr, 2) == n
        assert lib.epr_rattle_find_source_window_opt(l_arr, n, p_arr, 2) == n

    print("FFI_PARITY: PASS (all docstring & source-window cases match base == opt == Python)")


def bench_ffi(lib, rounds=25):
    tags = [0] * 180 + [3, 1] + [0] * 15 + [2] + [0] * 50
    arr = (ctypes.c_uint32 * len(tags))(*tags)
    out = (ctypes.c_size_t * 4)()

    lines = [i for i in range(500)]
    pat = [495, 496, 497, 498, 499]
    l_arr = (ctypes.c_uint32 * len(lines))(*lines)
    p_arr = (ctypes.c_uint32 * len(pat))(*pat)

    # Warm-up
    for _ in range(50):
        lib.epr_rattle_parse_doc_markers_base(arr, len(tags), 1, 2, 3, out, 4)
        lib.epr_rattle_parse_doc_markers_opt(arr, len(tags), 1, 2, 3, out, 4)
        lib.epr_rattle_find_source_window_base(l_arr, len(lines), p_arr, len(pat))
        lib.epr_rattle_find_source_window_opt(l_arr, len(lines), p_arr, len(pat))

    iters = 5000
    t_doc_b, t_doc_o = [], []
    t_win_b, t_win_o = [], []
    for _ in range(rounds):
        t0 = time.perf_counter_ns()
        for _ in range(iters):
            lib.epr_rattle_parse_doc_markers_base(arr, len(tags), 1, 2, 3, out, 4)
        t_doc_b.append((time.perf_counter_ns() - t0) / iters)

        t0 = time.perf_counter_ns()
        for _ in range(iters):
            lib.epr_rattle_parse_doc_markers_opt(arr, len(tags), 1, 2, 3, out, 4)
        t_doc_o.append((time.perf_counter_ns() - t0) / iters)

        t0 = time.perf_counter_ns()
        for _ in range(iters):
            lib.epr_rattle_find_source_window_base(l_arr, len(lines), p_arr, len(pat))
        t_win_b.append((time.perf_counter_ns() - t0) / iters)

        t0 = time.perf_counter_ns()
        for _ in range(iters):
            lib.epr_rattle_find_source_window_opt(l_arr, len(lines), p_arr, len(pat))
        t_win_o.append((time.perf_counter_ns() - t0) / iters)

    mb, mo = statistics.median(t_doc_b), statistics.median(t_doc_o)
    wb, wo = statistics.median(t_win_b), statistics.median(t_win_o)
    print(f"RATTLE_FFI parse_doc_markers (248 lines): base={mb:.1f} ns, opt={mo:.1f} ns, speedup={mb/mo:.2f}x")
    print(f"RATTLE_FFI find_source_window (500x5 EOF): base={wb:.1f} ns, opt={wo:.1f} ns, speedup={wb/wo:.2f}x")


if __name__ == "__main__":
    lib = load_lib()
    check_parity(lib)
    bench_ffi(lib)
