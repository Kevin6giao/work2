# Recovery Script and Report Requirements

## Contents

1. Output layout
2. Recovery-script contract
3. Parser and algorithm design
4. Validation matrix
5. Report structure
6. Evidence ledger
7. Completion checklist

## 1. Output layout

Adapt names to the user's workspace rules. A typical research case layout is:

```text
temp/<case>/
  input/                 copied APK/DEX/SO artifacts
  extracted/             ZIP members and raw carriers
  intermediate/          ciphertext, config, decompressed containers
  recovered/             validated ELF and DEX outputs
  logs/                  inventory, hashes, parse and verification logs
  ida-or-tool-projects/   analysis databases when permitted

<workspace>/
  scripts/               final reusable recovery scripts
  reports/               Markdown reports
  jar/                   downloaded JAR dependencies
  auxiliary-tools/       other downloaded tools
```

Honor the user's containment rule. A packaged one-click distribution may use `一键还原/产物/<case contents>` so the script, input and every output remain portable as one directory. An explicit `-o` path overrides that default but still defines the sole extraction boundary.

## 2. Recovery-script contract

Each final script must:

- accept input and output paths as arguments;
- avoid fixed sample paths;
- discover architecture where possible;
- parse sizes and offsets from formats or proven metadata;
- derive keys from source bytes and configuration;
- reject out-of-range reads and impossible allocations;
- never execute recovered code;
- preserve input files;
- use binary-safe reads/writes;
- emit SHA-256 and byte lengths;
- distinguish warnings from fatal invariant failures;
- return a nonzero exit status on validation failure;
- support multiple records/DEX files when present;
- explain sample-dependent compatibility branches in logs.

Do not hard-code:

- absolute function addresses;
- ciphertext/config file offsets;
- final keys or permutation states;
- record counts, record lengths, or output sizes;
- one sample's class/method names as the parser's only route;
- one ABI's pointer size or relocation type.

Hard-coded values are acceptable only when they are proven format constants, such as standard ELF/DEX magic or an algorithm constant visible in the recovered routine. Comment the provenance.

## 3. Parser and algorithm design

Use separate components:

```text
inventory_input()
locate_carrier()
parse_container()
derive_key()
decrypt_record()
decompress_envelope()
reconstruct_elf_or_dex()
validate_output()
write_manifest()
```

Recommended binary helpers:

```text
read_u8(data, off)
read_u16le(data, off)
read_u32le(data, off)
read_u64le(data, off)
checked_slice(data, off, size)
checked_add(a, b, limit)
va_to_file_offset(elf, va)
```

Every parser should return both the decoded object and the new cursor/end offset. Assert that nested cursors close on the parent's declared boundary.

Keep the following byte arrays distinct:

- carrier bytes;
- original raw configuration;
- transformed parsing copy;
- derived key;
- initialized cipher state;
- ciphertext;
- decrypted prefix;
- plaintext suffix;
- decompressed container;
- reconstructed output.

Never reuse a mutable buffer for conceptually different stages unless the original bytes are also retained for validation.

### Intermediate manifest

Write JSON or another machine-readable manifest:

```json
{
  "input_sha256": "...",
  "architecture": "...",
  "containers": [
    {
      "source_offset": 0,
      "source_size": 0,
      "config_sha256": "...",
      "encrypted_size": 0,
      "decrypted_size": 0,
      "codec": "...",
      "output_path": "...",
      "output_sha256": "...",
      "validation": ["..."]
    }
  ]
}
```

Do not include a raw secret in normal logs when its hash and derivation provenance are sufficient. For a local educational report, include derived bytes only if the user explicitly needs them and exposure is appropriate.

## 4. Validation matrix

Use at least one check from each applicable row:

| Stage | Internal check | Independent check |
|---|---|---|
| Blob location | pointer/length consumer | next-object boundary or segment bound |
| Key derivation | instruction-equivalent test vector | second record/ABI consistency |
| Decryption | expected envelope fields | full downstream structural validity |
| Decompression | exact consumed/output lengths | another codec/parser implementation |
| ELF rebuild | private-loader write equivalence | standard ELF parser and disassembler |
| DEX rebuild | header/section/map invariants | independent DEX parser/disassembler |
| JNI mapping | `JNINativeMethod` triple | Java declaration and call site |
| VMP mapping | metadata/thunk/code lookup | decoded instruction/control-flow validity |

For a test vector, record:

```text
input hash
config hash
key-source hash
derived-key hash
ciphertext prefix hash
plaintext prefix hash
decompressed hash
final output hash
```

Hashing intermediate buffers makes the analysis reproducible without baking their contents into the generic algorithm.

## 5. Report structure

Use this order:

1. Scope, authorization, and static-only constraints.
2. Input inventory and hashes.
3. One-page end-to-end load chain.
4. Shell DEX and Android lifecycle entry.
5. Shell SO selection, extraction, and loading.
6. Embedded real-SO carrier and configuration structures.
7. Real-SO key derivation, cipher, compression, and private ELF format.
8. Real-SO mapping, relocations, permissions, and initialization.
9. Fixed JNI registration with exact names/descriptors.
10. DEX container and record structures.
11. DEX key derivation, cipher ranges, compression, and header restoration.
12. Android-version-specific DEX loading and class-loader merge order.
13. Real `Application` restoration.
14. Extracted/VMP method registration and call chain.
15. Interpreter-entry inputs or compiled-native mapping.
16. Recovery-script design and command examples.
17. Validation evidence and hashes.
18. Failed hypotheses, unresolved fields, and confidence.

For every custom structure include:

- packed byte diagram;
- field table with offset, width, endianness, and meaning;
- source/producer;
- consumer;
- boundary rule;
- whether the field is invariant or sample-dependent.

For every cryptographic or obfuscation transform include:

- complete inputs and where each comes from;
- key derivation before encryption/decryption;
- state initialization;
- exact loop order;
- integer widths;
- encrypted range;
- post-transform envelope;
- validation result.

Avoid presenting decompiler variable names as meaningful identifiers. Rename variables according to proven roles and state that names are analytical.

## 6. Evidence ledger

Maintain a table or CSV:

| ID | Claim | Artifact | Evidence location | Observation | Confidence | Validation |
|---|---|---|---|---|---|---|
| E001 | loader selects an ABI asset | shell DEX | method/call context | asset string chosen from ABI branch | high | matches ZIP inventory |
| E002 | blob uses modified permutation cipher | shell SO | KSA/PRGA routines | 256-byte S-box plus nonstandard update | high | envelope and ELF validate |

Confidence vocabulary:

- `proven`: byte-level evidence plus independent validation;
- `high`: complete static data flow, output validation pending or partial;
- `medium`: multiple consistent observations but an input/edge is unresolved;
- `low`: discovery hypothesis only;
- `unknown`: no defensible conclusion.

## 7. Completion checklist

- [ ] Original artifacts remain unchanged.
- [ ] All input and output hashes are recorded.
- [ ] APK extraction stayed inside the authorized case directory (the packaged default is `一键还原/产物`).
- [ ] No dynamic debugging or recovered-code execution occurred in static-only mode.
- [ ] Every custom structure has explicit packing, endianness, widths, and bounds.
- [ ] Every sample-dependent key/offset is discovered rather than embedded.
- [ ] Cipher variants include exact KSA/PRGA or round/state behavior.
- [ ] Decompression lengths close exactly.
- [ ] Recovered ELF passes segment/dynamic/relocation checks.
- [ ] Recovered DEX passes header/map/class/code checks.
- [ ] Native registration includes class, name, descriptor, and implementation source.
- [ ] Extracted method logic is not guessed.
- [ ] Failed hypotheses and unresolved fields are documented.
- [ ] The final script fails closed on malformed or ambiguous input.
- [ ] The report can be reproduced by another analyst from the supplied artifacts.
