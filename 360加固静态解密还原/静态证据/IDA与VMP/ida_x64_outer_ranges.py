import os
import struct

import ida_auto
import ida_bytes
import ida_funcs
import ida_hexrays
import ida_loader
import ida_name
import idaapi
import idautils
import idc

OUT = os.path.join(os.path.dirname(idc.get_input_file_path()), "ida_x64_outer_ranges.txt")

def decompile(ea):
    try:
        cfunc = ida_hexrays.decompile(ea)
        return str(cfunc) if cfunc else "<no pseudocode>"
    except Exception as exc:
        return "<decompile failed: %s>" % exc

ida_auto.auto_wait()
size = os.path.getsize(idc.get_input_file_path())
with open(idc.get_input_file_path(), "rb") as source:
    data = source.read()
candidates = []
for off in range(0, max(0, len(data) - 14)):
    if data[off:off + 2] != b"BM":
        continue
    total = struct.unpack_from("<I", data, off + 2)[0]
    if total >= 54 and off + total <= len(data):
        ea = ida_loader.get_fileregion_ea(off)
        if ea != idaapi.BADADDR:
            candidates.append((ea, total))

owners = set()
with open(OUT, "w", encoding="utf-8") as out:
    out.write("input=%s imagebase=0x%X size=0x%X\n" % (idc.get_input_file_path(), idaapi.get_imagebase(), size))
    for qea in (0x27CA0, 0x27CA8, 0x27CB0, 0x27CB8):
        out.write("patch qword 0x%X value=0x%X name=%s\n" % (qea, ida_bytes.get_qword(qea), ida_name.get_name(qea)))
        for xr in idautils.XrefsTo(qea, 0):
            out.write("  patch-xref-to from=0x%X type=%d line=%s\n" % (xr.frm, xr.type, idc.generate_disasm_line(xr.frm, 0)))
        for xr in idautils.XrefsFrom(qea, 0):
            out.write("  patch-xref-from to=0x%X type=%d name=%s\n" % (xr.to, xr.type, ida_name.get_name(xr.to)))
    for ea, total in candidates:
        out.write("BM candidate ea=0x%X total=0x%X\n" % (ea, total))
        for xr in idautils.XrefsTo(ea, 0):
            f = ida_funcs.get_func(xr.frm)
            out.write("  xref=0x%X owner=%s line=%s\n" % (xr.frm, "0x%X" % f.start_ea if f else "NONE", idc.generate_disasm_line(xr.frm, 0)))
            if f:
                owners.add(f.start_ea)
        for seg_ea in idautils.Segments():
            seg_end = idc.get_segm_end(seg_ea)
            for head in idautils.Heads(seg_ea, seg_end):
                if not idc.is_code(idc.get_full_flags(head)):
                    continue
                hit = False
                for opnum in range(4):
                    if idc.get_operand_value(head, opnum) == ea:
                        hit = True
                line = idc.generate_disasm_line(head, 0) or ""
                if hit or ("CF560" in line.upper()):
                    f = ida_funcs.get_func(head)
                    out.write("  immediate=0x%X owner=%s line=%s\n" % (head, "0x%X" % f.start_ea if f else "NONE", line))
                    if f:
                        owners.add(f.start_ea)
    for ea in sorted(owners):
        f = ida_funcs.get_func(ea)
        out.write("\n==== 0x%X %s [0x%X,0x%X) ====\n" % (ea, ida_name.get_name(ea), f.start_ea, f.end_ea))
        out.write(decompile(ea) + "\n")
        out.write("-- disassembly --\n")
        for item in idautils.FuncItems(ea):
            out.write("0x%X: %s\n" % (item, idc.generate_disasm_line(item, 0)))
print(OUT)
idc.qexit(0)
