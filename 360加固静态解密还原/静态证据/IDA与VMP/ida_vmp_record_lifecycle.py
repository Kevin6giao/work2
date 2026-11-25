import ida_auto, ida_bytes, ida_funcs, ida_hexrays, ida_lines, ida_ua, idautils, idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_record_lifecycle.txt"
TARGETS = [0x53584, 0x535DC, 0x55310, 0x55358, 0x564A0, 0x57758, 0xBAC64, 0xBF43C, 0xBF4C8, 0xBF614,
           0xBF9CC, 0xBFA44, 0xBFB44, 0xBFC30, 0xBFD14]

ida_auto.auto_wait()

def disasm(out, start, end):
    ea = start
    while ea < end:
        insn = ida_ua.insn_t()
        n = ida_ua.decode_insn(insn, ea)
        bs = ida_bytes.get_bytes(ea, 4) or b""
        line = ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")
        out.write("0x%X  %-8s  %s\n" % (ea, bs.hex(), line))
        ea += n if n else 4

with open(OUT, "w", encoding="utf-8") as out:
    out.write("FUNCTIONS 0xBF900..0xBFC30:\n")
    for ea in idautils.Functions(0xBF900, 0xBFC30):
        f = ida_funcs.get_func(ea)
        out.write("  0x%X %s end=0x%X\n" % (ea, idc.get_func_name(ea), f.end_ea))
    for target in [0x17E738, 0x17E740, 0x6208C, 0x62098, 0x7DD94, 0x7DD9C, 0x620AC, 0x62118]:
        out.write("XREFS TARGET 0x%X:\n" % target)
        for xr in idautils.XrefsTo(target, 0):
            owner = ida_funcs.get_func(xr.frm)
            out.write("  0x%X owner=%s %s\n" % (xr.frm,
                      idc.get_func_name(owner.start_ea) if owner else "NONE",
                      ida_lines.tag_remove(idc.generate_disasm_line(xr.frm, 0) or "")))
    for target in TARGETS:
        f = ida_funcs.get_func(target)
        if f is None:
            out.write("\n==== 0x%X NO_FUNCTION raw +0x300 ====\n" % target)
            disasm(out, target, target + 0x300)
            continue
        out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" %
                  (target, idc.get_func_name(f.start_ea), f.start_ea, f.end_ea))
        try:
            out.write("PSEUDOCODE:\n%s\n" % ida_hexrays.decompile(f.start_ea))
        except Exception as exc:
            out.write("PSEUDOCODE FAILED: %r\n" % (exc,))
        out.write("DISASM:\n")
        disasm(out, f.start_ea, f.end_ea)
        out.write("XREFS TO FUNCTION:\n")
        for xr in idautils.XrefsTo(f.start_ea, 0):
            out.write("  0x%X %s\n" %
                      (xr.frm, ida_lines.tag_remove(idc.generate_disasm_line(xr.frm, 0) or "")))

idc.qexit(0)
