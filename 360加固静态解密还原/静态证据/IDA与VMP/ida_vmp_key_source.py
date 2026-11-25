import ida_auto, ida_bytes, ida_lines, ida_segment, idautils, idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_key_source.txt"
ida_auto.auto_wait()

def dis(ea):
    return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")

with open(OUT, "w", encoding="utf-8") as out:
    out.write("dword_17D000=0x%08X low=0x%02X\n" %
              (ida_bytes.get_dword(0x17D000), ida_bytes.get_byte(0x17D000)))
    out.write("bytes_17D000=%s\n" % ida_bytes.get_bytes(0x17D000, 0x40).hex())
    out.write("xrefs_to_17D000:\n")
    for x in idautils.XrefsTo(0x17D000, 0):
        out.write("  0x%X type=%d %s\n" % (x.frm, x.type, dis(x.frm)))
    out.write("all_text_mentions_page_or_exact:\n")
    seg = ida_segment.get_segm_by_name('.text')
    ea = seg.start_ea
    while ea < seg.end_ea:
        s = dis(ea)
        vals = [idc.get_operand_value(ea, i) for i in range(4)]
        if 0x17D000 in vals or '#0x17D000' in s:
            out.write("  0x%X: %s vals=%s\n" % (ea, s, ','.join('0x%X'%v for v in vals)))
        ea = idc.next_head(ea, seg.end_ea)
        if ea == idc.BADADDR:
            break
    for ea in range(0x547C0, 0x552E4, 4):
        s = dis(ea)
        if ("X26" in s or "W26" in s or ea in (0x547C0, 0x5525C, 0x55270)):
            out.write("0x%X: %s\n" % (ea, s))

idc.qexit(0)
