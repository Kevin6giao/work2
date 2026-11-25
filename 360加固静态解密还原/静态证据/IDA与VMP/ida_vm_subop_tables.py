import os
import ida_auto, ida_bytes, ida_idaapi, ida_name, idc
OUT=os.path.join(os.path.dirname(os.path.dirname(idc.get_input_file_path())),"temp","ida_vm_subop_tables.txt")
ida_auto.auto_wait()
tables=[("jpt_3FD50",0x3FD54,13),("jpt_3FCE4",0x3FCE8,13),("jpt_3FA50",0x3FA54,10),("jpt_3F994",0x3F998,10)]
with open(OUT,"w",encoding="utf-8") as out:
    for name,base,count in tables:
        ea=ida_name.get_name_ea(ida_idaapi.BADADDR,name)
        out.write("%s ea=0x%X base=0x%X\n"%(name,ea,base))
        if ea != ida_idaapi.BADADDR:
            for i in range(count):
                raw=ida_bytes.get_word(ea+2*i)
                signed=raw-0x10000 if raw&0x8000 else raw
                target=base+4*signed
                out.write("  %d raw=%d target=0x%X %s\n"%(i,signed,target,idc.generate_disasm_line(target,0)))
print(OUT);idc.qexit(0)
