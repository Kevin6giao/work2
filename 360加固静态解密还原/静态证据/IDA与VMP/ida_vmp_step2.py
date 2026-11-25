import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_step2.txt"
TARGETS = [0x81C88, 0x81A90, 0x7716C, 0x620AC, 0x64478, 0x7D848,
           0x89AEC, 0x8B26C, 0x8B52C, 0x6B0A8, 0x6B8BC, 0x6A060,
           0x6BDA0, 0x6BA54, 0x6A1F0, 0x6BEA8]
TARGETS += [0x7C420, 0x6A200, 0x6BEB8]
TARGETS += [0x75610, 0x754BC, 0x6BA14, 0x6B8E0, 0x6A1C8, 0x6A084, 0x6BE80, 0x6BDC4]
TARGETS += [0x75624]
TARGETS += [0x7564C, 0x75654]
CENTERS = [0x81C88, 0x81A90, 0x7716C, 0x620AC, 0x7D848,
           0x6B0A8, 0x6B8BC, 0x6A060, 0x6BDA0]
PTRS = [0x186948, 0x186958, 0x186960, 0x186968, 0x186970, 0x186978,
        0x1848F0, 0x1848F8, 0x1849D8, 0x1849E0,
        0x180830, 0x180838, 0x1808D0, 0x1808E0,
        0x185770, 0x185778, 0x185768, 0x185830, 0x185840,
        0x183970, 0x183978, 0x183968, 0x1839E8, 0x1839F0]
PTRS += [0x184900, 0x184910, 0x184920, 0x184928,
         0x180840, 0x180848, 0x185780, 0x185788, 0x183980, 0x183988]
PTRS += [0x1849A8, 0x1849B8, 0x1849C0, 0x1849C8]

def dl(ea):
    return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== POINTERS ====\n")
    for ea in PTRS:
        out.write("0x%X qword=0x%X name=%s\n" %
                  (ea, ida_bytes.get_qword(ea), ida_name.get_name(ida_bytes.get_qword(ea))))
    out.write("\n==== CENTER WINDOWS ====\n")
    for c in CENTERS:
        fn = ida_funcs.get_func(c)
        out.write("\n-- center 0x%X owner=%s --\n" %
                  (c, "0x%X" % fn.start_ea if fn else "NONE"))
        for ea in range(c - 0x100, c + 0x300, 4):
            out.write("0x%X: %s\n" % (ea, dl(ea)))
    out.write("\n==== FUNCTIONS ====\n")
    seen = set()
    for t in TARGETS:
        fn = ida_funcs.get_func(t)
        if not fn or fn.start_ea in seen:
            continue
        seen.add(fn.start_ea)
        out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" %
                  (fn.start_ea, ida_name.get_name(fn.start_ea), fn.start_ea, fn.end_ea))
        try:
            out.write(str(ida_hexrays.decompile(fn.start_ea)) + "\n")
        except Exception as exc:
            out.write("decompile failed %r\n" % (exc,))
        for ea in idautils.FuncItems(fn.start_ea):
            out.write("0x%X: %s\n" % (ea, dl(ea)))
idc.qexit(0)
