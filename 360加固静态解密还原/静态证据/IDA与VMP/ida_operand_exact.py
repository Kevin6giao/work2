import ida_auto, ida_bytes, ida_idaapi, ida_lines, ida_ua, idc

OUT = r"D:\Desktop\360jiagu\temp\ida_operand_exact.txt"
ida_auto.auto_wait()

def raw_disasm(out, start, end):
    out.write("\n==== RAW-DECODE 0x%X..0x%X ====\n" % (start, end))
    ea = start
    while ea < end:
        insn = ida_ua.insn_t()
        n = ida_ua.decode_insn(insn, ea)
        bs = ida_bytes.get_bytes(ea, 4) or b""
        if n:
            text = ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")
            out.write("0x%X  %-8s  %s\n" % (ea, bs.hex(), text))
            ea += n
        else:
            out.write("0x%X  %-8s  <decode-failed>\n" % (ea, bs.hex()))
            ea += 4

with open(OUT, "w", encoding="utf-8") as out:
    raw_disasm(out, 0x8B3D8, 0x8B540)
    raw_disasm(out, 0x8B52C, 0x8B850)
idc.qexit(0)
