import ida_auto
import ida_bytes
import ida_lines
import idautils
import idc

OUT = r"D:\Desktop\360jiagu\temp\ida_vmp_opcode_handlers.txt"
ida_auto.auto_wait()

def clean(ea):
    return ida_lines.tag_remove(idc.generate_disasm_line(ea, 0) or "")

def dispatch(opcode):
    ea = 0x62144
    trace = []
    for _ in range(32):
        if idc.print_insn_mnem(ea) != "CMP":
            return ea, trace
        imm = idc.get_operand_value(ea, 1)
        cset = ea + 8
        condition = idc.print_operand(cset, 1).upper()
        refs = list(idautils.DataRefsFrom(ea + 12))
        if not refs:
            refs = list(idautils.DataRefsFrom(ea + 4))
        if not refs:
            raise RuntimeError("no table ref at 0x%X" % ea)
        base = max(refs)
        if condition == "LT":
            flag = opcode < imm
        elif condition == "EQ":
            flag = opcode == imm
        elif condition == "LE":
            flag = opcode <= imm
        elif condition == "HI":
            flag = opcode > imm
        else:
            raise RuntimeError("condition %s at 0x%X" % (condition, ea))
        index = 1 if flag else 0
        target = ida_bytes.get_qword(base + 8 * index)
        trace.append((ea, imm, condition, flag, base, target))
        ea = target
    raise RuntimeError("dispatch depth")

with open(OUT, "w", encoding="utf-8") as out:
    handlers = {}
    for op in range(256):
        try:
            handler, trace = dispatch(op)
            handlers.setdefault(handler, []).append(op)
            out.write("op=%02X handler=0x%X trace=%s\n" % (
                op, handler,
                " -> ".join("0x%X(%s%02X)" %
                    (ea, "<" if flag else ">=", imm)
                    for ea, imm, cond, flag, base, target in trace)))
        except Exception as exc:
            out.write("op=%02X ERROR %r\n" % (op, exc))

    out.write("\n==== UNIQUE HANDLER WINDOWS ====\n")
    for handler in sorted(handlers):
        out.write("\n-- handler 0x%X ops=%s --\n" % (
            handler, ",".join("%02X" % x for x in handlers[handler])))
        ea = handler
        for _ in range(55):
            out.write("0x%X: %s\n" % (ea, clean(ea)))
            ea = idc.next_head(ea, ea + 0x20)
            if ea == idc.BADADDR:
                break

idc.qexit(0)
