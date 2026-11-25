import ida_auto, ida_bytes, ida_lines, ida_name, idc
OUT=r"D:\Desktop\360jiagu\temp\ida_jni_thunk.txt"
START=0x186EE8; SIZE=0x88
ida_auto.auto_wait()
with open(OUT,'w') as f:
  f.write('template_hex='+ida_bytes.get_bytes(START,SIZE).hex()+'\n')
  f.write('patch_hex='+ida_bytes.get_bytes(0x186F68,8).hex()+'\n')
  for ea in range(START,START+SIZE,4):
    idc.create_insn(ea)
    s=ida_lines.tag_remove(idc.generate_disasm_line(ea,0) or '')
    f.write('0x%X: %s\n'%(ea,s))
idc.qexit(0)
