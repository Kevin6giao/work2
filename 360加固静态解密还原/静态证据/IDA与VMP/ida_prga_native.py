import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_ua
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_prga_native.txt"

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as f:
    for ea, size, title in [
        (0x1502F8, 0x80, "qword_1502F8 area"),
        (0x186F70, 0x80, "off_186F70 area"),
    ]:
        f.write("\n==== %s ====\n" % title)
        data = ida_bytes.get_bytes(ea, size) or b""
        for i in range(0, len(data), 16):
            f.write("0x%X: %s\n" % (ea+i, data[i:i+16].hex(" ")))
        for i in range(0, size, 8):
            f.write("Q 0x%X = 0x%X\n" % (ea+i, ida_bytes.get_qword(ea+i)))
    for start, end, title in [
        (0xC019C, 0xC01C4, "PRGA wrapper"),
        (0xC01C4, 0xC023C, "PRGA native callback"),
    ]:
        f.write("\n==== %s [0x%X,0x%X) ====\n" % (title, start, end))
        ida_bytes.del_items(start, ida_bytes.DELIT_SIMPLE, end-start)
        ida_funcs.add_func(start, end)
        ea = start
        while ea < end:
            ida_ua.create_insn(ea)
            line = idc.generate_disasm_line(ea, 0) or ""
            f.write("0x%X: %s\n" % (ea, ida_lines.tag_remove(line)))
            ea += 4
        try:
            f.write("\nPSEUDOCODE:\n%s\n" % ida_hexrays.decompile(start))
        except Exception as e:
            f.write("decompile failed: %r\n" % (e,))
idc.qexit(0)
