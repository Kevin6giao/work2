import ida_auto, ida_bytes, ida_lines, idautils, idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_semantic_map.txt"
HELPERS = {0x7F068:'invoke', 0x7ECA4:'field', 0x7E0FC:'filled_array',
           0x7DF80:'type_op', 0x7DFE0:'resolve_type_or_reg',
           0x84218:'branch', 0x8AD60:'ref_index', 0x8B26C:'operand'}

ida_auto.auto_wait()

def dis(ea): return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or '')

def dispatch(opcode):
    ea=0x62144
    for _ in range(32):
        if idc.print_insn_mnem(ea) != 'CMP': return ea
        imm=idc.get_operand_value(ea,1)
        cond=idc.print_operand(ea+8,1).upper()
        refs=list(idautils.DataRefsFrom(ea+12)) or list(idautils.DataRefsFrom(ea+4))
        base=max(refs)
        flag = opcode < imm if cond=='LT' else opcode == imm if cond=='EQ' else opcode <= imm if cond=='LE' else opcode > imm
        ea=ida_bytes.get_qword(base + (8 if flag else 0))
    return ea

def leading_target(ea):
    seen=[]
    for _ in range(12):
        if ea in seen: break
        seen.append(ea)
        cur=ea; last_data=[]; jumped=False
        for _ in range(10):
            mn=idc.print_insn_mnem(cur)
            if mn=='LDR':
                refs=list(idautils.DataRefsFrom(cur))
                if refs: last_data.append((idc.print_operand(cur,0), max(refs)))
            if mn=='B':
                ea=idc.get_operand_value(cur,0); jumped=True; break
            if mn=='BR':
                reg=idc.print_operand(cur,0)
                hit=next((d for r,d in reversed(last_data) if r==reg),None)
                if hit is not None:
                    ea=ida_bytes.get_qword(hit); jumped=True
                break
            if mn in ('RET','BL'): break
            cur=idc.next_head(cur,cur+8)
        if not jumped: break
    return ea,seen

with open(OUT,'w',encoding='utf-8') as out:
    for op in range(256):
        try:
            h=dispatch(op); r,chain=leading_target(h)
            calls=[]; increments=[]
            ea=r
            for _ in range(100):
                mn=idc.print_insn_mnem(ea)
                if mn=='BL':
                    t=idc.get_operand_value(ea,0)
                    if t in HELPERS: calls.append('%s@%X'%(HELPERS[t],ea))
                s=dis(ea)
                if mn=='ADD' and 'X8, X8, #' in s: increments.append(s)
                if mn in ('RET',): break
                ne=idc.next_head(ea,ea+8)
                if ne==idc.BADADDR: break
                ea=ne
            out.write('op=%02X handler=%X resolved=%X chain=%s helpers=%s inc=%s\n' %
                      (op,h,r,'>'.join('%X'%x for x in chain),','.join(calls),';'.join(increments[:4])))
        except Exception as exc:
            out.write('op=%02X ERROR %r\n' % (op,exc))

idc.qexit(0)
