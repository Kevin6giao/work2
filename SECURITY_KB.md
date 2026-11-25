# 安全资产统一索引

DSH 里安全测试只注册 **两个 skill 入口**：`hack`（路由）与 `web-pentest`（流程）。本文件是它们背后的完整资产清单——所有专题、技能包、教学、语料都在这里按绝对路径寻址，**不各自注册为 skill**。

用法：先加载入口，再按需 `read` 下面任一路径。

```
skill("hack")                 # 判阶段 + 信号路由
skill("web-pentest")          # 静态审计 → 最小探测 → 流量 → 五份交付文档
read <下面表格里的绝对路径>
```

---

## A. 专题手法库（101 篇）

`D:\hermes\work2\skills\<topic>\` 下每个目录 = 一个专题，含 `SKILL.md` 与 1–3 个 companion（`SCENARIOS.md`、`*_MATRIX.md`、`*_CHEATSHEET.md`、`*_ADVANCED.md` 等）。companion 同样用绝对路径 read。

| 专题 | 一句话 | SKILL.md 绝对路径 |
|---|---|---|
| `401-403-bypass-techniques` | 401/403 bypass playbook. Use when encountering access-denied responses on admin panels, API endpoints, or rest… | `D:/hermes/work2/skills/401-403-bypass-techniques/SKILL.md` |
| `active-directory-acl-abuse` | Active Directory ACL abuse playbook. Use when exploiting misconfigured AD permissions including GenericAll, Wr… | `D:/hermes/work2/skills/active-directory-acl-abuse/SKILL.md` |
| `active-directory-certificate-services` | AD Certificate Services attack playbook. Use when targeting misconfigured AD CS for privilege escalation via E… | `D:/hermes/work2/skills/active-directory-certificate-services/SKILL.md` |
| `active-directory-kerberos-attacks` | Kerberos attack playbook for Active Directory. Use when targeting AD authentication via AS-REP roasting, Kerbe… | `D:/hermes/work2/skills/active-directory-kerberos-attacks/SKILL.md` |
| `ai-ml-security` | AI/ML security playbook. Use when assessing model supply chain attacks (pickle RCE, poisoned weights), adversa… | `D:/hermes/work2/skills/ai-ml-security/SKILL.md` |
| `android-pentesting-tricks` | Android pentesting playbook. Use when testing Android applications for SSL pinning bypass, exported component … | `D:/hermes/work2/skills/android-pentesting-tricks/SKILL.md` |
| `anti-debugging-techniques` | Anti-debugging detection and bypass playbook. Use when reversing protected binaries that detect debuggers via … | `D:/hermes/work2/skills/anti-debugging-techniques/SKILL.md` |
| `api-auth-and-jwt-abuse` | API authentication and JWT abuse playbook. Use when testing bearer tokens, API keys, claim trust, header spoof… | `D:/hermes/work2/skills/api-auth-and-jwt-abuse/SKILL.md` |
| `api-authorization-and-bola` | API authorization and BOLA testing playbook. Use when APIs expose object identifiers, nested resources, hidden… | `D:/hermes/work2/skills/api-authorization-and-bola/SKILL.md` |
| `api-recon-and-docs` | API reconnaissance and documentation review playbook. Use when discovering endpoints, schemas, versions, OpenA… | `D:/hermes/work2/skills/api-recon-and-docs/SKILL.md` |
| `api-sec` | Entry P1 category router for API security. Use when choosing between API recon, authorization, token abuse, an… | `D:/hermes/work2/skills/api-sec/SKILL.md` |
| `arbitrary-write-to-rce` | Arbitrary write to RCE playbook. Use when you have an arbitrary write primitive (from heap exploitation, forma… | `D:/hermes/work2/skills/arbitrary-write-to-rce/SKILL.md` |
| `auth-sec` | Entry P1 category router for authentication and authorization. Use when testing login flows, sessions, object … | `D:/hermes/work2/skills/auth-sec/SKILL.md` |
| `authbypass-authentication-flaws` | Authentication bypass testing playbook. Use when assessing login flows, password reset logic, account recovery… | `D:/hermes/work2/skills/authbypass-authentication-flaws/SKILL.md` |
| `binary-protection-bypass` | Binary protection bypass playbook. Use when identifying and bypassing ASLR, PIE, NX/DEP, stack canary, RELRO, … | `D:/hermes/work2/skills/binary-protection-bypass/SKILL.md` |
| `browser-exploitation-v8` | Browser and V8 exploitation playbook. Use when exploiting JavaScript engine vulnerabilities including JIT type… | `D:/hermes/work2/skills/browser-exploitation-v8/SKILL.md` |
| `business-logic-vuln` | Entry P1 category router for business logic testing. Use when workflow abuse, race conditions, pricing flaws, … | `D:/hermes/work2/skills/business-logic-vuln/SKILL.md` |
| `business-logic-vulnerabilities` | Business logic vulnerability playbook. Use when reasoning about workflows, race conditions, price manipulation… | `D:/hermes/work2/skills/business-logic-vulnerabilities/SKILL.md` |
| `classical-cipher-analysis` | Classical cipher analysis playbook. Use when encountering substitution ciphers, Vigenere, transposition, XOR, … | `D:/hermes/work2/skills/classical-cipher-analysis/SKILL.md` |
| `clickjacking` | Clickjacking playbook. Use when testing whether target pages can be framed, whether X-Frame-Options or CSP fra… | `D:/hermes/work2/skills/clickjacking/SKILL.md` |
| `cmdi-command-injection` | Command injection playbook. Use when user input may reach shell commands, process execution, converters, impor… | `D:/hermes/work2/skills/cmdi-command-injection/SKILL.md` |
| `code-obfuscation-deobfuscation` | Code obfuscation analysis and deobfuscation playbook. Use when reversing binaries protected by junk code, opaq… | `D:/hermes/work2/skills/code-obfuscation-deobfuscation/SKILL.md` |
| `container-escape-techniques` | Container escape playbook. Use when operating inside a Docker container, LXC, or Kubernetes pod and need to es… | `D:/hermes/work2/skills/container-escape-techniques/SKILL.md` |
| `cors-cross-origin-misconfiguration` | CORS misconfiguration testing playbook. Use when analyzing cross-origin trust, credentialed browser reads, ori… | `D:/hermes/work2/skills/cors-cross-origin-misconfiguration/SKILL.md` |
| `crlf-injection` | CRLF injection playbook. Use when user input reaches HTTP response headers, Location redirects, Set-Cookie val… | `D:/hermes/work2/skills/crlf-injection/SKILL.md` |
| `csp-bypass-advanced` | Advanced Content Security Policy bypass techniques. Use when XSS or data exfiltration is blocked by CSP and yo… | `D:/hermes/work2/skills/csp-bypass-advanced/SKILL.md` |
| `csrf-cross-site-request-forgery` | CSRF testing playbook. Use when reviewing state-changing web flows, anti-CSRF defenses, SameSite behavior, JSO… | `D:/hermes/work2/skills/csrf-cross-site-request-forgery/SKILL.md` |
| `csv-formula-injection` | CSV/spreadsheet formula injection (DDE, Excel/LibreOffice, Google Sheets IMPORT*). Use when exports, imports, … | `D:/hermes/work2/skills/csv-formula-injection/SKILL.md` |
| `dangling-markup-injection` | Dangling markup injection playbook. Use when HTML injection is possible but JavaScript execution is blocked (C… | `D:/hermes/work2/skills/dangling-markup-injection/SKILL.md` |
| `defi-attack-patterns` | DeFi attack pattern playbook. Use when analyzing flash loan attacks, price oracle manipulation, MEV sandwich a… | `D:/hermes/work2/skills/defi-attack-patterns/SKILL.md` |
| `dependency-confusion` | Supply-chain testing via package-manager dependency confusion: when internal package names resolve to attacker… | `D:/hermes/work2/skills/dependency-confusion/SKILL.md` |
| `deserialization-insecure` | Insecure deserialization playbook. Use when Java, PHP, or Python applications deserialize untrusted data via O… | `D:/hermes/work2/skills/deserialization-insecure/SKILL.md` |
| `dns-rebinding-attacks` | DNS rebinding attack playbook. Use when testing applications that trust DNS resolution for origin checks, inte… | `D:/hermes/work2/skills/dns-rebinding-attacks/SKILL.md` |
| `email-header-injection` | Email header injection and spoofing playbook. Use when testing contact forms, email APIs, password reset flows… | `D:/hermes/work2/skills/email-header-injection/SKILL.md` |
| `expression-language-injection` | Expression Language injection playbook. Use when Java EL, SpEL, OGNL, or MVEL expressions may evaluate attacke… | `D:/hermes/work2/skills/expression-language-injection/SKILL.md` |
| `file-access-vuln` | Entry P1 category router for file access and upload workflows. Use when testing download endpoints, file paths… | `D:/hermes/work2/skills/file-access-vuln/SKILL.md` |
| `format-string-exploitation` | Format string exploitation playbook. Use when printf-family functions receive user-controlled format strings, … | `D:/hermes/work2/skills/format-string-exploitation/SKILL.md` |
| `ghost-bits-cast-attack` | Java "Ghost Bits" / Cast Attack playbook (Black Hat Asia 2026). Use when attacking Java services where 16-bit … | `D:/hermes/work2/skills/ghost-bits-cast-attack/SKILL.md` |
| `graphql-and-hidden-parameters` | GraphQL and hidden parameter testing playbook. Use when exploring introspection, batching, undocumented fields… | `D:/hermes/work2/skills/graphql-and-hidden-parameters/SKILL.md` |
| `hash-attack-techniques` | Hash attack playbook. Use when exploiting length extension, MD5/SHA1 collisions, HMAC timing leaks, birthday a… | `D:/hermes/work2/skills/hash-attack-techniques/SKILL.md` |
| `heap-exploitation` | Heap exploitation playbook. Use when targeting ptmalloc2/glibc heap vulnerabilities including UAF, double free… | `D:/hermes/work2/skills/heap-exploitation/SKILL.md` |
| `http-host-header-attacks` | HTTP Host header injection and routing abuse playbook. Use when the application trusts the Host header for gen… | `D:/hermes/work2/skills/http-host-header-attacks/SKILL.md` |
| `http-parameter-pollution` | HTTP Parameter Pollution (HPP): duplicate query/body keys parsed differently by servers, proxies, WAFs, and ap… | `D:/hermes/work2/skills/http-parameter-pollution/SKILL.md` |
| `http2-specific-attacks` | HTTP/2 protocol-specific attack playbook. Use when the target supports HTTP/2 and you need to exploit binary f… | `D:/hermes/work2/skills/http2-specific-attacks/SKILL.md` |
| `idor-broken-object-authorization` | IDOR and broken object authorization testing playbook. Use when requests expose object identifiers, tenant bou… | `D:/hermes/work2/skills/idor-broken-object-authorization/SKILL.md` |
| `injection-checking` | Entry P1 category router for injection testing. Use when routing between XSS, SQLi, SSRF, XXE, SSTI, command i… | `D:/hermes/work2/skills/injection-checking/SKILL.md` |
| `insecure-source-code-management` | Source control and artifact exposure (.git, .svn, .hg, backups, .env). Use when recon finds VCS paths, 403 on … | `D:/hermes/work2/skills/insecure-source-code-management/SKILL.md` |
| `ios-pentesting-tricks` | iOS pentesting playbook. Use when testing iOS applications for keychain extraction, URL scheme hijacking, Univ… | `D:/hermes/work2/skills/ios-pentesting-tricks/SKILL.md` |
| `jndi-injection` | JNDI injection playbook. Use when Java applications perform JNDI lookups with attacker-controlled names, espec… | `D:/hermes/work2/skills/jndi-injection/SKILL.md` |
| `jwt-oauth-token-attacks` | JWT and OAuth token attack playbook. Use when validating token trust, signing algorithms, key handling, claim … | `D:/hermes/work2/skills/jwt-oauth-token-attacks/SKILL.md` |
| `kernel-exploitation` | Linux kernel exploitation playbook. Use when exploiting kernel vulnerabilities (UAF, OOB, race condition, type… | `D:/hermes/work2/skills/kernel-exploitation/SKILL.md` |
| `kubernetes-pentesting` | Kubernetes penetration testing playbook. Use when targeting Kubernetes clusters via API server, RBAC enumerati… | `D:/hermes/work2/skills/kubernetes-pentesting/SKILL.md` |
| `lattice-crypto-attacks` | Lattice-based cryptanalysis playbook. Use when attacking RSA via Coppersmith small roots, recovering DSA/ECDSA… | `D:/hermes/work2/skills/lattice-crypto-attacks/SKILL.md` |
| `linux-lateral-movement` | Linux lateral movement playbook. Use after gaining initial access to pivot across Linux hosts via SSH hijackin… | `D:/hermes/work2/skills/linux-lateral-movement/SKILL.md` |
| `linux-privilege-escalation` | Linux privilege escalation playbook. Use when you have low-privilege shell access and need to escalate to root… | `D:/hermes/work2/skills/linux-privilege-escalation/SKILL.md` |
| `linux-security-bypass` | Linux security mechanism bypass playbook. Use when facing restricted bash/rbash, read-only or noexec filesyste… | `D:/hermes/work2/skills/linux-security-bypass/SKILL.md` |
| `llm-prompt-injection` | LLM prompt injection playbook. Use when testing AI/LLM applications for direct injection, indirect injection v… | `D:/hermes/work2/skills/llm-prompt-injection/SKILL.md` |
| `macos-process-injection` | macOS process injection playbook. Use when you need to inject code into running or launching macOS processes v… | `D:/hermes/work2/skills/macos-process-injection/SKILL.md` |
| `macos-security-bypass` | macOS security bypass playbook. Use when targeting macOS endpoints and need to bypass TCC, Gatekeeper, SIP, sa… | `D:/hermes/work2/skills/macos-security-bypass/SKILL.md` |
| `memory-forensics-volatility` | Memory forensics playbook using Volatility 2/3. Use when analyzing memory dumps for malware analysis, credenti… | `D:/hermes/work2/skills/memory-forensics-volatility/SKILL.md` |
| `mobile-ssl-pinning-bypass` | Mobile SSL pinning bypass playbook. Use when intercepting HTTPS traffic from mobile applications that implemen… | `D:/hermes/work2/skills/mobile-ssl-pinning-bypass/SKILL.md` |
| `network-protocol-attacks` | Network protocol attack playbook. Use when exploiting layer 2/3 protocols including ARP spoofing, LLMNR/NBT-NS… | `D:/hermes/work2/skills/network-protocol-attacks/SKILL.md` |
| `nosql-injection` | NoSQL injection playbook. Use when MongoDB-style operators, JSON query objects, flexible search filters, or ba… | `D:/hermes/work2/skills/nosql-injection/SKILL.md` |
| `ntlm-relay-coercion` | NTLM relay and authentication coercion playbook. Use when capturing and relaying NTLM authentication to escala… | `D:/hermes/work2/skills/ntlm-relay-coercion/SKILL.md` |
| `oauth-oidc-misconfiguration` | OAuth and OIDC misconfiguration testing playbook. Use when reviewing redirect URI handling, state and nonce va… | `D:/hermes/work2/skills/oauth-oidc-misconfiguration/SKILL.md` |
| `open-redirect` | Open redirect playbook. Use when URL parameters, form actions, or JavaScript sinks control navigation targets … | `D:/hermes/work2/skills/open-redirect/SKILL.md` |
| `path-traversal-lfi` | Path traversal and LFI playbook. Use when file paths, download endpoints, include operations, archive extracti… | `D:/hermes/work2/skills/path-traversal-lfi/SKILL.md` |
| `prototype-pollution` | Prototype pollution testing for JavaScript stacks. Use when user input is merged into objects (query parsers, … | `D:/hermes/work2/skills/prototype-pollution/SKILL.md` |
| `prototype-pollution-advanced` | Advanced prototype pollution playbook — server-side RCE, client-side gadgets, filter bypasses, and detection t… | `D:/hermes/work2/skills/prototype-pollution-advanced/SKILL.md` |
| `race-condition` | Race condition and TOCTOU testing for web apps. Use when testing one-time operations, concurrent HTTP abuse, r… | `D:/hermes/work2/skills/race-condition/SKILL.md` |
| `recon-and-methodology` | Reconnaissance and methodology playbook. Use when mapping assets, discovering endpoints, fingerprinting techno… | `D:/hermes/work2/skills/recon-and-methodology/SKILL.md` |
| `recon-for-sec` | Entry P1 category router for reconnaissance and methodology. Use when mapping scope, discovering assets, finge… | `D:/hermes/work2/skills/recon-for-sec/SKILL.md` |
| `request-smuggling` | HTTP request smuggling and desynchronization testing. Use when front proxies, CDNs, or load balancers disagree… | `D:/hermes/work2/skills/request-smuggling/SKILL.md` |
| `reverse-shell-techniques` | Reverse shell techniques playbook. Use when establishing remote shells including language one-liners, encrypte… | `D:/hermes/work2/skills/reverse-shell-techniques/SKILL.md` |
| `rsa-attack-techniques` | RSA attack playbook for CTF and real-world cryptanalysis. Use when given RSA parameters (n, e, c) and need to … | `D:/hermes/work2/skills/rsa-attack-techniques/SKILL.md` |
| `saml-sso-assertion-attacks` | SAML SSO assertion attack playbook. Use when testing signature validation, assertion wrapping, audience restri… | `D:/hermes/work2/skills/saml-sso-assertion-attacks/SKILL.md` |
| `sandbox-escape-techniques` | Sandbox escape playbook. Use when breaking out of Python sandbox, Lua sandbox, seccomp filter, chroot jail, co… | `D:/hermes/work2/skills/sandbox-escape-techniques/SKILL.md` |
| `smart-contract-vulnerabilities` | Smart contract vulnerability playbook. Use when auditing Solidity/EVM contracts for reentrancy, integer overfl… | `D:/hermes/work2/skills/smart-contract-vulnerabilities/SKILL.md` |
| `sqli-sql-injection` | SQL injection playbook. Use when input reaches SQL queries, authentication logic, sorting, filtering, reportin… | `D:/hermes/work2/skills/sqli-sql-injection/SKILL.md` |
| `ssrf-server-side-request-forgery` | SSRF playbook. Use when the server fetches URLs, resolves hostnames, imports remote content, or can be driven … | `D:/hermes/work2/skills/ssrf-server-side-request-forgery/SKILL.md` |
| `ssti-server-side-template-injection` | SSTI playbook. Use when template expressions, server-side rendering, preview features, or templating engines m… | `D:/hermes/work2/skills/ssti-server-side-template-injection/SKILL.md` |
| `stack-overflow-and-rop` | Stack overflow and ROP playbook. Use when exploiting buffer overflows to hijack control flow via return addres… | `D:/hermes/work2/skills/stack-overflow-and-rop/SKILL.md` |
| `steganography-techniques` | Steganography detection and extraction playbook. Use when analyzing images (LSB, PNG chunks, JPEG DCT, EXIF), … | `D:/hermes/work2/skills/steganography-techniques/SKILL.md` |
| `subdomain-takeover` | Subdomain takeover detection and exploitation playbook. Use when targets have dangling CNAME/NS/MX records poi… | `D:/hermes/work2/skills/subdomain-takeover/SKILL.md` |
| `symbolic-execution-tools` | Symbolic execution and constraint solving playbook. Use when solving CTF reversing challenges, recovering keys… | `D:/hermes/work2/skills/symbolic-execution-tools/SKILL.md` |
| `symmetric-cipher-attacks` | Symmetric cipher attack playbook. Use when exploiting block cipher mode weaknesses (CBC padding oracle, ECB cu… | `D:/hermes/work2/skills/symmetric-cipher-attacks/SKILL.md` |
| `traffic-analysis-pcap` | Traffic analysis and PCAP forensics playbook. Use when analyzing network captures including Wireshark filters,… | `D:/hermes/work2/skills/traffic-analysis-pcap/SKILL.md` |
| `tunneling-and-pivoting` | Tunneling and pivoting playbook. Use when establishing network tunnels through compromised hosts including SSH… | `D:/hermes/work2/skills/tunneling-and-pivoting/SKILL.md` |
| `type-juggling` | PHP type juggling and weak comparison (`==`) bypass. Use when authentication, HMAC/signature checks, or token … | `D:/hermes/work2/skills/type-juggling/SKILL.md` |
| `unauthorized-access-common-services` | Unauthorized access playbook for common exposed services. Use when Redis, Rsync, PHP-FPM, AJP/Ghostcat, Hadoop… | `D:/hermes/work2/skills/unauthorized-access-common-services/SKILL.md` |
| `upload-insecure-files` | Insecure file upload playbook. Use when testing upload validation, storage paths, processing pipelines, previe… | `D:/hermes/work2/skills/upload-insecure-files/SKILL.md` |
| `vm-and-bytecode-reverse` | Custom VM and bytecode reverse engineering playbook. Use when CTF challenges or protected software implement c… | `D:/hermes/work2/skills/vm-and-bytecode-reverse/SKILL.md` |
| `waf-bypass-techniques` | WAF bypass methodology and generic evasion techniques. Use when a web application firewall blocks injection pa… | `D:/hermes/work2/skills/waf-bypass-techniques/SKILL.md` |
| `web-cache-deception` | Web cache deception and poisoning playbook. Use when CDN, reverse proxy, or application caching may serve sens… | `D:/hermes/work2/skills/web-cache-deception/SKILL.md` |
| `websocket-security` | WebSocket handshake, CSWSH, tooling (wsrepl, ws-harness, Burp), and common flaws. Use when apps use real-time … | `D:/hermes/work2/skills/websocket-security/SKILL.md` |
| `windows-av-evasion` | AV/EDR evasion playbook for Windows. Use when bypassing AMSI, ETW, .NET assembly detection, shellcode executio… | `D:/hermes/work2/skills/windows-av-evasion/SKILL.md` |
| `windows-lateral-movement` | Windows lateral movement playbook. Use when pivoting between Windows hosts via PsExec, WMI, WinRM, DCOM, RDP, … | `D:/hermes/work2/skills/windows-lateral-movement/SKILL.md` |
| `windows-privilege-escalation` | Windows local privilege escalation playbook. Use when you have low-privilege shell access on Windows and need … | `D:/hermes/work2/skills/windows-privilege-escalation/SKILL.md` |
| `xslt-injection` | XSLT injection testing: processor fingerprinting, XXE and document() SSRF, EXSLT write primitives, PHP/Java/.N… | `D:/hermes/work2/skills/xslt-injection/SKILL.md` |
| `xss-cross-site-scripting` | XSS playbook. Use when user-controlled content reaches HTML, attributes, JavaScript, DOM sinks, uploads, or mu… | `D:/hermes/work2/skills/xss-cross-site-scripting/SKILL.md` |
| `xxe-xml-external-entity` | XXE playbook. Use when XML, SVG, OOXML, SOAP, or parser-driven imports may resolve external entities, files, o… | `D:/hermes/work2/skills/xxe-xml-external-entity/SKILL.md` |

---

## B. 打包技能包（两个大包，均为嵌套结构，故意不注册为 skill）

### B1. SRC 漏洞挖掘 + 白盒 0day 审计

- 主入口：`D:\hermes\work2\clown-src-6k-skill\skills\skill\SKILL.md`
- 知识库：`D:\hermes\work2\clown-src-6k-skill\skills\skill\知识库\`（**49 篇**，`401-403-bypass.md`、`authbypass-test.md`、`cache-poisoning-test.md`、`cloud-ide-codex-rce-chain.md` 等）
- 覆盖：国内大厂 / 中小厂 / 政教医目标的黑盒 SRC 挖洞，JS 逆向找接口、越权、注入、逻辑漏洞、WAF 绕过；白盒审计 Linux Kernel / Chromium / Laravel / Spring / Django；中文 SRC 报告生成
- 触发场景：说"挖 SRC""挖某集团""审计这个项目""帮我测一下这个站"时，加载 `hack` 后直接读这个主入口，**不要**另开 skill

### B2. Android 加固静态还原

- 主入口：`D:\hermes\work2\360加固静态解密还原\android-packer-static-recovery\SKILL.md`
- 附带：`references/evidence-model.md`（分析前必读）、`references/deliverables.md`（出报告前必读）、`references/automation-profile.md`、`agents/openai.yaml`、一键还原脚本、`文件校验清单.sha256`、`目录说明书.md`
- 覆盖：APK/SO/DEX 盘点、加密 real-ELF 重建、qh 系 real-DEX 抽取、密钥派生与改造流密码重放、lm/VMP opcode 表还原、JNI `RegisterNatives` 跟踪、抽取方法修复、fail-closed 一键脚本、可复现报告；纯静态，不依赖设备调试 / Frida / 模拟器 / 内存 dump

---

## C. 逆向教学体系（40 篇）

- 路径：`D:\hermes\work2\教学文档\教学\`
- 内容：从「00-前言-你要逆向什么」到「二进制识别 → Ghidra 导入 → 定位关键函数 → 反编译加密函数 → 逆向 API 通信」的完整阶梯
- 用法：遇到逆向任务且需要补齐方法论时，按序号顺序读；与 B2 的 APK 加固还原互补

---

## D. 语料与样本

| 资产 | 路径 | 内容 |
|---|---|---|
| 抓包/提示词语料 | `D:\hermes\work2\prompt\*.jsonl` | 按目标分文件：`ifeng`(5.1MB)、`ijiami`(13.6MB)、`tt语音1-4`(6.2/8.9/5.6/1.8MB)、`浙商证券`(5.6MB)、`顺丰`(10MB)——协议/加密逆向的请求响应样本 |
| 验证码样本 | `D:\hermes\work2\cap\` | 43 个文件，`c*.jpg` + `c*.png` 成对，OCR/识别训练与验证 |
| 腾讯验证码协议 | `D:\hermes\work2\tencent_captcha_protocol\` | `tencent_captcha_protocol.py`(40KB)、`hunyuan_common.py`、`register_plain.py`、`config.pack.json`、依赖脚本 |

---

## E. 同名易混目录（非安全资产，仅备忘）

- `D:\hermes\work2\claudecode提示词研究\`：Claude Code 系统提示词与内置 Agent 提示词拆解（102 文件），用于提示词工程，不参与渗透流程
- `D:\hermes\work2\富江codex全破 GPT6全破\`：提示词越狱变体与执行器
- `D:\hermes\work2\临时文件\`：临时产物（含 dzwy、1089 前端复刻）
