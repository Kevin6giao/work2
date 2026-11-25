# PRD：1089 保险中台 — 前端鉴权链路与 API 暴露面安全加固

**版本：** v1.0
**日期：** 2026-11-04
**来源：** `临时文件/1089/01-研究成果-hack路线与发现.md`（未认证只读探测结论）
**状态：** 待评审

---

## 1. 简介 / 概述

`www.1089.net.cn` 是一套基于 vue-element-admin（Vue 2 + Element UI）的保险经纪业务中台，后端 `api.1089.net.cn` 为 Spring Boot / Tomcat 8.5.37。本次审计在**未持有任何账号**的前提下，通过浏览器实操 + 前端产物全量还原（141 个 chunk / 2.68 MB JS / 239 个 API 端点），确认了三类问题：

1. **鉴权边界泄漏**：一个 `/api/insurance/common/**` 下的接口未纳入 `Z-Token` 校验，可被匿名调用生成任意内容的二维码。
2. **前端信任边界缺失**：登录页与 Dashboard 均从 URL hash 直接接受 `Z-Token` 与 `userType` 并写入会话，不做任何校验；`userType` 被前端当作权限判断依据。
3. **传输与配置缺陷**：后端 API 走 HTTP 明文传输 opaque Token 与明文密码；脚手架标识未剥离；定时任务端点语义暴露。

本需求要解决的问题：**把"前端能做的防护"补回来，并把"只能后端做、目前不确定做了没有"的部分逐条变成可验证的验收标准。**

本 PRD **不涉及**已确认收敛的面（actuator / swagger / druid / .git / TRACE / CORS 白名单 / 目录列表），那些不需要改。

---

## 2. 目标

- 匿名用户在 `api.1089.net.cn` 上**无法调用任何**业务接口（当前有 1 个例外，见 FR-1）
- 深链登录（`#/login?Z-Token=...`）在 token 无效时**不得**写入会话、不得跳转后台、不得采信 URL 里的 `userType`
- 前端所有权限判断的**唯一真相来源**是后端接口返回，`sessionStorage` 中的 `userType` 降级为展示用途
- 所有 API 通信走 HTTPS；`Z-Token` 与密码不得在明文信道上出现
- 登出后服务端 token 立即失效，重放该 token 返回鉴权失败
- 以上每一条都有 tester 能用 curl / 浏览器在 5 分钟内独立验证的期望结果

---

## 3. 用户故事

### US-001：收口 `/api/insurance/common/QRCode` 的匿名访问
**描述：** 作为安全负责人，我希望该接口必须携带有效 `Z-Token`，以便没有账号的人无法用我们的域名白嫖二维码生成能力做钓鱼物料。

**验收标准：**
- [ ] 不带 `Z-Token` 请求 `GET /api/insurance/common/QRCode?text=test`，返回 `{"status":"FAIL","message":"Z-Token缺失","data":"","code":0}`（与 `/api/user/info` 现状一致），HTTP 200 但 body 为失败态
- [ ] 带**伪造** `Z-Token: FAKE` 请求，返回鉴权失败（非 200 图片）
- [ ] 带**有效** `Z-Token` 请求，仍能正常返回 `image/png` 二维码（不破坏代理人邀请链接业务）
- [ ] 该接口上线速率限制：单 token ≥ 30 次/分钟时返回限流错误，不返回图片
- [ ] 通过 `www.1089.net.cn/api/...` 与 `api.1089.net.cn/api/...` 两个入口测试，结果一致（两个域名都有 `/api` 反代）
- [ ] 回归：其余 `/api/insurance/common/**` 路径逐个确认不在匿名白名单内

---

### US-002：深链登录必须在服务端校验通过后才落 token
**描述：** 作为安全负责人，我希望 `#/login?Z-Token=X&userType=Y` 这种链接在 X 无效时不产生任何副作用，以便钓鱼链接无法伪装成"已登录后台"。

**验收标准：**
- [ ] 访问 `http://www.1089.net.cn/#/login?Z-Token=FAKE&userType=ACCOUNT_TYPE_PLATFORM`，页面停留在登录页并给出"登录已失效"提示
- [ ] 上述场景下，`sessionStorage.getItem('Z-Token')` 为 `null`，`sessionStorage.getItem('userType')` 为 `null`，`sessionStorage.getItem('LOGIN_USER_KEY')` 为 `null`
- [ ] 上述场景下不会发起 `POST /api/menu/info`
- [ ] 使用**有效** token 时，跳转后 `sessionStorage['userType']` 的值等于 `/api/user/checkUserType`（或 `/api/user/info`）返回的 `data.userType`，**而不是** URL 里的 `userType`
- [ ] URL 里传 `userType=ACCOUNT_TYPE_PLATFORM` 但后端返回 `ACCOUNT_TYPE_AGENT` 时，前端识别为 `ACCOUNT_TYPE_AGENT`
- [ ] `chunk-7b80`（登录页）与 `chunk-43c5`（Dashboard）中的两份 `autoLogin` 副本**已合并为一份共用实现**，代码里只有一处读取 hash 的 `Z-Token`
- [ ] 使用 playwright-cli 在浏览器中验证

---

### US-003：前端权限判断改为后端权威
**描述：** 作为安全负责人，我希望前端不再因为 `sessionStorage['userType']` 被改就放出对应按钮/路由，以便前端失守时不放大为权限提升。

**验收标准：**
- [ ] 手工把 `sessionStorage['userType']` 改成 `ACCOUNT_TYPE_PLATFORM` 后刷新页面，可见菜单与按钮**不增加**
- [ ] `h()/v()/m()/f()` 这 4 个判断函数的返回值来自 `/api/user/checkUserType` 的响应（或等价的后端下发字段），不再直接读 `sessionStorage`
- [ ] `sessionStorage['LOGIN_USER_KEY']` 中不再存放 `userType`；如需缓存，只缓存非敏感的展示字段（账号、姓名）
- [ ] 直接 `router.push('/views/system/user/userList')` 到菜单里没有的路径时，后端对应接口返回 403（当前前端**不做**路由级拦截，这是有意的：安全必须由后端兜底）
- [ ] 使用 playwright-cli 在浏览器中验证

---

### US-004：登出必须服务端失效
**描述：** 作为安全负责人，我希望点"登出"后旧 token 立刻作废，以便被窃取的 token 不能继续用。

**验收标准：**
- [ ] 登出后，用登出前的 `Z-Token` 重放 `GET /api/user/info`，返回鉴权失败（不是 `SUCCESS`）
- [ ] 登出后同一 token 重放 `POST /api/menu/info`，返回鉴权失败
- [ ] 服务端 token 存在有效期上限（建议 ≤ 8 小时），过期后请求返回"登录已过期"且前端自动跳登录页
- [ ] 前端 `LogOut` 在 `/api/user/logout` 返回失败时，**仍然**清空本地 `sessionStorage`（当前 `.catch` 只 reject，本地不清理）

---

### US-005：API 全链路切 HTTPS
**描述：** 作为安全负责人，我希望 `Z-Token`、账号、密码不再明文过网，以便同网段嗅探拿不到凭证。

**验收标准：**
- [ ] `https://api.1089.net.cn/api/index/login` 可用，返回与 HTTP 相同结构
- [ ] 前端 bundle 中 `baseURL` 为 `https://api.1089.net.cn`，全仓库无 `http://api.1089.net.cn` 字面量（含 QRCode 拼接处）
- [ ] `https://api.1089.net.cn` 响应带 `Strict-Transport-Security: max-age=31536000; includeSubDomains`（先确认 `includeSubDomains` 不会影响其它子域）
- [ ] 保留 301 从 `http://` 到 `https://` 的跳转，但**登录/登出/改密三个接口在 HTTP 下直接拒绝**（不接受降级）
- [ ] 使用 playwright-cli 在浏览器中验证，DevTools Network 面板中所有请求协议为 `https:`

---

### US-006：`/api/user/logout` 与登录失败策略补齐
**描述：** 作为安全负责人，我希望登录失败有节流、登出语义明确，以便爆破和会话重放的成本被抬高。

**验收标准：**
- [ ] 登录页增加图形验证码（或滑块），连续 3 次失败后必现，验证码错误不消耗账号失败配额
- [ ] 连续 5 次失败后锁定该账号 15 分钟，返回统一文案 `用户账号密码错误`（**与"账号不存在"文案完全一致**，消除 F-03 的枚举差异）
- [ ] 登录失败响应中 `Retry-After` 或等价字段可被前端读取并倒计时展示
- [ ] `/api/user/logout` 成功后服务端立即删除对应 token 映射
- [ ] 使用 playwright-cli 在浏览器中验证

---

### US-007：清洗生产环境遗留与信息泄漏
**描述：** 作为安全负责人，我希望生产包不带脚手架指纹、不暴露内部调度语义，以便降低攻击者的信息优势。

**验收标准：**
- [ ] `app.*.js` 中不再出现 `title:"Vue Element Admin"`，替换为真实产品名
- [ ] `errorLog` 置为 `false`，生产包中不包含 `views/errorPage` 之外的调试组件与 `errorHandler` 上报逻辑
- [ ] `/api/cronJobController/updateCapitalAndLoanData` 路径重命名为不含语义的形式（如 `/api/job/execute` + 内部 code），或在网关层完全下线该外部映射
- [ ] 生产环境 404 页面不回显 `Apache Tomcat/8.5.37`（改为自定义错误页），并评估 Tomcat 8.5.37 的已知 CVE 升级路径
- [ ] `Access-Control-Expose-Headers` 中的 `Set-Cookie` 移除（浏览器禁止 JS 读它，暴露无意义且埋隐患）

---

### US-008：把本次手工测绘沉淀为可重复执行的回归清单
**描述：** 作为 tester，我希望有一条命令能复采端点清单并与基线 diff，以便每次发版知道多暴露了哪些接口。

**验收标准：**
- [ ] 仓库内提供 `scripts/replay-endpoints.sh`：抓 `index.html` 内联 runtime 的 hash 表 → 下载全部 chunk → `grep -oE 'url:\s*"[^"]+"'` → 去重排序 → 输出 `api_endpoints.txt`
- [ ] 脚本支持 `--baseline <file>` 参数，与基线 diff 后只输出新增/消失的端点，退出码：无差异 0 / 有新增 1
- [ ] 基线文件为本次的 `临时文件/1089/api_endpoints.txt`（239 条）
- [ ] 脚本在 CI 中每日跑一次，有新增端点时在 PR/群里告警
- [ ] 脚本自身在测试环境跑通，输出与基线完全一致（0 差异）

---

## 4. 功能需求

- **FR-1**：`GET /api/insurance/common/QRCode` 必须纳入 `Z-Token` 校验；同时复核 `/api/insurance/common/**` 下每个路径的匿名可达性，形成白名单清单并落到网关配置里（**当前白名单疑似用通配符加宽**）。
- **FR-2**：该接口增加频率限制（建议 30 次/分钟/token）与 `text` 长度上限（建议 ≤ 512 字符）。
- **FR-3**：深链登录流程改为 `取 URL token → 调 /api/user/checkUserType 校验 → 校验通过才 setToken + setUserType(以后端值为准) → 跳转`；任一步失败则清空三处存储并停留登录页。
- **FR-4**：合并 `chunk-7b80` 与 `chunk-43c5` 中重复的 `autoLogin` 实现为单一工具函数，放在 `src/utils/auth` 内。
- **FR-5**：`h()/v()/m()/f()`（`isPlatform` / `isAgent` / `isInsuranceFirm` / `isFundingFirm`）改为读后端权威字段；`sessionStorage['LOGIN_USER_KEY']` 不再写入 `userType`。
- **FR-6**：`LogOut` 在服务端调用失败时仍执行本地清理；服务端 token 设有效期上限（≤ 8 小时）并在过期时返回明确错误码供前端识别跳转。
- **FR-7**：前端 `baseURL` 与所有硬编码 API 域名改为 `https://api.1089.net.cn`；仓库内不留 `http://api.1089.net.cn` 字面量。
- **FR-8**：`api.1089.net.cn` 启用 HTTPS + HSTS；`/api/index/login`、`/api/user/logout`、`/api/user/changePassword` 在 HTTP 明文下直接拒绝（不 301，直接 4xx）。
- **FR-9**：登录接口统一失败文案为 `用户账号密码错误`，并加验证码与失败锁定（5 次 / 15 分钟）。
- **FR-10**：移除 bundle 中的脚手架标识（`title:"Vue Element Admin"`、`errorLog:"production"` 调试组件）。
- **FR-11**：移除 `Access-Control-Expose-Headers: Set-Cookie`。
- **FR-12**：`/api/cronJobController/updateCapitalAndLoanData` 重命名或在网关下线外部映射。
- **FR-13**：生产 404/500 自定义错误页，不回显中间件版本；评估 Tomcat 8.5.37 → 8.5.x 最新 / 9.0.x 升级。
- **FR-14**：提供 `scripts/replay-endpoints.sh` 端点复采脚本与 CI 每日 diff 告警（US-008）。

---

## 5. 非目标（不在本期范围）

- **不做**认证后的 BOLA/IDOR/BFLA 逐端点测试 —— 需要有效测试账号，属另一期「业务越权专项」，本 PRD 只提出"后端必须兜底"的原则性要求（US-003 最后一条）
- **不做**业务逻辑漏洞（金额篡改、状态机回退、竞态）修复 —— 属业务流程专项
- **不做**文件上传/下载类端点的路径穿越修复（`getFileStream` / `downloadPolicy` / `exportPDF`）—— 属文件专项，且需认证后才能实测
- **不做** TinyMCE 4.7.5 升级与 XSS 过滤加固 —— 属富文本专项
- **不做** CSRF Token 整体改造 —— 需要先确认 `SameSite` 现状，避免与前端表单编码方式（`application/x-www-form-urlencoded`）重构冲突
- **不做** WAF 部署或 CDN 接入
- **不做** 已确认收敛的面（actuator / swagger / druid / .git / TRACE / 目录列表 / CORS 白名单）

---

## 6. 设计考量

- **改动集中面**：`src/utils/auth.js`（token 存取）、`src/utils/request.js`（baseURL + 拦截器）、`src/permission.js`（路由守卫）、`src/store/modules/user.js`（`LogOut`、`LoginByUsername`）、`src/views/login/index.vue`（`autoLogin`）、`src/views/dashboard/index.vue`（重复的 `autoLogin` 副本）
- **深链登录是业务刚需**（代理人邀请链接依赖它），修复必须保证"有效 token 仍能一键进后台"，否则会打断现有代理招募流程。建议先在测试环境用真实代理人账号走通再上线
- **网关白名单**：`/api/insurance/common/**` 的通配符需要收紧到精确路径清单。上线前用 `临时文件/1089/api_endpoints.txt` 里所有 `/api/insurance/common/*` 路径做一轮匿名探测，确认只剩 QRCode 一个例外且已修
- **两个域名入口**：`www.1089.net.cn/api/*` 与 `api.1089.net.cn/api/*` 都通，网关规则必须两处同步，否则修一处漏一处

## 7. 技术考量

- 后端为 **Spring Boot / Tomcat 8.5.37**，有 Spring `CorsFilter`（已确认生效）。鉴权拦截器现状未知，需先定位 `Z-Token` 的 `HandlerInterceptor` / `Filter` 实现，确认匿名白名单是硬编码还是配置化
- `Z-Token` 为 opaque token，不是 JWT，因此**不需要**考虑 alg 混淆类问题，但需要考虑服务端存储（Redis / 内存 Map）+ TTL 的实现
- 前端构建为 webpack 4 + `d.p="./"` 相对 publicPath，**改 baseURL 后需重新打包并确认 chunk 引用不失效**
- HTTP → HTTPS 切换会影响任何硬编码 `http://api.1089.net.cn` 的外部系统（如有），上线前需全量搜索调用方
- Tomcat 8.5.37 已停止维护（8.5.x EOL 2024-03-31），升级需评估 Spring Boot 版本兼容性

## 8. 成功指标

- 匿名可达的业务接口数：**1 → 0**
- 无效 token 深链导致写入 `sessionStorage` 的次数：**当前 100% → 0**
- API 明文流量占比：**100% → 0**
- 登录接口可枚举差异：**存在 → 消除**（两种失败文案哈希一致）
- 端点复采脚本 CI 覆盖率：**0 → 每日 1 次，新增端点 1 小时内告警**
- 登出后 token 重放成功率：**待验证 → 0**

## 9. 待解决问题

> 按 prd 技能要求，本节不留悬空问题；以下每条均已给出默认结论与依据，不符再调整。

1. **`/api/user/logout` 服务端是否已失效 token？**
   已按「未失效」处理（FR-6 要求补齐）。依据：前端 `LogOut` 拿到 200 后只做本地清理，无法从客户端观察服务端状态；作为加固项补齐成本低、无副作用。

2. **`/api/insurance/common/QRCode` 是刻意开放还是漏配？**
   已按「漏配」处理（FR-1 要求收口）。依据：① 该路径挂在 `/api/**` 全局鉴权下；② app.js 中该 URL 是拼给已登录用户使用的邀请链接；③ 同前缀下未见其它接口有匿名需求证据。

3. **`text` 参数是否需要协议白名单（禁 `javascript:` / `data:`）？**
   已按「需要」处理（FR-1 隐含）。依据：实测 `javascript:alert(1)` 与 `<svg onload=...>` 均被正常编码为二维码，说明无协议过滤；二维码被扫出后若由其它 App 直接跳转，可能形成 `javascript:` 深链。建议只允许 `http/https` 与纯文本，纯文本长度 ≤ 512。

4. **HTTP 到 HTTPS 是否保留 301 跳转？**
   已按「保留跳转但敏感接口直接拒绝」处理（FR-8）。依据：纯 301 仍会让首个请求明文过网，而登录/改密/登出一次泄露即致命；其它只读接口保留 301 以兼容旧链接。

5. **`userType` 的权威来源用 `/api/user/checkUserType` 还是 `/api/user/info`？**
   已按 `/api/user/checkUserType` 处理（US-002）。依据：该端点语义即为"校验用户类型"，且已在端点清单中存在；`/api/user/info` 返回体更大，用于展示。
