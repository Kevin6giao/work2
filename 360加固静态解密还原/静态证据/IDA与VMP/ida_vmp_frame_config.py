import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import ida_segment
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_frame_config.txt"
SEEDS = {
    0x53584, 0x538A8, 0x555FC, 0x55700, 0x565E0,
    0x57740, 0x57758, 0x5E940, 0x5EAEC, 0x5EB90, 0x5EBA4,
    0x7DC40, 0x7DD4C, 0x7DF0C, 0x8B26C, 0x8B52C,
    0xC2A10, 0xC32C4, 0xC340C,
}

def line(ea):
    return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")

def ensure_func(ea):
    fn = ida_funcs.get_func(ea)
    if not fn:
        ida_funcs.add_func(ea)
        ida_auto.auto_wait()
        fn = ida_funcs.get_func(ea)
    return fn

ida_auto.auto_wait()
targets = set(SEEDS)

# Collect all direct callers of the frame constructor and config functions.
for seed in list(SEEDS):
    for xr in idautils.XrefsTo(seed, 0):
        fn = ida_funcs.get_func(xr.frm)
        if fn:
            targets.add(fn.start_ea)

with open(OUT, "w", encoding="utf-8") as out:
    out.write("==== CONFIG VTABLE / GLOBALS ====\n")
    for g in (0x17A818, 0x17A828, 0x17A838, 0x187CF8, 0x187F98):
        out.write("0x%X value=0x%X name=%s\n" %
                  (g, ida_bytes.get_qword(g), ida_name.get_name(g)))
        for xr in idautils.XrefsTo(g, 0):
            fn = ida_funcs.get_func(xr.frm)
            out.write("  xref 0x%X owner=%s %s\n" %
                      (xr.frm, "0x%X" % fn.start_ea if fn else "NONE", line(xr.frm)))
            if fn:
                targets.add(fn.start_ea)

    out.write("\n-- qwords 0x17A800..0x17A920 --\n")
    for ea in range(0x17A800, 0x17A920, 8):
        q = ida_bytes.get_qword(ea)
        out.write("0x%X -> 0x%X %s\n" % (ea, q, ida_name.get_name(q)))
        fn = ida_funcs.get_func(q)
        if fn and fn.start_ea == q:
            targets.add(q)

    out.write("\n==== XREFS TO FRAME CONSTRUCTOR 0x57758 ====\n")
    for xr in idautils.XrefsTo(0x57758, 0):
        fn = ida_funcs.get_func(xr.frm)
        out.write("from=0x%X owner=%s %s\n" %
                  (xr.frm, "0x%X" % fn.start_ea if fn else "NONE", line(xr.frm)))

    out.write("\n==== XREFS TO CONFIG BYTE STORES / RAW WINDOWS ====\n")
    for center in (0x5E940, 0x5EAEC, 0x5EB90, 0x5EBA4,
                   0x5525C, 0x57740, 0x57758,
                   0xC32C4, 0xC3370, 0xC340C):
        out.write("\n-- center 0x%X --\n" % center)
        for ea in range(max(0, center - 0x80), center + 0x180, 4):
            out.write("0x%X: %s\n" % (ea, line(ea)))

    # Find literal fvp/fv/fvq strings, their data/code references, and owners.
    out.write("\n==== CONFIG KEY STRINGS AND XREFS ====\n")
    wanted = {"fv", "fvp", "fvq", "allowedSig", "fastLevel"}
    for s in idautils.Strings():
        val = str(s)
        if val in wanted:
            out.write("%r at 0x%X\n" % (val, s.ea))
            for xr in idautils.XrefsTo(s.ea, 0):
                fn = ida_funcs.get_func(xr.frm)
                out.write("  from=0x%X owner=%s %s\n" %
                          (xr.frm, "0x%X" % fn.start_ea if fn else "NONE", line(xr.frm)))
                if fn:
                    targets.add(fn.start_ea)

    out.write("\n==== FUNCTIONS ====\n")
    for ea in sorted(targets):
        fn = ensure_func(ea)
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
            out.write("0x%X: %s\n" % (item, line(item)))

idc.qexit(0)
