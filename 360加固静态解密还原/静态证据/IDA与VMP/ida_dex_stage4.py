import os
import ida_auto
import ida_funcs
import ida_hexrays
import ida_name
import idaapi
import idautils
import idc

OUT = os.path.join(os.path.dirname(idc.get_input_file_path()), "ida_dex_stage4_report.txt")
SEEDS = [0x446E8, 0xBFE9C, 0xBFEA0, 0xBFEA4, 0xBFFB0, 0xBFFB4, 0xBFFB8,
         0xAC1CC, 0xAC1D0, 0xAC08C, 0xAC100, 0xBFE8C, 0xAC068]

def dec(ea):
    try:
        c = ida_hexrays.decompile(ea)
        return str(c) if c else "<no pseudocode>"
    except Exception as exc:
        return "<decompile failed: %s>" % exc

ida_auto.auto_wait()
# 异常信息被抽离后 IDA 将两个正常函数误合并；按 AArch64 prologue/epilogue 切开。
ida_funcs.set_func_end(0x44480, 0x446E4)
ida_funcs.add_func(0x446E8, 0x44AC0)
ida_auto.auto_wait()

targets = set()
frontier = set(SEEDS)
for depth in range(3):
    next_frontier = set()
    for ea in frontier:
        f = ida_funcs.get_func(ea)
        if not f:
            ida_funcs.add_func(ea)
            f = ida_funcs.get_func(ea)
        if not f:
            continue
        targets.add(f.start_ea)
        for item in idautils.FuncItems(f.start_ea):
            for xr in idautils.XrefsFrom(item, 0):
                cf = ida_funcs.get_func(xr.to)
                if cf and cf.start_ea < 0x175D40 and cf.start_ea not in targets:
                    next_frontier.add(cf.start_ea)
    frontier = next_frontier

with open(OUT, "w", encoding="utf-8") as out:
    out.write("input=%s imagebase=0x%X\n" % (idc.get_input_file_path(), idaapi.get_imagebase()))
    for ea in sorted(targets):
        f = ida_funcs.get_func(ea)
        out.write("\n\n================ 0x%X %s [0x%X,0x%X) ================\n" %
                  (ea, ida_name.get_name(ea), f.start_ea, f.end_ea))
        out.write("CALLEES:\n")
        seen = set()
        for item in idautils.FuncItems(ea):
            for xr in idautils.XrefsFrom(item, 0):
                cf = ida_funcs.get_func(xr.to)
                if cf and cf.start_ea != ea and cf.start_ea not in seen:
                    seen.add(cf.start_ea)
                    out.write("  0x%X -> 0x%X %s\n" % (item, cf.start_ea, ida_name.get_name(cf.start_ea)))
        out.write("PSEUDOCODE:\n%s\n" % dec(ea))

print("IDA_DEX_STAGE4_REPORT=" + OUT)
idc.qexit(0)
