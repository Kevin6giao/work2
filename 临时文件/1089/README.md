# 1089.net.cn 前端攻击面研究 — 产物索引

> 研究时间：2026-11-04 12:32–12:40 (Asia/Shanghai)
> 目标：`http://www.1089.net.cn/#/login?redirect=%2Fdashboard`
> 方法：`playwright-cli` 浏览器实操 + `hack` 技能路由方法论 + `codebase-memory` 图谱分析
> 性质：**纯被动信息收集 + 未认证只读探测**。未做爆破、未做写入、未做任何修改类请求。

## 目录结构

```
临时文件/1089/
├── README.md                     ← 本文件（索引）
├── 01-研究成果-hack路线与发现.md   ← 主研究报告（hack P0 路由 + 技法命中）
├── 02-prd-安全加固需求.md          ← PRD（prd 技能模板，可直接派给 dev/tester）
├── index.html                    ← 浏览器实时 DOM 快照
├── www_root.html                 ← 服务端返回的原始 index.html
├── api_endpoints.txt             ← 239 个 API 端点（去重原始清单）
├── api_endpoints_raw.txt         ← 正则原始提取结果（含噪声，可回溯）
├── endpoints_by_module.md        ← 按模块分组的端点清单
├── view_chunk_map.tsv            ← 223 条 Vue 视图 → webpack chunk 映射
├── assets/                       ← 首屏 4 个 bundle
├── chunks/                       ← 139 个路由级 chunk（下拉全量）
├── static-replica/               ← 可索引的前端复刻树（喂给 codebase-memory）
├── evidence/
│   ├── qrcode_evil.png           ← 未授权 QRCode 接口生成的钓鱼二维码（实证图）
│   ├── qrcode_test.png
│   └── qrcode_evil.b64.txt
└── phish-demo/                   ← F-01 完整利用链
    ├── login.html                ← 克隆登录页（9.1 KB 单文件，1:1 复刻视觉与校验）
    ├── collect.php               ← 凭据采集点（→ creds.log）
    ├── qr-login.png              ← 靶站接口生成 → 指向克隆站
    └── qr-deeplink.png           ← 靶站接口生成 → 指向假深链
```

## 五分钟速读

| 项 | 结论 |
|---|---|
| 前端 | Vue 2 + Element UI + vue-element-admin（`title:"Vue Element Admin"` 未改） |
| 后端 | Spring Boot / Tomcat 8.5.37 + nginx 1.20.1 |
| 鉴权头 | `Z-Token`（非 JWT，opaque），存 `sessionStorage` |
| **未授权接口** | `/api/insurance/common/QRCode` 无鉴权，可生成任意内容二维码 → **🔴 高危**，完整利用链见 `phish-demo/` |
| **深链登录** | `autoLogin()` 从 URL hash 取 `Z-Token` 无校验；**但后端校验 token，伪造值只能进空骨架 → 🟢 低危** |
| **会话不可撤销** | `LogOut` 只删本地 `sessionStorage`，无服务端作废调用 |
| 已收敛的面 | actuator / swagger / druid / .git / TRACE 全部 404 或 405，CORS 用 Spring `CorsFilter` 白名单 |
| 未验证的面 | 全部 237 个需 token 的端点（缺账号），已按风险等级排好路线 |

## 已知研究边界（必须写清，否则下游会误判）

1. **没有有效账号** → 未做认证后测试。`/api/menu/info` 等全部返回 `Z-Token缺失`。
2. `codebase-memory` 对该目标**索引能力有限**：147 个 chunk 中只有 97 个产出了函数符号，**登录页 `/api/index/login` 所在的 `chunk-7b80`、`app.505f02d8`、`chunk-43c5` 均未产生可查询符号**（我用 `zprobe.js` 探针确认过解析器能正常解析同目录其它文件，所以不是路径问题，而是压缩产物解析覆盖不全）。因此**所有鉴权逻辑结论来自我直接读 bundle 源码，不是图查询** —— 详见 `01-研究成果-hack路线与发现.md` §0。

