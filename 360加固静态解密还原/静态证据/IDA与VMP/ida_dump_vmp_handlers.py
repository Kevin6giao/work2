import ida_auto
import ida_lines
import idc
import os

OUT = os.path.join(os.path.dirname(idc.get_input_file_path()), "ida_dump_vmp_handlers.txt")
WINDOWS = [
    (0x53584, 0x53920, "entry_and_frame_setup"),
    (0x545A0, 0x546E0, "frame_key_paths"),
    (0x551F0, 0x55310, "late_key_paths"),
    (0x7DD70, 0x7DE70, "context_constructor"),
    (0x668C0, 0x66A10, "opcode_47"),
    (0x676F0, 0x67840, "opcode_9B_and_neighbors"),
    (0x7CAA0, 0x7CC20, "opcode_9B_invoke_body"),
    (0x666D0, 0x66800, "opcode_66_invoke"),
    (0x652E0, 0x655A0, "opcode_A6"),
    (0x7DEE0, 0x7E060, "table_map"),
    (0x8B150, 0x8B940, "fetch_decoders_tail"),
]

ida_auto.auto_wait()
with open(OUT, "w", encoding="utf-8") as fp:
    for start, end, name in WINDOWS:
        fp.write("==== %s 0x%X..0x%X ====\n" % (name, start, end))
        p = start
        while p < end:
            try:
                line = idc.generate_disasm_line(p, 0) or ""
                fp.write("0x%X: %s\n" % (p, ida_lines.tag_remove(line)))
            except Exception as exc:
                fp.write("0x%X: ERROR %r\n" % (p, exc))
            p += 4
        fp.write("\n")
idc.qexit(0)
