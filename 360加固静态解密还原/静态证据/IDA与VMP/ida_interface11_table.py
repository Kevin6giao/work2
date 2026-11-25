import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_interface11_table.txt"
START, END = 0x17CFC0, 0x17D220
ROW = 0x17D0B0

def cstr(ea):
    if ea == 0 or ea == idc.BADADDR:
        return None
    raw = idc.get_strlit_contents(ea, -1, idc.STRTYPE_C)
    if raw is None:
        return None
    try:
        return raw.decode("utf-8", "replace")
    except Exception:
        return repr(raw)

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== RELOCATED QWORDS ====\n")
    for ea in range(START, END, 8):
        q = ida_bytes.get_qword(ea)
        out.write("0x%X -> 0x%X name=%s str=%r" %
                  (ea, q, ida_name.get_name(q), cstr(q)))
        xrefs = list(idautils.XrefsTo(ea, 0))
        if xrefs:
            out.write(" xrefs=" + ",".join("0x%X" % x.frm for x in xrefs))
        out.write("\n")

    name_ptr = ida_bytes.get_qword(ROW)
    sig_ptr = ida_bytes.get_qword(ROW + 8)
    fn_ptr = ida_bytes.get_qword(ROW + 16)
    out.write("\n==== INTERFACE11 ROW ====\n")
    out.write("row=0x%X name=0x%X %r sig=0x%X %r fn=0x%X %s\n" %
              (ROW, name_ptr, cstr(name_ptr), sig_ptr, cstr(sig_ptr), fn_ptr, ida_name.get_name(fn_ptr)))

    targets = {fn_ptr}
    for xr in idautils.XrefsTo(fn_ptr, 0):
        f = ida_funcs.get_func(xr.frm)
        if f:
            targets.add(f.start_ea)
    # Include all explicit references to the registration table neighborhood.
    for ea in range(START, END, 8):
        for xr in idautils.XrefsTo(ea, 0):
            f = ida_funcs.get_func(xr.frm)
            if f:
                targets.add(f.start_ea)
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
        out.write("XREFS TO:\n")
        for xr in idautils.XrefsTo(fn.start_ea, 0):
            owner = ida_funcs.get_func(xr.frm)
            out.write("  0x%X owner=%s\n" % (xr.frm, "0x%X" % owner.start_ea if owner else "NONE"))
        try:
            cf = ida_hexrays.decompile(fn.start_ea)
            out.write("PSEUDOCODE:\n%s\n" % (cf if cf else "<none>"))
        except Exception as exc:
            out.write("decompile failed: %r\n" % (exc,))
        out.write("DISASM:\n")
        for item in idautils.FuncItems(fn.start_ea):
            out.write("0x%X: %s\n" % (item, ida_lines.tag_remove(idc.generate_disasm_line(item, 0) or "")))
idc.qexit(0)
