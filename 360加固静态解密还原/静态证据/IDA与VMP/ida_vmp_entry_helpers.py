import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_lines
import ida_ua
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_entry_helpers.txt"
TARGETS = [
    0x53584, 0x535DC, 0x537A8, 0x54790, 0x54D44, 0x54E00, 0x54F70,
    0x5525C, 0x55294, 0x55310, 0x55414, 0x554D8, 0x57758,
    0x61900, 0x6208C, 0x62118, 0x62158, 0x7DD94, 0x7DDC8,
    0x7DF0C, 0x8AD60, 0x8B26C, 0x8B52C,
]

ida_auto.auto_wait()


def disasm(out, start, end):
    ea = start
    while ea < end:
        insn = ida_ua.insn_t()
        size = ida_ua.decode_insn(insn, ea)
        raw = ida_bytes.get_bytes(ea, size if size else 4) or b""
        line = ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")
        out.write("0x%X  %-16s  %s\n" % (ea, raw.hex(), line))
        ea += size if size else 4


with open(OUT, "w", encoding="utf-8") as out:
    for target in TARGETS:
        f = ida_funcs.get_func(target)
        if f is None:
            out.write("\n==== 0x%X NO_FUNCTION (window +/-0x80) ====\n" % target)
            disasm(out, max(0, target - 0x80), target + 0x100)
            continue

        out.write("\n==== requested=0x%X owner=%s [0x%X,0x%X) ====\n" %
                  (target, idc.get_func_name(f.start_ea), f.start_ea, f.end_ea))
        try:
            out.write("PSEUDOCODE:\n%s\n" % ida_hexrays.decompile(f.start_ea))
        except Exception as exc:
            out.write("PSEUDOCODE FAILED: %r\n" % (exc,))

        # Huge flattened functions are bounded around the requested address.
        if f.end_ea - f.start_ea > 0x3000:
            start = max(f.start_ea, target - 0x180)
            end = min(f.end_ea, target + 0x280)
        else:
            start, end = f.start_ea, f.end_ea
        out.write("DISASM [0x%X,0x%X):\n" % (start, end))
        disasm(out, start, end)

        out.write("XREFS TO OWNER:\n")
        for xr in idautils.XrefsTo(f.start_ea, 0):
            out.write("  0x%X  %s\n" %
                      (xr.frm, ida_lines.tag_remove(idc.generate_disasm_line(xr.frm, 0) or "")))

idc.qexit(0)
