import ida_auto, ida_funcs, ida_lines, idautils, idc
OUT=r"D:\Desktop\360jiagu\temp\ida_config_offset28_writers.txt"
ida_auto.auto_wait()
def line(ea): return ida_lines.tag_remove(idc.generate_disasm_line(ea,0) or "")
with open(OUT,"w",encoding="utf-8") as out:
    for seg in idautils.Segments():
        end=idc.get_segm_end(seg)
        for ea in idautils.Heads(seg,end):
            s=line(ea)
            if idc.print_insn_mnem(ea) in ("STRB", "STR") and "0x28" in s:
                fn=ida_funcs.get_func(ea)
                out.write("\n==== hit 0x%X owner=%s ====\n"%(ea,"0x%X"%fn.start_ea if fn else "NONE"))
                start=max(seg,ea-0x60); x=start
                while x<ea+0x30:
                    t=line(x)
                    if t: out.write("0x%X: %s\n"%(x,t))
                    x=idc.next_head(x,ea+0x30)
                    if x==idc.BADADDR: break
idc.qexit(0)
