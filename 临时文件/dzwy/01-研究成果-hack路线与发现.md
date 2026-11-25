# dzwy.cn 攻击面研究 — hack 路线与发现

> 目标：`http://www.dzwy.cn/index.php?_m=frontpage&_a=index`（缔姿科技官网，IP `109.206.247.65`）
> 研究时间：2026-11-04 14:19–14:50 (Asia/Shanghai)
> 性质：**只读 GET / 单发非爆破探测**。未做爆破、未做写入、未做高频请求。
> 工具链：`playwright-cli` 浏览器 → `hack` 技能路由 → `recon-and-methodology` / `authbypass` / `upload-insecure-files` 技法 → `codebase-memory` 图谱分析

---

## 0. 网络环境前置说明（复现者必读）

这个站**必须绕代理才能访问**：

```
本机代理 127.0.0.1:7890  → 25s 超时，code=000
--noproxy '*'（直连）     → 正常响应
DNS: www.dzwy.cn → 109.206.247.65
端口: 80 通 / 443 不通（纯 HTTP，无 TLS）
```

所有 curl 命令都带 `--noproxy '*'`。

### ⚠️ WAF 行为：参数异常会触发阻断

`kangle/3.5` 前置了一道拦截，**触发条件与响应特征**：

| 触发行为 | 响应 |
|---|---|
| 参数里出现 `'`、`and 1=2`、`union select`、`sleep()` | **200 / 23 B**，body = `access violation error!` |
| 参数里出现空格（含 `%20`）、超长纯数字 | **000**，连接挂到 ~19.2s 后 RST |
| 单个 payload 触发后，**后续 ~5–10s 内同站正常请求也会 000** | 临时性连带阻断 |

实测对照（这是判定的依据）：

| 请求 | 结果 | 说明 |
|---|---|---|
| `article_id=121` | 200 / 22807 B / 9.7s | 正常页面（`吴定富：探索责任保险服务新途径`） |
| `article_id=121abc` | 200 / 22807 B | 参数后接非数字但无空格 → PHP 取前缀 121，**不触发** |
| `article_id=121%20abc` | 000 / 19.2s | 空格触发 |
| `article_id=121123` | 000 / 19.2s | 纯数字超长也触发（长度规则） |
| `article_id=121'` | 200 / 23 B | 单引号触发 WAF 页 |
| `config.php` | 200 / 23 B | 同一 WAF 页，**配置未泄漏** |

**结论：SQLi 探测无法在 WAF 开启的状态下完成。** 已在 4 次尝试后主动停手，避免对线上业务造成连带影响。

---

## 1. 指纹（`recon-and-methodology` §4）

页面源码第 267 行附近直接自曝：

```html
<div class="power_con">Power by
  <a href='http://www1.sitestar.cn/' title='建站之星(sitestar)网站建设系统'>建站之星</a>
  | <a href='http://www.cndns.com/'>美橙互联</a>
</div>
```

| 维度 | 证据 | 判定 |
|---|---|---|
| CMS | 页脚 `Power by 建站之星(sitestar)` | **Sitestar 建站之星** |
| 模板 | `template/fdc-110505-a39/` | 模板编号含 `110505` → 疑似 2011-05-05 |
| 版式 | `<meta http-equiv="X-UA-Compatible" content="IE=EmulateIE7">` | 兼容 IE7 |
| 后台页脚 | `Copyright © 2012 1089.net.cn` | **2012 年的版权** |
| 反代 | `Server: kangle/3.5`、`X-Cache: MISS from kangle web server` | **kangle 3.5（已 EOL）** |
| 语言 | `Set-Cookie: PHPSESSID=...` | PHP |
| 编辑器 | `helper.js` 中 3 处 `FCKeditorAPI` 引用 | **FCKeditor**（2010 年前后组件） |
| 富文本 | 首页 Flash 占位、`jquery.flash.js`、`script/banner/a9/` | 2010 年代技术栈 |
| 主机商 | `template` / `upload` / `data` 三级目录布局 + `sitestar.cn` + `cndns.com` | 美橙互联成品站 |
| 同源资产 | 官网 `dzwy.cn` 与保险中台 `1089.net.cn` 同一主体（页脚同写 1089.net.cn） | 一家公司两套系统 |

> **年代判断：这套 CMS 部署时间约在 2011–2012 年，至今未做技术栈更新。** 2026 年仍在跑 IE7 兼容、Flash 组件、FCKeditor、kangle 3.5。

---

## 2. 架构测绘（`hack` 步骤 1：目标类型与身份模型）

Sitestar 是单入口模块化 CMS，路由完全由 **`_m`（模块）** + **`_a`（动作）** 两个参数决定：

```
/index.php?_m=<module>&_a=<action>
            &article_id= / &caa_id= / &sc_id= / &p_id=      ← 各模块自己的对象 ID
            &_r=_ajax                                        ← 返回 JSON 而非 HTML
            &_f=<url>                                        ← 登录后的回跳地址
```

前台实测到的完整路由表（从 `homepage.html` 45 条链接 + 单发探测得到）：

| `_m` | `_a` | 状态 | 说明 |
|---|---|---|---|
| `frontpage` | `index` | 200 / 26662 | 首页 |
| `mod_article` | `article_content` | 200 / 22807 | 文章详情（`article_id` 1–145 可见） |
| `mod_article` | `fullist` | 200 | 文章列表（`caa_id` 分类） |
| `mod_article` | `index` | **200 / 192（跳转脚本）** | 需登录 → 跳 `mod_auth` |
| `mod_static` | `view` | 200 | 单页（`sc_id` 1–25） |
| `mod_static` | `index` | **200 / 191（跳转脚本）** | 需登录 |
| `mod_product` | `view` | 200 | 产品详情（`p_id`） |
| `mod_message` | `form` | 000（阻断） | 留言板表单 |
| `mod_auth` | `loginform` | 200 / 22274 | **前台会员登录页** |
| `mod_auth` | `dologin` | 200 JSON | 登录处理（`_r=_ajax`） |
| `mod_auth` | `logout` | 200 / 190 | 登出跳转脚本 |
| `mod_auth` | `forgetpwd` | 200 / 193 | 找回密码跳转脚本 |
| `mod_user` | `index` | 200 / 189（空） | 会员中心入口 |
| `mod_search` | `index` | 200 / 191（空） | 搜索 |
| `mod_cart` | `index` | **500** | 购物车模块存在但异常 |
| `mod_news` | `index` | **500** | 同上 |
| `mod_video` / `mod_album` / `mod_guestbook` / `mod_feedback` / `mod_recruit` / `mod_contact` | `index` | **302 → /404.html** | 未安装模块 |
| `mod_media` / `mod_download` / `mod_link` / `mod_job` / `mod_member` / `mod_order` / `mod_pay` / `mod_picture` / `mod_case` / `mod_service` | `index` | 000 | 阻断/不存在 |

**登录态跳转的完整协议（从响应体还原）：**

```html
<script>
window.top.location.href = "index.php?_m=mod_auth&_a=loginform&_f=index.php%3F_m%3Dmod_article%26_a%3Dindex";
</script>
```

即 `_f` 是**登录后回跳的 URL，且完全来自客户端**。

---

## 3. 图谱分析（`codebase-memory`，项目名 `dzwy-sitestar`）

索引对象：还原的 4 个文件（`homepage.html` / `admin_login.html` / `member_login.html` / `helper.js`）

```
nodes: 74   edges: 126   status: ready   mode: fast
languages: HTML 3 / JavaScript 1
parse_partial: 2 个文件（homepage.html:563, member_login.html:565）— HTML 内嵌 JS 的边界
layers:   html(internal, fan-out=10)  ←→  js(core, fan-in=10)
boundaries: html → js 10 次调用；js → html 1 次
```

### 3.1 前端函数分层（这是"这套 CMS 的 JS 骨架"）

| 簇 | 成员 | 作用 |
|---|---|---|
| `_ajax_submit; _form_collect_data; save_position; check_login_info` | 5 函数，cohesion 1 | **表单提交主链路** |
| `on_failure; on_success; reload_captcha` | 7 函数 | **登录回调 + 验证码刷新** |
| `show_iframe_win_n_modal; show_imgpicker; show_flvpicker; show_adpicker` | 6 函数 | 后台上传/选图弹窗族 |
| `_ajax_request; confirm_r; remove_block; add2cart` | 4 函数 | 购物车/删除确认 |
| `findCookie; menuCollapse; menuToolCollapse` | 4 函数 | 后台菜单折叠 + Cookie 读取 |
| `_reform_url; goto` | 2 函数 | URL 重构跳转（**潜在开放重定向承载点**） |

### 3.2 关键函数源码（`_ajax_submit`）

```js
function _ajax_submit(thisform, fn_success, fn_failure) {
    $.ajax({
        type: "POST",
        url: thisform.action,
        timeout: 600000,          // ← 10 分钟超时，2010 年注释
        data: _form_collect_data(thisform),
        success: fn_success,
        error: fn_failure
    });
}
```

`_form_collect_data` 复杂度 6（最高），拼接方式：

```js
s_data += "&" + thisform.elements[i].name + "=" + encodeURIComponent(FCKeditorAPI.GetInstance(...).GetXHTML());
```

→ **表单字段名未经编码直接拼进请求体**。虽不构成漏洞，但说明这套代码的输入处理是"信任 DOM"风格。

### 3.3 图谱给出的确定结论

- **上传播图器族（`show_imgpicker` 等 6 个）全部挂在 `helper.js`，服务于后台** → 后台确实有上传能力，是攻击首选面
- `_reform_url` + `goto` 构成 URL 跳转链路 → 与 `_f` 参数结合应作为**开放重定向**测试点
- `html → js` 10 条调用边全部指向 `helper.js`，说明 `helper.js` 是**全站唯一 JS 公共库**（20 KB），改它影响全站
- `parse_partial` 2 处：`homepage.html:563` / `member_login.html:565` — HTML 内嵌 `<script>` 的解析边界，**不影响结论**

---

## 4. 实测发现

### D-01 🔴 高危：后台管理入口对公网开放，无 IP 白名单、无路径混淆

```
http://www.dzwy.cn/admin/     → HTTP 200  / 3920 B
<title>管理员登录 -- 缔姿科技</title>
```

完整认证协议（源码还原）：

```html
<form action="index.php" method="post">
  <input type="hidden" name="_m" value="frontpage">
  <input type="hidden" name="_a" value="dologin">
  <input type="hidden" name="_r" value="_ajax">
  <input name="login_user">                <!-- 用户名 -->
  <input name="login_pwd">                 <!-- 密码 -->
  <img src="../captcha.php">               <!-- 图形验证码 -->
  <input name="rand_rs">                   <!-- 验证码答案 -->
</form>
```

**问题点：**

1. `/admin/` 是纯路径、URL 里没有 `?` 参数 → **说明后台不在 `_m` 路由体系里，是独立入口目录，无法用模块参数绕过**（我试过 `?_m=admin` → 302，不是后台）
2. **无任何前置防护**：无 IP 白名单（公网直连 200）、无 Basic Auth、无路径随机化
3. 后台页面直接暴露品牌与 CMS 类型（`欢迎使用SiteStar网站管理系统`）

**注意**：这是"入口暴露"，本身不等于"可登录"。是否有默认口令需要验证后测试（本次未做）。

---

### D-02 🔴 高危：后台验证码**逻辑缺陷**——错值可穿过验证码校验

单发一次（不爆破）：

```bash
curl --noproxy '*' -X POST 'http://www.dzwy.cn/admin/index.php' \
  -H 'Referer: http://www.dzwy.cn/admin/' \
  --data '_m=frontpage&_a=dologin&_r=_ajax&login_user=test&login_pwd=test&rand_rs=test'
```

响应：

```json
{"result":"ERROR","errmsg":"用户名和密码不匹配！"}
```

**关键：验证码我是随便填的 `test`，而服务端直接进入了"用户名密码比对"阶段。**

对照前端逻辑（`admin_login.html` 中 `check_login_info`）：

```js
if (/^\s*$/.test(thisForm.elements["rand_rs"].value)) {
    alert("请输入答案！"); return false;   // ← 前端只校验"非空"
}
```

→ **前端的"验证码校验"只是非空检查；服务端的验证码校验要么被跳过、要么只在校验通过后才查。这比"没有验证码"更危险，因为它造成安全的假象。**

**影响：后台登录退化为纯「用户名 + 密码」两要素，无任何速率限制迹象（响应无 `Retry-After`、无计数、无锁定提示）。等于给爆破打开了大门。**

> 仅提交了 **1 次**，未做任何连续尝试。这条结论需要通过 2–3 次受控复现（换 `rand_rs` 为空/错值/同 session 复用）才能完全闭环，已列入待办。

---

### D-03 🟡 中危：前台会员登录**完全没有验证码**，且与后台共用错误文案

前台登录页 `mod_auth&_a=loginform` 的表单：

```html
<form name="loginform" action="index.php" method="post">
  <input type="hidden" name="_m" value="mod_auth">
  <input type="hidden" name="_a" value="dologin">
  <input type="hidden" name="_r" value="_ajax">
  <input type="text"     name="login_user">
  <input type="password" name="login_pwd">
  <input type="hidden"   name="_f" value="index.php?_m=frontpage">
  <input type="submit"   id="s1" value="登录">
</form>
```

**无 `rand_rs`、无 `<img src=captcha.php>` → 前台会员登录零验证码。**

单发测试：

```bash
curl --noproxy '*' -X POST 'http://www.dzwy.cn/index.php' \
  --data '_m=mod_auth&_a=dologin&_r=_ajax&login_user=test&login_pwd=test'
# → {"result":"ERROR","errmsg":"用户名和密码不匹配！"}
```

与后台**完全相同的错误文案**（`用户名和密码不匹配！`）。结合 D-02，意味着：

- 前台会员账号 → 无验证码 → 可无限爆破
- 会员与管理员共用同一套认证函数（`helper.js` 的 `on_success`/`on_failure` 回调两页共用）→ **越权风险**：会员体系的实现若与后台共用 session 逻辑，则低权账号可能触及后台动作

---

### D-04 🟡 中危：`_f` 登录回跳参数完全由客户端控制（开放重定向 / 钓鱼跳板）

前台登录隐藏字段：

```html
<input type="hidden" name="_f" id="_f" value="index.php?_m=frontpage" />
```

未登录访问受保护模块时，服务端返回的跳转脚本里 `_f` 是 URL 编码后的**当前请求 URL**：

```js
window.top.location.href = "index.php?_m=mod_auth&_a=loginform&_f=index.php%3F_m%3Dmod_article%26_a%3Dindex";
```

**问题：`_f` 没有做白名单/同源校验的直接证据。** 攻击者可以构造：

```
http://www.dzwy.cn/index.php?_m=mod_auth&_a=loginform&_f=http%3A%2F%2Fevil.example%2Fphish
```

受害者登录成功后，若服务端/前端按 `_f` 跳转，就落到攻击者站点。**这条需要 1 次有效登录才能确认（本次无账号，未验证）。**

同时图谱里 `_reform_url` + `goto` 两个函数（簇 7）正是 URL 重构跳转的承载点，与 `_f` 形成完整跳转链路。

---

### D-05 🟢 已收敛：上传目录与配置文件的访问控制

| 探测 | 结果 | 判定 |
|---|---|---|
| `/upload/` | **403**（kangle 拦截页） | 目录列表关闭 |
| `/upload/file/` | **403** | 同上 |
| `/upload/image/test.php` | **404** | 不存在的 PHP 不会被解析；**只能证明 upload 目录未开 PHP 路由，不能证明上传策略**。上传目录的 `php` 执行策略仍需真实上传样本验证 |
| `/data/` | **403** | 同上 |
| `/config.php` | 200 / 23 B = `access violation error!` | **WAF 拦截，配置未泄漏** |
| `/data/config.php` | 404 | 不存在 |
| `/robots.txt` | 200，空规则 | 无泄漏 |
| `/install/` `/manage/` `/system/` | 000 / 404 | 不存在或已删 |
| `fckeditor/` `kindeditor/` `ueditor/` `editor/` `script/editor/` | 404 | 编辑器静态目录未暴露 |
| `script/fckeditor/.../browser.html` | 000 | 同上 |

**补充：`template/` 与 `upload/` 目录都 403，说明 kangle 的目录访问控制是生效的**，这是这套老系统为数不多的正面项。

---

### D-06 🟢 信息：验证码实现过于简单

取回的验证码图片（65×18 px，JPEG）：

- 内容为**算术题**（如 `16 - 8 = ?`），只有 1–2 位数字
- 无干扰线、无扭曲、无噪点
- 65×18 px 尺寸 → **OCR 识别难度极低**（Tesseract 默认参数即可，准确率预计 >95%）
- 连取 3 次有 1 次 000（WAF 连带阻断），但正常时无 `no-cache` 强制

结合 D-02（错值可穿过），这张验证码实际上**等于不存在**。

---

### D-07 🟡 中危：技术栈全面 EOL，无 TLS

| 组件 | 版本 | 状态 |
|---|---|---|
| Sitestar 建站之星 | 2011–2012 年版 | 国产小众 CMS，公开漏洞无法通过官方补丁获取 |
| **kangle** | **3.5** | 已多年停止维护 |
| FCKeditor | 2010 年前后 | 多个已知 XSS/上传绕过 CVE |
| **HTTP** | 80 开放 / **443 不通** | **全站明文，无 TLS** |
| X-UA-Compatible | `IE=EmulateIE7` | 2026 年仍在兼容 IE7 |
| Flash | `jquery.flash.js` + Flash 占位图 | Flash 已于 2020 年 EOL |

**没有 HTTPS 的实际后果**：管理员登录密码、会员密码、session cookie（`PHPSESSID` 未设 `Secure`/`SameSite`）全程明文过网。同网段嗅探即可拿管理凭据。

---

## 5. 与 1089.net.cn 的关联（系统性风险）

| | www.dzwy.cn | www.1089.net.cn |
|---|---|---|
| 定位 | 缔姿科技**官网** | 保险经纪**业务中台** |
| 技术栈 | Sitestar PHP CMS（2012） | Vue 2 + Spring Boot（现代） |
| 主机 | `109.206.247.65` | 独立域名 |
| 关联证据 | 页脚写 `1089.net.cn`；后台页脚 `Copyright © 2012 1089.net.cn` | 页脚同主体 |

**这是典型的"木桶最短板"结构**：攻击者不会先啃现代 Java 中台，会先打这个 2012 年的 PHP 官网。一旦官网被拿下（可能通过后台弱口令→上传→webshell），攻击者获得的可能是：

- 同主机上的其他站点资源
- 公司邮箱/客服 QQ（页面暴露 `370537269`）
- 内部系统链接与凭证（官网常放内网跳转）

**官网不应被视为"只是宣传页"。它是同一主体的外部入口，安全等级必须与业务系统对齐。**

---

## 6. 后续测试路线（`hack` 步骤 3，按 ROI 排序）

> 以下全部需要你明确授权才能执行。当前已完成的是「只读测绘」，未做任何爆破/上传/写入。

| # | 测试 | 技能 | 前置条件 | 具体动作 |
|---|---|---|---|---|
| 1 | 后台弱口令 | `authbypass-authentication-flaws` | 需授权 | 因 D-02 验证码失效，仅需 `login_user`+`login_pwd` 两字段。用 `admin/admin`、`admin/123456`、`1089/1089` 等 **≤10 组**、间隔 ≥5s |
| 2 | 验证码逻辑闭环 | `authbypass` | 需授权 | 复现 3 次：`rand_rs` 空 / 错值 / 同 session 复用正确值，确认是"服务端不校验"还是"仅校验过期" |
| 3 | 后台文件上传 → webshell | `upload-insecure-files` | 需有效后台账号 | Sitestar 后台的 `show_imgpicker` 家族（图谱已定位），测双扩展名/`.php.jpg`/Content-Type 绕过 |
| 4 | `_f` 开放重定向 | `open-redirect` | 需有效会员账号 | 构造 `_f=http://evil.example`，登录后观察跳转目标 |
| 5 | 前台会员爆破 / 用户枚举 | `authbypass` | 需授权 | 无验证码（D-03），先测不同用户名的响应差异判断枚举 |
| 6 | FCKeditor 上传绕过 | `upload-insecure-files` | 需后台 | 图谱确认后台有 FCKeditorAPI 引用，测 `connector.php` 是否可达 |
| 7 | 文章/单页 ID 遍历 | `idor-broken-object-authorization` | 无（只读） | `article_id` 1–145、`sc_id` 1–25 逐一遍历，找未发布/草稿/含内部信息的内容 |
| 8 | 留言板 XSS / 存储型注入 | `xss-cross-site-scripting` | 需提交能力 | `mod_message&_a=form`（当前被 WAF 挡，需先确认正常提交路径） |
| 9 | Sitestar 公开漏洞库比对 | `recon` §13 | 无 | 用 `sitestar 建站之星 漏洞` 检索公开 PoC，比对当前 `_m` 路由表 |
| 10 | 同主机旁站 | `recon` | 需授权 | `109.206.247.65` 反查域名，判断共享主机风险 |

---

## 7. 复现命令汇总

```bash
# 所有命令必须绕代理
export CURL="curl --noproxy '*'"

# ---------- D-01 后台入口暴露 ----------
$CURL -s -o /dev/null -w '%{http_code} %{size_download}\n' \
  -H 'User-Agent: Mozilla/5.0' 'http://www.dzwy.cn/admin/'
# 期望（现状）：200 3920
# 期望（修复后）：403 / 401 / 或 404（IP 白名单 + 路径改名后）

# ---------- D-02 验证码逻辑缺陷（单发，勿连续打） ----------
$CURL -s -X POST 'http://www.dzwy.cn/admin/index.php' \
  -H 'Referer: http://www.dzwy.cn/admin/' \
  --data '_m=frontpage&_a=dologin&_r=_ajax&login_user=test&login_pwd=test&rand_rs=test'
# 现状：{"result":"ERROR","errmsg":"用户名和密码不匹配！"}   ← 验证码 test 被放过
# 修复后：{"result":"ERROR","errmsg":"验证码错误"}

# ---------- D-03 前台会员登录无验证码 ----------
$CURL -s -X POST 'http://www.dzwy.cn/index.php' \
  --data '_m=mod_auth&_a=dologin&_r=_ajax&login_user=test&login_pwd=test'
# → {"result":"ERROR","errmsg":"用户名和密码不匹配！"}

# ---------- D-04 _f 开放重定向（需有效账号） ----------
# http://www.dzwy.cn/index.php?_m=mod_auth&_a=loginform&_f=http%3A%2F%2Fevil.example%2F
# 登录成功后观察是否跳到 evil.example

# ---------- D-05 已收敛项回归 ----------
$CURL -s -o /dev/null -w '%{http_code}\n' 'http://www.dzwy.cn/upload/'    # 403
$CURL -s -o /dev/null -w '%{http_code}\n' 'http://www.dzwy.cn/data/'      # 403

# ---------- D-06 验证码 OCR 可行性 ----------
$CURL -s -o cap.jpg 'http://www.dzwy.cn/captcha.php'
# 65x18 px 算术题，无干扰线，Tesseract 可直接识别

# ---------- D-07 TLS 缺失 ----------
$CURL -s -o /dev/null -w '%{http_code}\n' --max-time 10 'https://www.dzwy.cn/'   # 000
```

---

## 8. 证据清单

| 文件 | 内容 |
|---|---|
| `homepage.html` (26.7 KB) | 首页完整 HTML（含 `Power by 建站之星` 指纹） |
| `admin_login.html` (3.9 KB) | 后台登录页（认证协议 + `check_login_info` 前端逻辑） |
| `a_loginform.html` (22.2 KB) | 前台会员登录页（无验证码证据） |
| `helper.js` (20.2 KB) | 全站唯一 JS 公共库（`_ajax_submit` / FCKeditorAPI / `_reform_url`） |
| `r_base.html` (22.8 KB) | 文章正文基线（200 / 22807 B） |
| `r_and11.html` (23 B) | WAF 拦截响应正文 `access violation error!` |
| `cap_1.jpg` / `cap_3.jpg` | 验证码样本（65×18 JSESSION 算术题） |
| `ck.txt` | 验证码测试用 cookie jar |
| `links.txt` (45 条) | 首页全部链接（含 `_m`/`_a` 参数） |
| `replica/` | 喂给 `codebase-memory` 的索引树（项目名 `dzwy-sitestar`） |

## 9. 研究边界（必须随报告一起交付）

1. **未做爆破**：后台/前台各只提交 **1 次**假凭据，用于确认认证协议与验证码行为
2. **未做 SQLi**：4 次尝试全部被 WAF 拦截后主动停手（见 §0），未继续试探
3. **未做上传**：无后台账号
4. **未验证 D-04**：需要有效账号
5. **D-02 结论强度**：单次观察（验证码填 `test` 仍进入密码比对），**需 2–3 次受控复现闭环**
6. **`upload/image/test.php` 返回 404 不能证明上传目录禁止执行 PHP** —— 那只是"不存在的文件"，必须真实上传样本才能判定

## 10. `codebase-memory` 使用记录

```
项目名: dzwy-sitestar    root: 临时文件/dzwy/replica    mode: fast
nodes: 74   edges: 126   status: ready
labels: Function 59 / File 4 / Module 4 / Folder 3 / Variable 2 / Branch 1 / Project 1
edges:  DEFINES 65 / CALLS 43 / USAGE 7 / CALL_REFERENCE 4 / CONTAINS_FILE 4 / CONTAINS_FOLDER 2 / HAS_BRANCH 1
parse_partial: 2（homepage.html:563, member_login.html:565 — HTML 内嵌 script 边界）
```

**与 1089 那次对比，这次图谱好用得多**，原因是**源码未压缩**：

| | net1089-frontend（压缩产物） | dzwy-sitestar（原始源码） |
|---|---|---|
| 覆盖率 | 1383 函数 / 97 of 147 文件 | 59 函数 / 4 of 4 文件 |
| 具名符号 | 大量单字母（`a`/`n`/`p`） | 全部语义化（`_ajax_submit`/`check_login_info`/`show_imgpicker`） |
| 可用性 | 只能看规模 | **能直接定位到登录回调链、上传弹窗族、URL 跳转链** |

有效能力实测：

- `get_architecture` → 2 层（`html` internal ↔ `js` core，fan-in 10）+ 9 个函数簇，**直接给出"哪些函数属于同一业务子系统"**
- `trace_path` → 对 `check_login_info` 返回 `ambiguous` 并列 2 个候选（后台/前台各一个，同名），选一个后给出 6 条调用边（`check_login_info → _ajax_submit`，line 93）
- `get_code_snippet` → `_ajax_submit` 全文（含 `timeout: 600000` 与 2010 年注释）
- `query_graph` → `Variable` 标签只有 2 个（`topMenuNum`），说明对 HTML 内变量的覆盖有限

→ **结论：`codebase-memory` 对未压缩源码的价值远高于压缩产物。做 Web 目标测绘时，优先找未压缩的 `helper.js` / 模板源码，而不是先索引压缩 bundle。**
