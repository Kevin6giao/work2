import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import idaapi
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_interface11_trace.txt"
NEEDLES = ("interface11", "StubApp", "com/stub", "RegisterNatives", "(I)V")

ida_auto.auto_wait()
owners = set()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("input=%s imagebase=0x%X\n" % (idc.get_input_file_path(), idaapi.get_imagebase()))
    out.write("\n==== MATCHING STRINGS ====\n")
    for s in idautils.Strings():
        text = str(s)
        if any(n.lower() in text.lower() for n in NEEDLES):
            out.write("0x%X %r\n" % (s.ea, text))
            for xr in idautils.XrefsTo(s.ea, 0):
                fn = ida_funcs.get_func(xr.frm)
                out.write("  xref=0x%X type=%d owner=%s\n" %
                          (xr.frm, xr.type, "0x%X" % fn.start_ea if fn else "NONE"))
                if fn:
                    owners.add(fn.start_ea)
    out.write("\n==== IMPORT/NAMES ====\n")
    for ea, name in idautils.Names():
        if any(n.lower() in name.lower() for n in NEEDLES):
            out.write("0x%X %s\n" % (ea, name))
            for xr in idautils.XrefsTo(ea, 0):
                fn = ida_funcs.get_func(xr.frm)
                out.write("  xref=0x%X owner=%s\n" %
                          (xr.frm, "0x%X" % fn.start_ea if fn else "NONE"))
                if fn:
                    owners.add(fn.start_ea)
    # One caller/callee ring is useful for registration wrappers without flooding output.
    expanded = set(owners)
    for ea in list(owners):
        for xr in idautils.XrefsTo(ea, 0):
            fn = ida_funcs.get_func(xr.frm)
            if fn:
                expanded.add(fn.start_ea)
        fn = ida_funcs.get_func(ea)
        if fn:
            for item in idautils.FuncItems(fn.start_ea):
                for xr in idautils.XrefsFrom(item, 0):
                    callee = ida_funcs.get_func(xr.to)
                    if callee:
                        expanded.add(callee.start_ea)
    for ea in sorted(expanded):
        fn = ida_funcs.get_func(ea)
        if not fn:
            continue
        out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" %
                  (ea, ida_name.get_name(ea), fn.start_ea, fn.end_ea))
        try:
            cfunc = ida_hexrays.decompile(fn.start_ea)
            out.write("PSEUDOCODE:\n%s\n" % (cfunc if cfunc else "<none>"))
        except Exception as exc:
            out.write("decompile failed: %r\n" % (exc,))
        out.write("DISASM:\n")
        for item in idautils.FuncItems(fn.start_ea):
            out.write("0x%X: %s\n" %
                      (item, ida_lines.tag_remove(idc.generate_disasm_line(item, 0) or "")))
idc.qexit(0)
