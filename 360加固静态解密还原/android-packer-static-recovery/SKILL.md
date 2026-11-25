---
name: android-packer-static-recovery
description: Statically analyze and recover authorized protected Android APKs without device debugging, Frida, emulation, memory dumping, or executing recovered code. Use for APK/SO/DEX inventory, encrypted real-ELF reconstruction, qh-style real-DEX extraction, key-derivation and modified stream-cipher replay, lm/VMP opcode-table recovery, JNI RegisterNatives tracing, extracted-method restoration, fail-closed one-click recovery scripts, and reproducible reports. Also use when validating or extending the bundled one-click restore script for a newly observed protection variant.
---

# Android Packer Static Recovery

Recover protected Android code by replaying proven file transforms. Prefer the bundled deterministic script when the input matches its verified family profile; return to instruction-level static analysis when an invariant fails.

## Read required resources

Before analyzing an artifact, read [references/evidence-model.md](references/evidence-model.md) completely.

Before creating outputs or reports, read [references/deliverables.md](references/deliverables.md) completely.

Before running or changing the automation, read [references/automation-profile.md](references/automation-profile.md) completely.

## Preserve the static-only boundary

- Analyze only user-supplied or authorized artifacts.
- Do not use a device, Frida, Unidbg, emulation, ptrace, hooks, memory dumps, or recovered-code execution.
- Copy an APK into the designated case directory before parsing it; extract only below that directory. In the packaged one-click layout, use the script-local `产物` directory by default.
- Preserve originals and hash every input/output.
- Put downloaded JARs and auxiliary tools only in their designated directories.
- Never assume a reference APK is the unobfuscated original.
- Never guess extracted Java business logic.

## Choose the workflow

Use [scripts/one_click_restore.py](scripts/one_click_restore.py) when the APK matches the verified profile:

```text
python scripts/one_click_restore.py <input.apk> -o <authorized-case-directory>
```

Require exit code zero, `logs/manifest.json`, valid ELF/DEX outputs, table-permutation checks, and exact method-candidate closure.

Switch to research mode instead of weakening checks when the script reports a new carrier, cipher, compression envelope, container version, operand decoder, VM opcode, ambiguous selector, or variable-length class-data rewrite. Derive the new behavior from native instructions, guard it with structural predicates, and rerun old regression fixtures.

## Establish the load chain

1. Inventory ZIP entries, root DEX files, SO architectures, assets and binary carriers.
2. Parse the manifest and shell DEX lifecycle entry.
3. Trace ABI selection, SO extraction, copy verification and `System.load`.
4. Trace shell-SO decryption/private loading of the real SO.
5. Trace real-SO DEX recovery, class-loader insertion and real `Application` restoration.
6. Separate fixed shell JNI registration from per-class VMP registration.

Keep the proven order:

```text
APK -> shell DEX -> shell SO -> real SO -> real DEX
-> class loader -> RegisterNatives -> VMP thunk/interpreter
```

## Recover the real SO

1. Select candidates by parsed ELF class/machine, not filename.
2. Translate code VAs through `PT_LOAD`.
3. Recover ciphertext/config pointer-length pairs from the loader's instructions.
4. Rebuild the key from BM configuration bit-table parity.
5. Reproduce KSA and the exact modified PRGA.
6. Find the finite PRGA entry state only through zlib header, full decompression and declared length.
7. Decode the private container, restore detached program headers and validate the ELF.

Never embed the final key, carrier offsets, PRGA state, mask, block count or output length.

## Recover real DEX files

1. Compute the shell DEX logical end from `map_list`.
2. Cross-check the `qh` header, raw-configuration boundary, record count and all lengths.
3. Preserve original raw configuration for `makekey`; use its XOR copy only for parsing tags.
4. Derive the 16-byte key and header mask with exact 32-bit arithmetic.
5. Reset cipher state for every DEX record.
6. Decrypt only its declared encrypted prefix.
7. Select raw LZMA or raw/string mode only from closing envelope predicates.
8. Restore the header/string range, SHA-1 signature and Adler-32 checksum.
9. Validate magic, map list, sections, indices and integrity fields.

## Recover VMP tables and methods

Preserve ownership:

```text
shell DEX rawConfig  -> global table-key material
real DEX lm tail     -> encrypted opcode tables and method records
real SO              -> decryption, registration, thunk and interpreter logic
runtime heap         -> decrypted tables
```

For each real DEX:

1. Locate `lm` at `data_off + data_size`; validate version and lengths.
2. Apply the header-derived outer XOR to a copy.
3. Parse variable method records until the record-count field closes exactly.
4. Require the tail table length to be a multiple of 256.
5. Decrypt it using the derived global DEX key.
6. Require every row to be a complete `0..255` permutation.
7. Derive each method's base key from DEX/code-item metadata.
8. Enumerate selector and supported decoder modes over their proven finite domains.
9. Decode opcode, ordinary operand and reference-index units with distinct transforms.
10. Reject candidates on unknown opcode, width, register, DEX index, prototype or final-PC errors.
11. Require exactly one candidate.
12. Translate only VM handler semantics proven in the real SO.
13. Clear `ACC_NATIVE`, write the record's `code_off`, replace code units and repair integrity fields.

If a DEX has an opcode table but zero method records, export the table and do not create a redundant restored DEX.

## Extend handler coverage

For an unknown VM opcode:

1. Locate its real-SO dispatch target.
2. Recover instruction width and the decoder used by every operand.
3. Trace register, reference, field, method, type, branch, exception and return effects.
4. Map it to Dalvik only when full semantics and format agree.
5. Add a proven handler category and regression fixture.

Never use a known method's final Smali/code-unit array as the decoder implementation.

## Validate and report

Require:

- input/work-copy hashes match;
- exactly one supported real-SO carrier;
- decrypt/decompress/container boundaries close;
- every output passes independent ELF/DEX checks;
- every table row is a permutation;
- every VMP method has one selector candidate and valid indices/prototypes;
- a second run produces identical hashes;
- extracted APK data stays inside the designated case directory; for the packaged one-click script that directory is its local `产物` subtree.

Report where every byte/key input lives, how every key is derived, which constants are invariant, which VM handlers are proven, and which outputs are decrypted-only versus method-restored. Avoid public sample function addresses unless explicitly requested.

## Completion gate

Claim one-click recovery only when the bundled script succeeds from the original APK alone, contains no sample key/address or final-method-byte dependencies, matches independent baselines byte-for-byte, and fails closed on unsupported variants.
