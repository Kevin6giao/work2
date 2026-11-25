import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_mark_native.txt"
ROW = 0x17D080
TARGET = 0x9DEA4
EXTRA = (0x9DD80, 0x9E284, 0x9E290, 0x9E2C8, 0x9E2E8, 0x9E3C0, 0xA717C,
         0x11377C, 0x115484, 0x1267E8)
EXTRA = EXTRA + (0x11567C, 0x126E98)

def cstr(ea):
    raw = idc.get_strlit_contents(ea, -1, idc.STRTYPE_C)
    return raw.decode("utf-8", "replace") if raw else None

def dump_func(out, ea):
    fn = ida_funcs.get_func(ea)
    if not fn:
        ida_funcs.add_func(ea)
        ida_auto.auto_wait()
        fn = ida_funcs.get_func(ea)
    if not fn:
        out.write("no function at 0x%X\n" % ea)
        return
    out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" %
              (fn.start_ea, ida_name.get_name(fn.start_ea), fn.start_ea, fn.end_ea))
    out.write("XREFS TO:\n")
    for xr in idautils.XrefsTo(fn.start_ea, 0):
        owner = ida_funcs.get_func(xr.frm)
        out.write("  0x%X owner=%s\n" %
                  (xr.frm, "0x%X" % owner.start_ea if owner else "NONE"))
    try:
        cf = ida_hexrays.decompile(fn.start_ea)
        out.write("PSEUDOCODE:\n%s\n" % (cf if cf else "<none>"))
    except Exception as exc:
        out.write("decompile failed: %r\n" % (exc,))
    out.write("DISASM:\n")
    for item in idautils.FuncItems(fn.start_ea):
        out.write("0x%X: %s\n" %
                  (item, ida_lines.tag_remove(idc.generate_disasm_line(item, 0) or "")))

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as out:
    np = ida_bytes.get_qword(ROW)
    sp = ida_bytes.get_qword(ROW + 8)
    fp = ida_bytes.get_qword(ROW + 16)
    out.write("JNI row 0x%X: name=0x%X %r sig=0x%X %r fn=0x%X %s\n" %
              (ROW, np, cstr(np), sp, cstr(sp), fp, ida_name.get_name(fp)))

    # Dump the exact native and direct callers/callees one ring deep.
    funcs = {TARGET, *EXTRA}
    for xr in idautils.XrefsTo(TARGET, 0):
        f = ida_funcs.get_func(xr.frm)
        if f:
            funcs.add(f.start_ea)
    fn = ida_funcs.get_func(TARGET)
    if fn:
        for item in idautils.FuncItems(fn.start_ea):
            for xr in idautils.XrefsFrom(item, 0):
                f = ida_funcs.get_func(xr.to)
                if f:
                    funcs.add(f.start_ea)
    # Include callees of the worker and its small persistence helpers.
    for seed in EXTRA:
        fn = ida_funcs.get_func(seed)
        if fn:
            for item in idautils.FuncItems(fn.start_ea):
                for xr in idautils.XrefsFrom(item, 0):
                    f = ida_funcs.get_func(xr.to)
                    if f:
                        funcs.add(f.start_ea)
    for ea in sorted(funcs):
        dump_func(out, ea)

idc.qexit(0)
