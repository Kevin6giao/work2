import ida_auto, ida_funcs, ida_hexrays, ida_lines, idautils, idc
OUT=r"D:\Desktop\360jiagu\temp\ida_vmp_decode_trace.txt"
ida_auto.auto_wait()
targets=[0x591D8,0x6208C,0x620B8,0x7DF0C,0x7E0FC,0x82298,0x84218,0x89408,0x89AEC,0x8B52C,0x565E0,0xBBFE8,0xC32C4]
with open(OUT,"w",encoding="utf-8") as out:
    for ea in targets:
        fn=ida_funcs.get_func(ea)
        out.write("\n==== target 0x%X owner=%s ====\n"%(ea,"0x%X-0x%X"%(fn.start_ea,fn.end_ea) if fn else "NONE"))
        if fn:
            try: out.write("PSEUDO:\n%s\n"%ida_hexrays.decompile(fn.start_ea))
            except Exception as e: out.write("decompile failed %r\n"%e)
            out.write("DISASM:\n")
            for x in idautils.FuncItems(fn.start_ea):
                out.write("0x%X: %s\n"%(x,ida_lines.tag_remove(idc.generate_disasm_line(x,0) or "")))
        out.write("XREFS:\n")
        for xr in idautils.XrefsTo(ea,0):
            xf=ida_funcs.get_func(xr.frm)
            out.write("0x%X owner=%s\n"%(xr.frm,"0x%X"%xf.start_ea if xf else "NONE"))
    out.write("\n==== XREF WINDOWS sub_5E940 ====\n")
    for xr in idautils.XrefsTo(0x5E940,0):
        fn=ida_funcs.get_func(xr.frm)
        if not fn: continue
        items=list(idautils.FuncItems(fn.start_ea)); idx=items.index(xr.frm) if xr.frm in items else -1
        win=items[idx:min(len(items),idx+18)] if idx>=0 else []
        lines=[ida_lines.tag_remove(idc.generate_disasm_line(x,0) or "") for x in win]
        if any("#0x28" in s or "#0x2C" in s for s in lines):
            out.write("-- call 0x%X owner 0x%X --\n"%(xr.frm,fn.start_ea))
            for x,s in zip(win,lines): out.write("0x%X: %s\n"%(x,s))
idc.qexit(0)
