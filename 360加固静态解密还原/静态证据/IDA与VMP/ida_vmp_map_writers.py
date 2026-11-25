import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_map_writers.txt"
GLOBALS = [0x187F98]
SEEDS = [0xBF43C, 0xBF4C8, 0xBF614, 0xBF9CC, 0xBBFE8, 0x565E0, 0x57740]

ida_auto.auto_wait()
targets = set(SEEDS)
with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== XREFS TO GLOBALS ====\n")
    for g in GLOBALS:
        out.write("global 0x%X value=0x%X\n" % (g, ida_bytes.get_qword(g)))
        for xr in idautils.XrefsTo(g, 0):
            fn = ida_funcs.get_func(xr.frm)
            out.write("  from=0x%X type=%d owner=%s\n" %
                      (xr.frm, xr.type, "0x%X" % fn.start_ea if fn else "NONE"))
            if fn:
                targets.add(fn.start_ea)
    out.write("\n==== XREFS TO SEEDS ====\n")
    for s in SEEDS:
        out.write("seed 0x%X %s\n" % (s, ida_name.get_name(s)))
        for xr in idautils.XrefsTo(s, 0):
            fn = ida_funcs.get_func(xr.frm)
            out.write("  from=0x%X owner=%s\n" %
                      (xr.frm, "0x%X" % fn.start_ea if fn else "NONE"))
            if fn:
                targets.add(fn.start_ea)
    # Expand one call ring around map-management functions.
    for ea in list(targets):
        fn = ida_funcs.get_func(ea)
        if fn:
            for item in idautils.FuncItems(fn.start_ea):
                for xr in idautils.XrefsFrom(item, 0):
                    callee = ida_funcs.get_func(xr.to)
                    if callee and 0xB0000 <= callee.start_ea <= 0xC1000:
                        targets.add(callee.start_ea)
    for ea in sorted(targets):
        fn = ida_funcs.get_func(ea)
        if not fn:
            ida_funcs.add_func(ea)
            ida_auto.auto_wait()
            fn = ida_funcs.get_func(ea)
        if not fn:
            continue
        out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" %
                  (ea, ida_name.get_name(ea), fn.start_ea, fn.end_ea))
        try:
            cf = ida_hexrays.decompile(fn.start_ea)
            out.write("PSEUDOCODE:\n%s\n" % (cf if cf else "<none>"))
        except Exception as exc:
            out.write("decompile failed: %r\n" % (exc,))
        out.write("DISASM:\n")
        for item in idautils.FuncItems(fn.start_ea):
            out.write("0x%X: %s\n" % (item, ida_lines.tag_remove(idc.generate_disasm_line(item, 0) or "")))
idc.qexit(0)
