import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_dispatch_tables.txt"
ida_auto.auto_wait()

def line(ea):
    return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")

def dump_window(out, ea, before=0, count=80):
    out.write("\n-- window target 0x%X owner=%s --\n" % (
        ea,
        ("0x%X-0x%X" % (ida_funcs.get_func(ea).start_ea,
                          ida_funcs.get_func(ea).end_ea))
        if ida_funcs.get_func(ea) else "NONE"))
    x = ea
    for _ in range(count):
        out.write("0x%X: %s\n" % (x, line(x)))
        x = idc.next_head(x, x + 0x20)
        if x == idc.BADADDR:
            break

with open(OUT, "w", encoding="utf-8") as out:
    for base, count in ((0x17E748, 16), (0x17E788, 20)):
        out.write("\n==== QWORDS 0x%X ====\n" % base)
        seen = set()
        for i in range(count):
            at = base + i * 8
            value = ida_bytes.get_qword(at)
            out.write("0x%X -> 0x%X\n" % (at, value))
            if 0x30000 <= value <= 0x150000:
                seen.add(value)
        for value in sorted(seen):
            dump_window(out, value, count=60)

    # All data references made by the startup comparison/dispatch block.
    out.write("\n==== XREFS FROM 0x62118..0x62280 ====\n")
    for ea in idautils.Heads(0x62118, 0x62280):
        refs = list(idautils.DataRefsFrom(ea)) + list(idautils.CodeRefsFrom(ea, 0))
        if refs:
            out.write("0x%X %-45s -> %s\n" % (
                ea, line(ea), ", ".join("0x%X" % r for r in refs)))

idc.qexit(0)
