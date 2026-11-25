import os
import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_name
import idautils
import idc

OUT = os.path.join(os.path.dirname(idc.get_input_file_path()), "ida_dex_config_trace.txt")
NEEDLES = ("AppKEy", "fastLevel", "checksUm", "checksum", ".jgapp")

def decompile(ea):
    try:
        cfunc = ida_hexrays.decompile(ea)
        return str(cfunc) if cfunc else "<no pseudocode>"
    except Exception as exc:
        return "<decompile failed: %s>" % exc

ida_auto.auto_wait()
hits = []
owners = set()
for s in idautils.Strings():
    text = str(s)
    if any(n.lower() in text.lower() for n in NEEDLES):
        refs = list(idautils.XrefsTo(s.ea, 0))
        hits.append((s.ea, text, refs))
        for ref in refs:
            fn = ida_funcs.get_func(ref.frm)
            if fn:
                owners.add(fn.start_ea)

# Configuration parsing and the call site that supplies its buffer.
owners.update((0x5AD08, 0x5DA08, 0x5EB98, 0x5EC94, 0x5F1B8, 0x446E8, 0x4E228))

with open(OUT, "w", encoding="utf-8") as out:
    out.write("STATIC BYTES\n")
    for ea in (0x14A13C, 0x14A140, 0x1502F8, 0x186F70):
        raw = ida_bytes.get_bytes(ea, 64) or b""
        out.write("0x%X %s\n" % (ea, raw.hex()))
    out.write("STRING/XREF TRACE\n")
    for ea, text_value, refs in hits:
        out.write("0x%X %r\n" % (ea, text_value))
        for ref in refs:
            fn = ida_funcs.get_func(ref.frm)
            out.write("  xref 0x%X owner=%s\n" %
                      (ref.frm, "0x%X" % fn.start_ea if fn else "NONE"))
    for ea in sorted(owners):
        fn = ida_funcs.get_func(ea)
        if not fn:
            continue
        out.write("\n================ 0x%X %s ================\n" %
                  (fn.start_ea, ida_name.get_name(fn.start_ea)))
        out.write("XREFS TO FUNCTION\n")
        for ref in idautils.XrefsTo(fn.start_ea, 0):
            owner_fn = ida_funcs.get_func(ref.frm)
            out.write("  0x%X owner=%s\n" %
                      (ref.frm, "0x%X" % owner_fn.start_ea if owner_fn else "NONE"))
        out.write(decompile(fn.start_ea))
        out.write("\nDISASM\n")
        for item in idautils.FuncItems(fn.start_ea):
            out.write("0x%X: %s\n" % (item, idc.generate_disasm_line(item, 0)))

print("IDA_DEX_CONFIG_TRACE=" + OUT)
idc.qexit(0)
