import os
import ida_auto, ida_bytes, ida_funcs, ida_hexrays, ida_name, idautils, idc
OUT=os.path.join(os.path.dirname(idc.get_input_file_path()),"ida_config_callbacks.txt")
TABLE=0x17E660
ida_auto.auto_wait()
entries=[]
for i in range(104):
    ea=ida_bytes.get_qword(TABLE+8*i)
    if 0x20000 <= ea < 0x140000:
        entries.append((i,ea))
owners={}
for idx,ea in entries:
    f=ida_funcs.get_func(ea)
    owners.setdefault(f.start_ea if f else ea,[]).append((idx,ea))
with open(OUT,"w",encoding="utf-8") as out:
    for start,items in sorted(owners.items()):
        f=ida_funcs.get_func(start)
        out.write("\n==== owner 0x%X %s entries=%s ====\n"%(start,ida_name.get_name(start),",".join("%d:0x%X"%x for x in items)))
        if f:
            hits=[]
            for ea in idautils.FuncItems(start):
                line=idc.generate_disasm_line(ea,0) or ""
                if any(token in line for token in ("#0xA", "#0x1C", "#0x60", "#0x70", "#0x74", "#0x94")):
                    hits.append((ea,line))
            for ea,line in hits:
                out.write("HIT 0x%X %s\n"%(ea,line))
            try:
                out.write(str(ida_hexrays.decompile(start))+"\n")
            except Exception as exc:
                out.write("decompile failed: %r\n"%exc)
        else:
            for _,ea in items:
                out.write("0x%X %s\n"%(ea,idc.generate_disasm_line(ea,0)))
print(OUT);idc.qexit(0)
