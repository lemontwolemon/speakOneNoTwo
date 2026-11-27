# speakOneNoTwo

《说一不二》情侣互动小程序仓库：uni-app（Vue 3）微信小程序前端 + Flask 接口服务。

## 预览

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/01-home.jpg" width="260" alt="首页"><br>
      <sub>首页 · 恋爱天数</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/02-map.jpg" width="260" alt="生活的大风车"><br>
      <sub>生活的大风车 · 地图</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/03-food.jpg" width="260" alt="美食计划"><br>
      <sub>美食计划</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/04-profile.jpg" width="260" alt="个人中心"><br>
      <sub>个人中心 · 邀请另一半</sub>
    </td>
  </tr>
</table>

## 技术栈

### 前端

| 类别 | 技术 | 版本 |
| --- | --- | --- |
| 框架 | Vue 3（组合式 API，全部使用 `<script setup>`） | 3.5.11 |
| 跨端框架 | uni-app（DCloud） | 3.0.0-4000820240401001 |
| 构建工具 | Vite + `@dcloudio/vite-plugin-uni` | 4.3.5 |
| 状态管理 | Pinia（`user` / `tab` / `food` 三个 store） | 2.0.36 |
| 样式 | SCSS（`sass`，含 `src/uni.scss` 变量表） | 1.83 |
| 地图能力 | uni-app 内置 `<map>` 组件 + `uni.getLocation`，未引入第三方地图 SDK | — |
| 包管理 | npm（仓库使用 `package-lock.json`） | — |

目标平台：**微信小程序（`mp-weixin`）为主**，同时保留 H5、App 及多端小程序脚本。

### 后端（`server/`）

| 类别 | 技术 | 版本 |
| --- | --- | --- |
| 语言 | Python | 3.12 |
| Web 框架 | Flask（Blueprint 模块化路由） | 3.1.2 |
| 数据库 | MySQL + PyMySQL | 1.1.0 |
| 配置管理 | python-dotenv（`.env` → 环境变量） | 1.0.0 |
| 微信登录 | requests 调用 `jscode2session` 换取 openid | 2.31.0 |
| 文件上传 | Werkzeug `secure_filename` | 3.1.3 |

### 架构

- **前端**：`src/pages` 页面 → `src/components` 复用组件 → `src/store` Pinia 状态 → `src/service` 统一请求封装
- **后端**：`routes`（蓝图）→ `service`（`db_service`）→ `dao`（`BaseDAO` / `UserDAO` / `FileDAO`）→ MySQL
- **鉴权**：前端通过微信登录换取 `openid`，之后每个请求在请求头携带 `openid`（部分接口还需 `coupleid`），后端用 `@require_openid` 校验，缺失返回 401

### 运行环境

- Node.js 16+ 与 npm（Vite 4 的要求）
- Python 3.12 与 MySQL
- 微信开发者工具（预览、调试小程序端）

## 目录结构

```
speak-one-no-two/
├── src/                 前端源码
│   ├── pages/           页面（首页、地图、美食、个人中心）
│   ├── components/      复用组件
│   ├── custom-tab-bar/  自定义 tabBar
│   ├── store/           Pinia store（user / tab / food）
│   ├── service/         请求封装（request / api / config）
│   └── utils/           工具函数（分享、图片地址等）
├── public/
├── docs/
│   └── screenshots/     界面截图（README 预览用）
├── vite.config.js
├── server/              后端 Flask 服务
│   ├── app.py           应用工厂与入口
│   ├── config.py        配置（全部来自环境变量）
│   ├── routes/          接口蓝图（user / wechat / file / location / food / record）
│   ├── dao/             数据访问层
│   ├── service.py       数据库服务入口
│   ├── utils/           响应、分页、鉴权工具
│   └── .env.example     环境变量模板
└── README.md
```

## 前端：开发与构建

安装依赖：

```bash
npm install
```

微信小程序（主目标）：

```bash
npm run dev:mp-weixin     # 开发构建，产物在 dist/dev/mp-weixin
npm run build:mp-weixin   # 生产构建，产物在 dist/build/mp-weixin
```

用微信开发者工具导入对应的产物目录即可预览。

H5 与 App：

```bash
npm run dev:h5
npm run build:h5
npm run dev:app           # 另有 dev:app-android / dev:app-ios
```

接口地址通过 `.env` 注入（参考 `.env.example`）：

```
VITE_APP_BASE_URL=https://api.example.com/api
VITE_APP_TIMEOUT=10000
```

## 后端服务 (server/)

`server/` 是 Flask + MySQL 接口服务，默认监听 `http://0.0.0.0:5000`，接口前缀 `/api`。

### 启动

```bash
cd server
python -m venv venv
venv\Scripts\pip install -r requirements.txt   # Windows
# venv/bin/pip install -r requirements.txt     # macOS / Linux

# 复制配置模板并填写自己的数据库、微信小程序参数
copy .env.example .env

venv\Scripts\python app.py
```

### 环境变量

配置全部来自环境变量或 `server/.env`（该文件已被 `.gitignore` 排除，不会提交），参考 `server/.env.example`：

| 变量 | 说明 |
| --- | --- |
| `DB_HOST`、`DB_USER`、`DB_PASSWORD`、`DB_NAME`、`DB_CHARSET` | MySQL 连接参数 |
| `SECRET_KEY` | Flask 密钥 |
| `HOST`、`PORT`、`DEBUG`、`LOG_LEVEL` | 监听地址、端口、调试与日志级别 |
| `WECHAT_APPID`、`WECHAT_SECRET` | 微信小程序登录凭证 |
