import ida_auto
import ida_funcs
import ida_hexrays
import ida_lines
import ida_name
import ida_ua
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_dex_load_chain.txt"
TARGETS = [0x45558, 0x460BC, 0xADCF0, 0x4EECC, 0x59BC4]
NEEDLES = (
    "InMemoryDexClassLoader", "NewDirectByteBuffer", "OpenMemory",
    "dalvik/system/DexFile", "loadDex", "java/nio/ByteBuffer",
)

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("input=%s\n" % idc.get_input_file_path())
    out.write("\n==== STRINGS AND XREF OWNERS ====\n")
    for s in idautils.Strings():
        text = str(s)
        if any(n in text for n in NEEDLES):
            out.write("0x%X %r\n" % (s.ea, text))
            for xr in idautils.XrefsTo(s.ea, 0):
                fn = ida_funcs.get_func(xr.frm)
                owner = fn.start_ea if fn else idc.BADADDR
                out.write("  xref=0x%X owner=%s\n" % (xr.frm, "0x%X" % owner if fn else "NONE"))
                if fn and owner not in TARGETS:
                    TARGETS.append(owner)
    for ea in TARGETS:
        fn = ida_funcs.get_func(ea)
        if not fn:
            ida_funcs.add_func(ea)
            ida_auto.auto_wait()
            fn = ida_funcs.get_func(ea)
        if not fn:
            out.write("\n==== 0x%X NO FUNCTION ====\n" % ea)
            continue
        out.write("\nXREFS TO 0x%X:\n" % ea)
        for xr in idautils.XrefsTo(ea, 0):
            owner_fn = ida_funcs.get_func(xr.frm)
            out.write("  from=0x%X owner=%s\n" % (xr.frm, "0x%X" % owner_fn.start_ea if owner_fn else "NONE"))
        out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" % (ea, ida_name.get_name(ea), fn.start_ea, fn.end_ea))
        try:
            cfunc = ida_hexrays.decompile(fn.start_ea)
            out.write("PSEUDOCODE:\n%s\n" % (cfunc if cfunc else "<none>"))
        except Exception as exc:
            out.write("decompile failed: %r\n" % (exc,))
        out.write("DISASM:\n")
        for insn_ea in idautils.FuncItems(fn.start_ea):
            line = ida_lines.tag_remove(idc.generate_disasm_line(insn_ea, 0) or "")
            out.write("0x%X: %s\n" % (insn_ea, line))
idc.qexit(0)
