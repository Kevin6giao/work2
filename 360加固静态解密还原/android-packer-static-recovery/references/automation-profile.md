# One-Click Automation Profile

## Contents

1. Purpose
2. Inputs and outputs
3. Supported family
4. Discovery rules
5. VMP contract
6. Failure modes
7. Regression

## 1. Purpose

Use `scripts/one_click_restore.py` only as deterministic replay of algorithms already proven by static native analysis. It uses the Python standard library and never loads recovered code. It is not a universal unpacker.

## 2. Inputs and outputs

```text
one_click_restore.py <authorized.apk> [-o <case-directory>]

input/                  hashed APK working copy
extracted/              selected DEX, SO and identity entries
recovered/so/           reconstructed real AArch64 ELF
recovered/dex/          decrypted DEX and actually patched VMP DEX
recovered/vmp/          full/selected opcode tables
logs/manifest.json      provenance and hashes
静态还原结果.md           human-readable report
```

When `-o` is omitted, keep every generated file under the script-local `产物` directory. If it already exists, create a timestamped sibling. When `-o` is present, keep every generated file below that explicit case directory.

## 3. Supported family

Require:

- ELF64 little-endian AArch64 shell carrier;
- the proven instruction-derived BM ciphertext/config pattern;
- parity-derived BM key, standard KSA and verified modified PRGA;
- size-prefixed zlib plus private ELF with detached program headers;
- shell DEX `qh` raw configuration and encrypted records;
- verified `makekey`, per-record cipher reset and header transform;
- 13-byte raw LZMA1 or supported raw/string branch;
- optional `lm` records and `N × 256` encrypted opcode tables.

Discover offsets, lengths, keys, masks, counts, sizes, table rows, selectors, method keys, indices and code offsets from the input.

## 4. Discovery rules

### APK

Reject unsafe ZIP paths. Extract only root `classes*.dex`, SO files and the identity asset needed for provenance.

### Real SO

Require one AArch64 candidate whose instruction-derived ciphertext/config ranges close against BM self-length. Accept a PRGA state only when zlib and output length validate. Restore detached headers before validating `PT_LOAD`.

### Real DEX

Derive logical end from `map_list`. Cross-check the qh raw-configuration length with the last valid entry. Reset the cipher per record and select compression by envelope invariants.

### VMP

Read `lm` from `data_off + data_size`. Interpret `table[row][decoded_low]` as an internal VM opcode, not automatically a Dalvik opcode.

## 5. VMP contract

Current proven categories are static/super/virtual/direct invoke, static field read, move-result-object, check-cast, object field write, new-instance and return-void.

Enumerate selector `0..255` and supported unit-decoder modes. Reject unknown opcodes, invalid widths, register/index overflow, invoke/prototype mismatch and nonterminal return. Require one candidate. Do not hard-code a final method code-unit array.

## 6. Failure modes

Fail closed on unsafe ZIP members, malformed ELF/DEX ranges, zero/multiple carriers, unmatched BM/qh lengths, no valid PRGA/decompression result, unsupported LZMA properties, bad DEX integrity, malformed lm data, non-permutation tables, unknown VM opcodes, ambiguous selectors or changing class-data serialization length.

Never bypass failure with magic searches or known output bytes.

## 7. Regression

1. Compile syntax without leaving bytecode beside the script.
2. Run from the original APK into a fresh case directory; test the packaged copy once without `-o` to verify script-local output containment.
3. Compare real SO, decrypted DEX and method-restored DEX byte-for-byte with independent baselines.
4. Verify hashes, ELF headers, DEX integrity, table permutations and selector uniqueness.
5. Repeat into a new case and require deterministic output hashes.
6. Confirm all generated files stay inside the selected case directory and no unintended files appear beside it.
