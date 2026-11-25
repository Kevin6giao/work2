import ida_auto
import ida_funcs
import ida_hexrays
import ida_lines
import ida_segment
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_offset160_trace.txt"

ida_auto.auto_wait()
owners = set()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== REFERENCES TO OBJECT OFFSET 0x160 ====\n")
    for seg_ea in idautils.Segments():
        seg = ida_segment.getseg(seg_ea)
        if not seg or not (seg.perm & ida_segment.SEGPERM_EXEC):
            continue
        for ea in idautils.Heads(seg.start_ea, seg.end_ea):
            line = ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")
            if "#0x160" in line:
                fn = ida_funcs.get_func(ea)
                out.write("0x%X owner=%s %s\n" %
                          (ea, "0x%X" % fn.start_ea if fn else "NONE", line))
                if fn:
                    owners.add(fn.start_ea)
    # Prioritize parser-sized region and direct constructors/users.
    for ea in sorted(owners):
        fn = ida_funcs.get_func(ea)
        if not fn:
            continue
        out.write("\n==== 0x%X [0x%X,0x%X) ====\n" % (ea, fn.start_ea, fn.end_ea))
        try:
            cf = ida_hexrays.decompile(fn.start_ea)
            out.write("PSEUDOCODE:\n%s\n" % (cf if cf else "<none>"))
        except Exception as exc:
            out.write("decompile failed: %r\n" % (exc,))
        out.write("MATCH WINDOWS:\n")
        items = list(idautils.FuncItems(fn.start_ea))
        for idx, item in enumerate(items):
            line = ida_lines.tag_remove(idc.generate_disasm_line(item, 0) or "")
            if "#0x160" in line:
                for x in items[max(0, idx-20):min(len(items), idx+31)]:
                    out.write("0x%X: %s\n" % (x, ida_lines.tag_remove(idc.generate_disasm_line(x, 0) or "")))
                out.write("--\n")
idc.qexit(0)
