import ida_auto
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_oncreate_windows.txt"
CENTERS = [
    0x7D848, 0x7D8F4, 0x7ECA4,
    0x685D4, 0x6646C, 0x67770, 0x63924, 0x683B0,
    0x681BC, 0x67A00, 0x6531C, 0x665A0, 0x660B4,
]

def dl(ea):
    return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")

ida_auto.auto_wait()
targets = set()
for c in CENTERS:
    fn = ida_funcs.get_func(c)
    if fn:
        targets.add(fn.start_ea)
    for xr in idautils.XrefsTo(c, 0):
        owner = ida_funcs.get_func(xr.frm)
        if owner:
            targets.add(owner.start_ea)

with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== WINDOWS ====\n")
    for c in CENTERS:
        out.write("\n-- center 0x%X owner=%s --\n" %
                  (c, "0x%X" % ida_funcs.get_func(c).start_ea if ida_funcs.get_func(c) else "NONE"))
        for ea in range(c - 0x100, c + 0x280, 4):
            out.write("0x%X: %s\n" % (ea, dl(ea)))
    out.write("\n==== DECOMPILED DISCRETE FUNCTIONS ====\n")
    for ea in sorted(targets):
        fn = ida_funcs.get_func(ea)
        if not fn or fn.end_ea - fn.start_ea > 0x5000:
            continue
        out.write("\n-- 0x%X %s [0x%X,0x%X) --\n" %
                  (ea, ida_name.get_name(ea), fn.start_ea, fn.end_ea))
        try:
            out.write(str(ida_hexrays.decompile(ea)) + "\n")
        except Exception as exc:
            out.write("decompile failed %r\n" % (exc,))
        for item in idautils.FuncItems(ea):
            out.write("0x%X: %s\n" % (item, dl(item)))
idc.qexit(0)
