import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import ida_segment
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_core.txt"
TARGETS = [0x555FC, 0xBF43C, 0xBF4C8, 0xA53AC, 0x33280]

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== INDIRECT TABLES ====\n")
    for ea in range(0x17E160, 0x17E300, 8):
        q = ida_bytes.get_qword(ea)
        out.write("0x%X -> 0x%X %s" % (ea, q, ida_name.get_name(q)))
        xrs = list(idautils.XrefsTo(ea, 0))
        if xrs:
            out.write(" xrefs=" + ",".join("0x%X" % x.frm for x in xrs))
        out.write("\n")

    out.write("\n==== REGISTER-NATIVES OFFSET CANDIDATES ====\n")
    for seg_ea in idautils.Segments():
        seg = ida_segment.getseg(seg_ea)
        if not seg or not (seg.perm & ida_segment.SEGPERM_EXEC):
            continue
        for ea in idautils.Heads(seg.start_ea, seg.end_ea):
            line = ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")
            if "#0x6B8" in line or "#0x6b8" in line or "RegisterNatives" in line:
                fn = ida_funcs.get_func(ea)
                out.write("0x%X owner=%s %s\n" %
                          (ea, "0x%X" % fn.start_ea if fn else "NONE", line))
                if fn:
                    TARGETS.append(fn.start_ea)

    # Explicit small windows around interface-table references.
    out.write("\n==== REGISTRATION REFERENCE WINDOWS ====\n")
    for center in (0x3343C, 0x3370C, 0x33D4C, 0x360BC, 0x361A0):
        out.write("\n-- center 0x%X --\n" % center)
        for ea in range(center - 0x30, center + 0x50, 4):
            out.write("0x%X: %s\n" % (ea, ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")))

    for ea in sorted(set(TARGETS)):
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
