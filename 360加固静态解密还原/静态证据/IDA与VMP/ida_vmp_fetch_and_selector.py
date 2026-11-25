import ida_auto
import ida_funcs
import ida_hexrays
import ida_lines
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_fetch_and_selector.txt"
ida_auto.auto_wait()

def disasm_range(out, start, end):
    ea = start
    while ea < end:
        line = ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")
        if line:
            out.write("0x%X: %s\n" % (ea, line))
        ea = idc.next_head(ea, end)
        if ea == idc.BADADDR:
            break

def dump_func(out, ea):
    fn = ida_funcs.get_func(ea)
    out.write("\n==== target 0x%X owner=%s ====\n" % (
        ea, "0x%X-0x%X" % (fn.start_ea, fn.end_ea) if fn else "NONE"))
    if not fn:
        return
    try:
        out.write("PSEUDO:\n%s\n" % ida_hexrays.decompile(fn.start_ea))
    except Exception as exc:
        out.write("decompile failed: %r\n" % exc)
    out.write("DISASM:\n")
    for x in idautils.FuncItems(fn.start_ea):
        out.write("0x%X: %s\n" % (
            x, ida_lines.tag_remove(idc.generate_disasm_line(x, 0) or "")))
    out.write("XREFS TO TARGET:\n")
    for xr in idautils.XrefsTo(ea, 0):
        owner = ida_funcs.get_func(xr.frm)
        out.write("0x%X owner=%s type=%d\n" % (
            xr.frm, "0x%X" % owner.start_ea if owner else "NONE", xr.type))

with open(OUT, "w", encoding="utf-8") as out:
    # Selector setter and its entire caller/constructor chain.
    for target in (0xC340C, 0xC32C4, 0xC2A10):
        dump_func(out, target)

    out.write("\n==== FUNCTIONS AROUND 0x8B52C ====\n")
    prev_fn = ida_funcs.get_prev_func(0x8B52C)
    next_fn = ida_funcs.get_next_func(0x8B52C)
    for label, fn in (("prev", prev_fn), ("next", next_fn)):
        out.write("%s=%s\n" % (label,
            "0x%X-0x%X" % (fn.start_ea, fn.end_ea) if fn else "NONE"))

    # 0x8B52C is a shared internal basic block, so dump its surrounding code
    # even if IDA did not promote it to a standalone function.
    out.write("\n==== RAW DISASM 0x8B300..0x8B820 ====\n")
    disasm_range(out, 0x8B300, 0x8B820)

    out.write("\n==== XREFS TO 0x8B52C ====\n")
    for xr in idautils.XrefsTo(0x8B52C, 0):
        owner = ida_funcs.get_func(xr.frm)
        out.write("0x%X owner=%s type=%d\n" % (
            xr.frm, "0x%X-0x%X" % (owner.start_ea, owner.end_ea) if owner else "NONE", xr.type))

idc.qexit(0)
