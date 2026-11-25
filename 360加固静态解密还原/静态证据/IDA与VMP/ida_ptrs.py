import ida_auto, ida_bytes, ida_name, idc
OUT=r"D:\Desktop\360jiagu\temp\ida_ptrs.txt"
BASES=[0x1849A8,0x1849B8,0x1849C0,0x1849C8,0x1849D0,0x1849D8,0x1849E0,
       0x184930,0x184948,0x184950,0x184958]
BASES += [0x1849F8,0x184A00,0x184A08]
ida_auto.auto_wait()
with open(OUT,'w') as f:
  for ea in BASES:
    q=ida_bytes.get_qword(ea); f.write('0x%X -> 0x%X %s\n'%(ea,q,ida_name.get_name(q)))
idc.qexit(0)
