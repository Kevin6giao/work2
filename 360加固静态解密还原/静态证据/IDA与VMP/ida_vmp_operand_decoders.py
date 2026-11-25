import ida_auto, ida_funcs, ida_hexrays, ida_lines, idautils, idc
OUT=r"D:\Desktop\360jiagu\temp\ida_vmp_operand_decoders.txt"
ida_auto.auto_wait()

def line(ea): return ida_lines.tag_remove(idc.generate_disasm_line(ea,0) or "")
def dump_func(out,ea):
    fn=ida_funcs.get_func(ea)
    out.write("\n==== 0x%X owner=%s ====\n"%(ea,"0x%X-0x%X"%(fn.start_ea,fn.end_ea) if fn else "NONE"))
    if fn:
        try: out.write("PSEUDO:\n%s\n"%ida_hexrays.decompile(fn.start_ea))
        except Exception as exc: out.write("decompile failed %r\n"%exc)
        out.write("DISASM:\n")
        for x in idautils.FuncItems(fn.start_ea): out.write("0x%X: %s\n"%(x,line(x)))

with open(OUT,"w",encoding="utf-8") as out:
    for ea in (0x8B26C,0x8A878,0x8AD60,0x84368,0x842F4): dump_func(out,ea)
    for start,end in ((0x8B000,0x8B400),(0x8A800,0x8AF00)):
        out.write("\n==== RAW 0x%X..0x%X ====\n"%(start,end)); ea=start
        while ea<end:
            s=line(ea)
            if s: out.write("0x%X: %s\n"%(ea,s))
            ea=idc.next_head(ea,end)
            if ea==idc.BADADDR: break
idc.qexit(0)
