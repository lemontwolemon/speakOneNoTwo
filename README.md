# speakOneNoTwo

《说一不二》小程序仓库

## Project setup

```
yarn install
```

### Compiles and hot-reloads for development

```
yarn serve
```

### Compiles and minifies for production

```
yarn build
```

### Customize configuration

See [Configuration Reference](https://cli.vuejs.org/config/).

## 后端服务 (server/)

`server/` 是 Flask + MySQL 接口服务。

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

服务默认监听 `http://0.0.0.0:5000`，接口前缀 `/api`。

### 环境变量

配置全部来自环境变量或 `server/.env`（该文件已被 `.gitignore` 排除，不会提交），参考 `server/.env.example`：

| 变量 | 说明 |
| --- | --- |
| `DB_HOST`、`DB_USER`、`DB_PASSWORD`、`DB_NAME`、`DB_CHARSET` | MySQL 连接参数 |
| `SECRET_KEY` | Flask 密钥 |
| `HOST`、`PORT`、`DEBUG`、`LOG_LEVEL` | 监听地址、端口、调试与日志级别 |
| `WECHAT_APPID`、`WECHAT_SECRET` | 微信小程序登录凭证 |
