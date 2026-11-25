import os
import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_name
import idautils
import idc

OUT = os.path.join(os.path.dirname(idc.get_input_file_path()), "ida_makekey_outer.txt")
ida_auto.auto_wait()
targets = [0x113D0, 0x48050]
with open(OUT, "w", encoding="utf-8") as out:
    for ea in targets:
        f = ida_funcs.get_func(ea)
        out.write("\n==== 0x%X %s func=%s ====\n" % (ea, ida_name.get_name(ea), "0x%X-0x%X" % (f.start_ea, f.end_ea) if f else "NONE"))
        if f:
            try:
                out.write(str(ida_hexrays.decompile(ea)) + "\n")
            except Exception as exc:
                out.write("decompile failed: %s\n" % exc)
            out.write("-- disassembly --\n")
            for item in idautils.FuncItems(ea):
                out.write("0x%X: %s\n" % (item, idc.generate_disasm_line(item, 0)))
        out.write("-- nearby bytes --\n%s\n" % ((ida_bytes.get_bytes(ea, 0x100) or b"").hex()))
print(OUT)
idc.qexit(0)
