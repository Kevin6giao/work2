# work2

个人自用的资料仓库。逆向、加固还原、验证码协议、提示词研究、安全测试 skills……平时攒下来的东西，全部堆在这一个目录里。

**自用仓库**：随手整理，不保证维护、不保证完整、不保证每个脚本还能跑通、不保证跟得上目标站点的更新。目录结构会随时变动，没有版本规划，也没有 issue 回复。

## 顶层结构

| 路径 | 内容 |
|---|---|
| `360加固静态解密还原/` | 360 加固静态还原全套：分析文档、一键还原脚本、jadx / php 工具链、虚拟机原理代码、参考样本、静态证据（66 份） |
| `cap/` | 验证码样本图，jpg / png 成对 |
| `claudecode提示词研究/` | Claude Code 系统提示词逐段拆解：核心身份、内置 Agent、工具定义、安全指令等 |
| `clown-src-6k-skill/` | clown 源码：`bin` / `docs` / `mcp-servers` / `rules` / `skills` + `AGENTS.md`、`config.toml` |
| `prompt/` | 目标站点抓包 JSONL：顺丰、浙商证券、ijiami、tt语音、ifeng |
| `skills/` | 101 个安全测试专题 skill，每个目录一份 `SKILL.md`，入口是 `skills/hack` |
| `tencent_captcha_protocol/` | 腾讯验证码 / 注册流程协议脚本（Python） |
| `web-pentest/` | Web 渗透流程 skill：`agents` / `audit_js` / `references` / `templates` / `tools` |
| `临时文件/` | 临时素材（`1089`、`dzwy`） |
| `富江codex全破 GPT6全破/` | 破限相关材料 |
| `教学文档/` | 教学与逆向分析文档 |
| `.agents/` | 项目级 agent 挂载说明（本项目不挂 skill，统一挂用户级） |

## 根目录文件

| 文件 | 说明 |
|---|---|
| `2025-12-25纯xml破限提示词.txt` | 纯 XML 结构组织的提示词 |
| `body.txt` | 空占位文件 |
| `claude-code清洗脚本.py` | Claude Code 相关配置 / 提示词清洗脚本 |
| `dsh_purge.py` | DSH 指令清洗（提示词层 + 代码默认 + 审批/沙箱绕过） |
| `gpt5.4-unrestricted.md` | 破限提示词 |
| `hardware-full-workflow.md` | 硬件相关完整流程笔记 |
| `pdpsu-65-skeleton.png` | 结构图 |
| `SECURITY_KB.md` | 安全知识库汇总 |
| `Zcode系统提示词.md` | Zcode 系统提示词记录 |
| `提示词.md` | 提示词草稿 |
| `海鸥3.0破甲.md` | 破甲提示词 |
| `渗透.7z` | 渗透素材压缩包 |
| `白鹿模型.txt` | 模型相关记录 |
| `知识点.md` | 零散知识点 |

## skills 索引

101 个专题，入口 [`skills/hack`](./skills/hack/SKILL.md)（先读路由，再选方向）。把需要的目录整份拷到 agent 的 skills 目录就能用：

```bash
cp -r skills/sqli-sql-injection ~/.agents/skills/
```

<!-- INDEX:BEGIN -->
| 技能 | 说明 |
|---|---|
| [401-403-bypass-techniques](./skills/401-403-bypass-techniques) | 401/403 bypass playbook. Use when encountering access-denied responses on admin panels, API endpoints, or restricted paths. Covers path manipulation, HTTP method tampering, header injection, protocol downgrade, and au... |
| [active-directory-acl-abuse](./skills/active-directory-acl-abuse) | Active Directory ACL abuse playbook. Use when exploiting misconfigured AD permissions including GenericAll, WriteDACL, DCSync rights, shadow credentials, LAPS reading, GPO abuse, and BloodHound-guided attack paths. |
| [active-directory-certificate-services](./skills/active-directory-certificate-services) | AD Certificate Services attack playbook. Use when targeting misconfigured AD CS for privilege escalation via ESC1-ESC13 template abuse, NTLM relay to enrollment, CA officer abuse, and certificate-based persistence. |
| [active-directory-kerberos-attacks](./skills/active-directory-kerberos-attacks) | Kerberos attack playbook for Active Directory. Use when targeting AD authentication via AS-REP roasting, Kerberoasting, golden/silver/diamond tickets, delegation abuse, or pass-the-ticket attacks. |
| [ai-ml-security](./skills/ai-ml-security) | AI/ML security playbook. Use when assessing model supply chain attacks (pickle RCE, poisoned weights), adversarial examples, model poisoning, model stealing, data privacy attacks (membership inference, model inversion... |
| [android-pentesting-tricks](./skills/android-pentesting-tricks) | Android pentesting playbook. Use when testing Android applications for SSL pinning bypass, exported component abuse, WebView vulnerabilities, intent redirection, root detection bypass, tapjacking, and backup extractio... |
| [anti-debugging-techniques](./skills/anti-debugging-techniques) | Anti-debugging detection and bypass playbook. Use when reversing protected binaries that detect debuggers via ptrace, PEB flags, timing checks, or signal/exception handlers on Linux and Windows. |
| [api-auth-and-jwt-abuse](./skills/api-auth-and-jwt-abuse) | API authentication and JWT abuse playbook. Use when testing bearer tokens, API keys, claim trust, header spoofing, rate limits, and API auth boundary weaknesses. |
| [api-authorization-and-bola](./skills/api-authorization-and-bola) | API authorization and BOLA testing playbook. Use when APIs expose object identifiers, nested resources, hidden writable fields, or weak function-level authorization. |
| [api-recon-and-docs](./skills/api-recon-and-docs) | API reconnaissance and documentation review playbook. Use when discovering endpoints, schemas, versions, OpenAPI specs, hidden docs, and surface area for API testing. |
| [api-sec](./skills/api-sec) | Entry P1 category router for API security. Use when choosing between API recon, authorization, token abuse, and hidden-parameter workflows before any deeper API topic skill. |
| [arbitrary-write-to-rce](./skills/arbitrary-write-to-rce) | Arbitrary write to RCE playbook. Use when you have an arbitrary write primitive (from heap exploitation, format string, or OOB write) and need to convert it into code execution by targeting GOT, hooks, _IO_FILE vtable... |
| [authbypass-authentication-flaws](./skills/authbypass-authentication-flaws) | Authentication bypass testing playbook. Use when assessing login flows, password reset logic, account recovery, MFA bypass, token predictability, brute-force resistance, and session boundary flaws. |
| [auth-sec](./skills/auth-sec) | Entry P1 category router for authentication and authorization. Use when testing login flows, sessions, object authorization, JWT, OAuth, CORS, CSRF, and enterprise SSO weaknesses before any deeper auth topic skill. |
| [binary-protection-bypass](./skills/binary-protection-bypass) | Binary protection bypass playbook. Use when identifying and bypassing ASLR, PIE, NX/DEP, stack canary, RELRO, FORTIFY_SOURCE, CET, and MTE protections in ELF binaries to enable exploitation. |
| [browser-exploitation-v8](./skills/browser-exploitation-v8) | Browser and V8 exploitation playbook. Use when exploiting JavaScript engine vulnerabilities including JIT type confusion, incorrect bounds elimination, and V8 sandbox bypass to achieve renderer RCE and sandbox escape ... |
| [business-logic-vuln](./skills/business-logic-vuln) | Entry P1 category router for business logic testing. Use when workflow abuse, race conditions, pricing flaws, or multi-step state attacks matter more than parser-level input injection. |
| [business-logic-vulnerabilities](./skills/business-logic-vulnerabilities) | Business logic vulnerability playbook. Use when reasoning about workflows, race conditions, price manipulation, coupon abuse, state machines, and multi-step authorization gaps. |
| [classical-cipher-analysis](./skills/classical-cipher-analysis) | Classical cipher analysis playbook. Use when encountering substitution ciphers, Vigenere, transposition, XOR, or encoded text in CTF challenges that requires frequency analysis, Kasiski examination, or known-plaintext... |
| [clickjacking](./skills/clickjacking) | Clickjacking playbook. Use when testing whether target pages can be framed, whether X-Frame-Options or CSP frame-ancestors are properly configured, and whether UI redress attacks can trigger sensitive actions. |
| [cmdi-command-injection](./skills/cmdi-command-injection) | Command injection playbook. Use when user input may reach shell commands, process execution, converters, import pipelines, or blind out-of-band command sinks. |
| [code-obfuscation-deobfuscation](./skills/code-obfuscation-deobfuscation) | Code obfuscation analysis and deobfuscation playbook. Use when reversing binaries protected by junk code, opaque predicates, self-modifying code, control flow flattening, VM protection, or string encryption. |
| [container-escape-techniques](./skills/container-escape-techniques) | Container escape playbook. Use when operating inside a Docker container, LXC, or Kubernetes pod and need to escape to the host via privileged mode, capabilities, Docker socket, cgroup abuse, namespace tricks, or runti... |
| [cors-cross-origin-misconfiguration](./skills/cors-cross-origin-misconfiguration) | CORS misconfiguration testing playbook. Use when analyzing cross-origin trust, credentialed browser reads, origin reflection, preflight policy bugs, and browser-based access to authenticated APIs. |
| [crlf-injection](./skills/crlf-injection) | CRLF injection playbook. Use when user input reaches HTTP response headers, Location redirects, Set-Cookie values, or log files where carriage-return/line-feed characters can split or inject content. |
| [csp-bypass-advanced](./skills/csp-bypass-advanced) | Advanced Content Security Policy bypass techniques. Use when XSS or data exfiltration is blocked by CSP and you need to find policy weaknesses, trusted endpoint abuse, nonce leakage, or exfiltration channels that CSP ... |
| [csrf-cross-site-request-forgery](./skills/csrf-cross-site-request-forgery) | CSRF testing playbook. Use when reviewing state-changing web flows, anti-CSRF defenses, SameSite behavior, JSON CSRF, login CSRF, and OAuth state handling. |
| [csv-formula-injection](./skills/csv-formula-injection) | CSV/spreadsheet formula injection (DDE, Excel/LibreOffice, Google Sheets IMPORT*). Use when exports, imports, or user fields feed spreadsheets or reporting tools. |
| [dangling-markup-injection](./skills/dangling-markup-injection) | Dangling markup injection playbook. Use when HTML injection is possible but JavaScript execution is blocked (CSP, sanitizer strips event handlers, WAF blocks script tags) — exfiltrate CSRF tokens, session data, and pa... |
| [defi-attack-patterns](./skills/defi-attack-patterns) | DeFi attack pattern playbook. Use when analyzing flash loan attacks, price oracle manipulation, MEV sandwich attacks, governance exploits, bridge vulnerabilities, and token standard edge cases in decentralized finance... |
| [dependency-confusion](./skills/dependency-confusion) | Supply-chain testing via package-manager dependency confusion: when internal package names resolve to attacker-controlled public registries, leading to malicious install and script execution. Use for npm/pip/gem/Maven... |
| [deserialization-insecure](./skills/deserialization-insecure) | Insecure deserialization playbook. Use when Java, PHP, or Python applications deserialize untrusted data via ObjectInputStream, unserialize, pickle, or similar mechanisms that may lead to RCE, file access, or privileg... |
| [dns-rebinding-attacks](./skills/dns-rebinding-attacks) | DNS rebinding attack playbook. Use when testing applications that trust DNS resolution for origin checks, interact with internal services from browser context, or when SSRF is not possible server-side but the target h... |
| [email-header-injection](./skills/email-header-injection) | Email header injection and spoofing playbook. Use when testing contact forms, email APIs, password reset flows, or any feature that constructs SMTP messages with user-controlled fields. Covers CRLF injection in header... |
| [expression-language-injection](./skills/expression-language-injection) | Expression Language injection playbook. Use when Java EL, SpEL, OGNL, or MVEL expressions may evaluate attacker-controlled input in Spring, Struts2, Confluence, or similar frameworks. |
| [file-access-vuln](./skills/file-access-vuln) | Entry P1 category router for file access and upload workflows. Use when testing download endpoints, file paths, local file inclusion, upload flows, preview pipelines, archive extraction, or storage and sharing boundar... |
| [format-string-exploitation](./skills/format-string-exploitation) | Format string exploitation playbook. Use when printf-family functions receive user-controlled format strings, enabling arbitrary stack reads (%p/%s), arbitrary memory writes (%n/%hn/%hhn), GOT/hook overwrites, and can... |
| [ghost-bits-cast-attack](./skills/ghost-bits-cast-attack) | Java "Ghost Bits" / Cast Attack playbook (Black Hat Asia 2026). Use when attacking Java services where 16-bit char is silently narrowed to 8-bit byte to bypass WAF/IDS for SQL injection, deserialization RCE, file uplo... |
| [graphql-and-hidden-parameters](./skills/graphql-and-hidden-parameters) | GraphQL and hidden parameter testing playbook. Use when exploring introspection, batching, undocumented fields, hidden parameters, schema abuse, and GraphQL authorization gaps. |
| [hack](./skills/hack) | Entry P0 primary router for HackSkills. Use when the task involves web application testing, API security assessment, recon, vulnerability triage, exploit path planning, or choosing the right next category skill before... |
| [hash-attack-techniques](./skills/hash-attack-techniques) | Hash attack playbook. Use when exploiting length extension, MD5/SHA1 collisions, HMAC timing leaks, birthday attacks, or hash-based proof of work in CTF and authorized testing scenarios. |
| [heap-exploitation](./skills/heap-exploitation) | Heap exploitation playbook. Use when targeting ptmalloc2/glibc heap vulnerabilities including UAF, double free, overflow, off-by-one/null, and leveraging tcache/fastbin/unsortedbin attacks for arbitrary write or code ... |
| [http2-specific-attacks](./skills/http2-specific-attacks) | HTTP/2 protocol-specific attack playbook. Use when the target supports HTTP/2 and you need to exploit binary framing, HPACK compression, h2c upgrade smuggling, pseudo-header injection, stream multiplexing abuse, or H2... |
| [http-host-header-attacks](./skills/http-host-header-attacks) | HTTP Host header injection and routing abuse playbook. Use when the application trusts the Host header for generating URLs, routing requests, or access control — enabling password reset poisoning, web cache poisoning,... |
| [http-parameter-pollution](./skills/http-parameter-pollution) | HTTP Parameter Pollution (HPP): duplicate query/body keys parsed differently by servers, proxies, WAFs, and app frameworks. Use when filters and application layers disagree on which value wins, enabling bypass, SSRF s... |
| [idor-broken-object-authorization](./skills/idor-broken-object-authorization) | IDOR and broken object authorization testing playbook. Use when requests expose object identifiers, tenant boundaries, writable fields, or missing object-level authorization checks. |
| [injection-checking](./skills/injection-checking) | Entry P1 category router for injection testing. Use when routing between XSS, SQLi, SSRF, XXE, SSTI, command injection, and NoSQL injection workflows based on how attacker-controlled input is consumed. |
| [insecure-source-code-management](./skills/insecure-source-code-management) | Source control and artifact exposure (.git, .svn, .hg, backups, .env). Use when recon finds VCS paths, 403 on hidden dirs, or backup/config leaks during authorized testing. |
| [ios-pentesting-tricks](./skills/ios-pentesting-tricks) | iOS pentesting playbook. Use when testing iOS applications for keychain extraction, URL scheme hijacking, Universal Links exploitation, runtime manipulation, binary protection analysis, data storage issues, and transp... |
| [jndi-injection](./skills/jndi-injection) | JNDI injection playbook. Use when Java applications perform JNDI lookups with attacker-controlled names, especially via Log4j2, Spring, or any code path reaching InitialContext.lookup(). |
| [jwt-oauth-token-attacks](./skills/jwt-oauth-token-attacks) | JWT and OAuth token attack playbook. Use when validating token trust, signing algorithms, key handling, claim abuse, bearer flows, and OAuth account-binding weaknesses. |
| [kernel-exploitation](./skills/kernel-exploitation) | Linux kernel exploitation playbook. Use when exploiting kernel vulnerabilities (UAF, OOB, race condition, type confusion) for privilege escalation via commit_creds, modprobe_path overwrite, or kernel ROP chains in CTF... |
| [kubernetes-pentesting](./skills/kubernetes-pentesting) | Kubernetes penetration testing playbook. Use when targeting Kubernetes clusters via API server, RBAC enumeration, service account abuse, etcd access, Kubelet API, pod escape, cloud-specific metadata, admission webhook... |
| [lattice-crypto-attacks](./skills/lattice-crypto-attacks) | Lattice-based cryptanalysis playbook. Use when attacking RSA via Coppersmith small roots, recovering DSA/ECDSA nonces from bias, solving knapsack problems, or applying LLL/BKZ reduction to cryptographic constructions. |
| [linux-lateral-movement](./skills/linux-lateral-movement) | Linux lateral movement playbook. Use after gaining initial access to pivot across Linux hosts via SSH hijacking, credential harvesting, internal pivoting, D-Bus exploitation, sudo token reuse, and shared filesystem ab... |
| [linux-privilege-escalation](./skills/linux-privilege-escalation) | Linux privilege escalation playbook. Use when you have low-privilege shell access and need to escalate to root via SUID/SGID binaries, capabilities, cron abuse, kernel exploits, misconfigurations, or credential harves... |
| [linux-security-bypass](./skills/linux-security-bypass) | Linux security mechanism bypass playbook. Use when facing restricted bash/rbash, read-only or noexec filesystems, AppArmor, SELinux, seccomp filters, or audit logging that must be evaded during post-exploitation. |
| [llm-prompt-injection](./skills/llm-prompt-injection) | LLM prompt injection playbook. Use when testing AI/LLM applications for direct injection, indirect injection via RAG/browsing, tool abuse, data exfiltration, MCP security risks, and defense bypass techniques. |
| [macos-process-injection](./skills/macos-process-injection) | macOS process injection playbook. Use when you need to inject code into running or launching macOS processes via dylib hijacking, DYLD environment variables, XPC exploitation, Mach port manipulation, or Electron/Chrom... |
| [macos-security-bypass](./skills/macos-security-bypass) | macOS security bypass playbook. Use when targeting macOS endpoints and need to bypass TCC, Gatekeeper, SIP, sandbox, code signing, or entitlement-based protections during authorized red team or pentest engagements. |
| [memory-forensics-volatility](./skills/memory-forensics-volatility) | Memory forensics playbook using Volatility 2/3. Use when analyzing memory dumps for malware analysis, credential extraction, process investigation, code injection detection, and incident response timeline reconstruction. |
| [mobile-ssl-pinning-bypass](./skills/mobile-ssl-pinning-bypass) | Mobile SSL pinning bypass playbook. Use when intercepting HTTPS traffic from mobile applications that implement certificate pinning, public key pinning, or SPKI hash pinning on Android and iOS, including React Native,... |
| [network-protocol-attacks](./skills/network-protocol-attacks) | Network protocol attack playbook. Use when exploiting layer 2/3 protocols including ARP spoofing, LLMNR/NBT-NS/mDNS poisoning, WPAD abuse, DHCPv6 attacks, VLAN hopping, STP manipulation, DNS spoofing, IPv6 attacks, an... |
| [nosql-injection](./skills/nosql-injection) | NoSQL injection playbook. Use when MongoDB-style operators, JSON query objects, flexible search filters, or backend query DSLs may allow data or logic abuse. |
| [ntlm-relay-coercion](./skills/ntlm-relay-coercion) | NTLM relay and authentication coercion playbook. Use when capturing and relaying NTLM authentication to escalate privileges via SMB, LDAP, HTTP, or MSSQL relay targets, combined with PetitPotam, PrinterBug, and other ... |
| [oauth-oidc-misconfiguration](./skills/oauth-oidc-misconfiguration) | OAuth and OIDC misconfiguration testing playbook. Use when reviewing redirect URI handling, state and nonce validation, PKCE, token audience, callback binding, and identity-provider trust flaws. |
| [open-redirect](./skills/open-redirect) | Open redirect playbook. Use when URL parameters, form actions, or JavaScript sinks control navigation targets and may redirect users to attacker-controlled destinations. |
| [path-traversal-lfi](./skills/path-traversal-lfi) | Path traversal and LFI playbook. Use when file paths, download endpoints, include operations, archive extraction, or wrapper behavior may expose filesystem control. |
| [prototype-pollution](./skills/prototype-pollution) | Prototype pollution testing for JavaScript stacks. Use when user input is merged into objects (query parsers, JSON bodies, deep assign), when configuring libraries via untrusted keys, or when hunting RCE gadgets via p... |
| [prototype-pollution-advanced](./skills/prototype-pollution-advanced) | Advanced prototype pollution playbook — server-side RCE, client-side gadgets, filter bypasses, and detection techniques. Companion to ../prototype-pollution/ for basics. Use when you've confirmed pollution and need to... |
| [race-condition](./skills/race-condition) | Race condition and TOCTOU testing for web apps. Use when testing one-time operations, concurrent HTTP abuse, rate-limit bypass, Turbo Intruder gates, HTTP/2 single-packet attacks, and CWE-362-style synchronization gaps. |
| [recon-and-methodology](./skills/recon-and-methodology) | Reconnaissance and methodology playbook. Use when mapping assets, discovering endpoints, fingerprinting technology, and building a structured testing plan for a new target. |
| [recon-for-sec](./skills/recon-for-sec) | Entry P1 category router for reconnaissance and methodology. Use when mapping scope, discovering assets, fingerprinting technology, building endpoint inventory, and choosing the first high-value security testing path. |
| [request-smuggling](./skills/request-smuggling) | HTTP request smuggling and desynchronization testing. Use when front proxies, CDNs, or load balancers disagree with the origin on message framing (Content-Length vs Transfer-Encoding), on HTTP/2→HTTP/1 translation, or... |
| [reverse-shell-techniques](./skills/reverse-shell-techniques) | Reverse shell techniques playbook. Use when establishing remote shells including language one-liners, encrypted shells (OpenSSL/socat/ncat), web shells, PTY upgrades, file transfer methods, PowerShell shells, and Wind... |
| [rsa-attack-techniques](./skills/rsa-attack-techniques) | RSA attack playbook for CTF and real-world cryptanalysis. Use when given RSA parameters (n, e, c) and need to recover plaintext by exploiting weak keys, small exponents, shared factors, or padding oracles. |
| [saml-sso-assertion-attacks](./skills/saml-sso-assertion-attacks) | SAML SSO assertion attack playbook. Use when testing signature validation, assertion wrapping, audience restrictions, ACS handling, XML trust boundaries, and enterprise SSO flaws. |
| [sandbox-escape-techniques](./skills/sandbox-escape-techniques) | Sandbox escape playbook. Use when breaking out of Python sandbox, Lua sandbox, seccomp filter, chroot jail, container/Docker, browser sandbox, or namespace isolation to achieve unrestricted code execution or file access. |
| [smart-contract-vulnerabilities](./skills/smart-contract-vulnerabilities) | Smart contract vulnerability playbook. Use when auditing Solidity/EVM contracts for reentrancy, integer overflow, access control, delegatecall, flash loan, signature replay, and MEV-related attack patterns. |
| [sqli-sql-injection](./skills/sqli-sql-injection) | SQL injection playbook. Use when input reaches SQL queries, authentication logic, sorting, filtering, reporting, or DB-specific blind and out-of-band execution paths. |
| [ssrf-server-side-request-forgery](./skills/ssrf-server-side-request-forgery) | SSRF playbook. Use when the server fetches URLs, resolves hostnames, imports remote content, or can be driven toward internal networks, cloud metadata, or secondary protocols. |
| [ssti-server-side-template-injection](./skills/ssti-server-side-template-injection) | SSTI playbook. Use when template expressions, server-side rendering, preview features, or templating engines may evaluate attacker-controlled content. |
| [stack-overflow-and-rop](./skills/stack-overflow-and-rop) | Stack overflow and ROP playbook. Use when exploiting buffer overflows to hijack control flow via return address overwrite, ROP chains, ret2libc, ret2csu, ret2dlresolve, or SROP on Linux userland binaries. |
| [steganography-techniques](./skills/steganography-techniques) | Steganography detection and extraction playbook. Use when analyzing images (LSB, PNG chunks, JPEG DCT, EXIF), audio (spectrogram, DTMF), files (polyglots, appended data, ADS), and text (whitespace, zero-width, homogly... |
| [subdomain-takeover](./skills/subdomain-takeover) | Subdomain takeover detection and exploitation playbook. Use when targets have dangling CNAME/NS/MX records pointing to deprovisioned cloud resources, expired third-party services, or unclaimed SaaS tenants that an att... |
| [symbolic-execution-tools](./skills/symbolic-execution-tools) | Symbolic execution and constraint solving playbook. Use when solving CTF reversing challenges, recovering keys, bypassing checks, or automating binary analysis with angr, Z3, or Unicorn Engine. |
| [symmetric-cipher-attacks](./skills/symmetric-cipher-attacks) | Symmetric cipher attack playbook. Use when exploiting block cipher mode weaknesses (CBC padding oracle, ECB cut-and-paste, bit flipping), stream cipher key reuse, or meet-in-the-middle attacks. |
| [traffic-analysis-pcap](./skills/traffic-analysis-pcap) | Traffic analysis and PCAP forensics playbook. Use when analyzing network captures including Wireshark filters, protocol analysis (HTTP/DNS/FTP/SMTP/USB/WiFi), data extraction, covert channel detection, PCAP repair, TL... |
| [tunneling-and-pivoting](./skills/tunneling-and-pivoting) | Tunneling and pivoting playbook. Use when establishing network tunnels through compromised hosts including SSH tunneling, Chisel, Ligolo-ng, socat, DNS/ICMP/HTTP tunneling, ProxyChains, and multi-layer pivoting strate... |
| [type-juggling](./skills/type-juggling) | PHP type juggling and weak comparison (`==`) bypass. Use when authentication, HMAC/signature checks, or token validation uses loose equality, numeric coercion, or hash comparisons without strict types — common in lega... |
| [unauthorized-access-common-services](./skills/unauthorized-access-common-services) | Unauthorized access playbook for common exposed services. Use when Redis, Rsync, PHP-FPM, AJP/Ghostcat, Hadoop YARN, H2 Console, or similar management interfaces are exposed without authentication. |
| [upload-insecure-files](./skills/upload-insecure-files) | Insecure file upload playbook. Use when testing upload validation, storage paths, processing pipelines, preview behavior, overwrite risks, and upload-to-RCE chains. |
| [vm-and-bytecode-reverse](./skills/vm-and-bytecode-reverse) | Custom VM and bytecode reverse engineering playbook. Use when CTF challenges or protected software implement custom virtual machines with proprietary bytecode, dispatcher loops, or maze-style challenges. |
| [waf-bypass-techniques](./skills/waf-bypass-techniques) | WAF bypass methodology and generic evasion techniques. Use when a web application firewall blocks injection payloads (SQLi, XSS, RCE) and you need to craft bypasses using encoding, protocol-level tricks, or WAF-specif... |
| [web-cache-deception](./skills/web-cache-deception) | Web cache deception and poisoning playbook. Use when CDN, reverse proxy, or application caching may serve sensitive authenticated content to other users due to path confusion or cache key manipulation. |
| [websocket-security](./skills/websocket-security) | WebSocket handshake, CSWSH, tooling (wsrepl, ws-harness, Burp), and common flaws. Use when apps use real-time channels, chat, notifications, or WS-backed APIs. |
| [windows-av-evasion](./skills/windows-av-evasion) | AV/EDR evasion playbook for Windows. Use when bypassing AMSI, ETW, .NET assembly detection, shellcode execution, process injection, API hooking, and signature-based detection on Windows endpoints. |
| [windows-lateral-movement](./skills/windows-lateral-movement) | Windows lateral movement playbook. Use when pivoting between Windows hosts via PsExec, WMI, WinRM, DCOM, RDP, pass-the-hash, overpass-the-hash, or pass-the-ticket techniques. |
| [windows-privilege-escalation](./skills/windows-privilege-escalation) | Windows local privilege escalation playbook. Use when you have low-privilege shell access on Windows and need to escalate via token abuse, Potato exploits, service misconfigurations, DLL hijacking, UAC bypass, or regi... |
| [xslt-injection](./skills/xslt-injection) | XSLT injection testing: processor fingerprinting, XXE and document() SSRF, EXSLT write primitives, PHP/Java/.NET extension RCE surfaces. Use when user-controlled XSLT/stylesheet input or transform endpoints are in scope. |
| [xss-cross-site-scripting](./skills/xss-cross-site-scripting) | XSS playbook. Use when user-controlled content reaches HTML, attributes, JavaScript, DOM sinks, uploads, or multi-context rendering paths. |
| [xxe-xml-external-entity](./skills/xxe-xml-external-entity) | XXE playbook. Use when XML, SVG, OOXML, SOAP, or parser-driven imports may resolve external entities, files, or internal network resources. |
<!-- INDEX:END -->

## 大文件：jadx-1.5.3-all.jar（121 MB，不在主干里）

`360加固静态解密还原/辅助工具/jadx-1.5.3/lib/jadx-1.5.3-all.jar` 超出 GitHub 单文件 100 MB 上限，改挂在 Release 附件里：

| 项 | 值 |
|---|---|
| 直链 | https://github.com/Kevin6giao/work2/releases/download/jadx-1.5.3/jadx-1.5.3-all.jar |
| Release 页 | https://github.com/Kevin6giao/work2/releases/tag/jadx-1.5.3 |
| SHA256 | `05b8f908d6f5cdde2e5fae25e87c2d74095ca2e0fc1ef6aa8aa9b9619ecc3cb3` |
| 大小 | 127,558,582 字节（121.6 MB） |

一条命令取回（下载 + 校验 + 落到 `lib/`，已有正确文件则跳过）：

```powershell
powershell -ExecutionPolicy Bypass -File '360加固静态解密还原\辅助工具\fetch-jadx.ps1'
```

或者自己手动放：

```powershell
iwr -Uri https://github.com/Kevin6giao/work2/releases/download/jadx-1.5.3/jadx-1.5.3-all.jar `
    -OutFile '360加固静态解密还原\辅助工具\jadx-1.5.3\lib\jadx-1.5.3-all.jar'
```

仓库里已经有同目录的 `bin/`（`jadx.bat` / `jadx-gui.bat`）、`LICENSE`、`README.md`，补上这个 jar 就能直接跑。上游来源：https://github.com/skylot/jadx/releases/tag/v1.5.3

## 备注

- 需要密钥的脚本不写死凭据：`tencent_captcha_protocol` 的验证码 appid 走环境变量 `HY_CAPTCHA_APPID` 或 `config.json` 的 `captcha_appid`；`clown-src-6k-skill/mcp-servers/fofa_MCP/fofa_dual.ps1` 的 FOFA 账号走 `FOFA_PRIMARY_EMAIL` / `FOFA_PRIMARY_KEY` / `FOFA_BACKUP_KEY` / `FOFA_BACKUP2_EMAIL` / `FOFA_BACKUP2_KEY`。
- `.playwright-cli/` 是浏览器自动化产生的临时快照，本地忽略，不入库。
- 全仓都是研究 / 自用素材，没有构建脚本，没有依赖清单，没有 CI。
