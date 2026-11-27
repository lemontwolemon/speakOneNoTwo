# 微信小程序网络请求问题排查指南

## 问题描述

当在微信开发者工具中看到 "Provisional headers are shown" 错误时，通常表示网络请求被阻止或存在跨域问题。

## 解决方案

### 1. 环境变量配置

在项目根目录创建 `.env.development` 文件：

```env
# API基础URL - 请替换为您的实际API地址
VITE_APP_BASE_URL=https://your-api-domain.com/api

# 请求超时时间（毫秒）
VITE_APP_TIMEOUT=10000

# 应用标题
VITE_APP_TITLE=Speak One No Two
```

### 2. 微信小程序配置

确保在微信开发者工具中：

1. **检查域名配置**：

   - 在微信公众平台配置服务器域名
   - 将您的 API 域名添加到 request 合法域名列表

2. **检查网络环境**：

   - 确保网络连接正常
   - 检查防火墙设置

3. **检查请求头**：
   - 避免使用不支持的请求头
   - 在微信小程序环境中会自动移除 `Content-Type` 等可能冲突的请求头

### 3. 代码改进

已完成的改进包括：

- ✅ 添加了网络状态检查
- ✅ 改进了错误处理机制
- ✅ 优化了微信小程序兼容性
- ✅ 添加了 CORS 配置
- ✅ 修复了文件上传逻辑

### 4. 调试步骤

1. **检查控制台错误**：

   ```javascript
   console.log("请求URL:", buildUrl(url));
   console.log("请求头:", buildHeaders(headers));
   ```

2. **检查网络面板**：

   - 查看请求是否发出
   - 检查响应状态码
   - 查看响应头信息

3. **测试 API 连通性**：
   ```javascript
   // 在控制台测试
   uni.request({
     url: "https://your-api-domain.com/api/test",
     success: (res) => console.log("API测试成功:", res),
     fail: (err) => console.log("API测试失败:", err),
   });
   ```

### 5. 常见问题

**Q: 为什么会出现 "Provisional headers are shown"？**
A: 这通常是因为：

- 网络请求被 CORS 策略阻止
- 请求头配置不当
- 目标服务器未正确响应
- 微信小程序域名白名单未配置

**Q: 如何解决跨域问题？**
A:

- 在服务器端配置 CORS 头
- 使用代理服务器
- 确保域名在微信小程序白名单中

**Q: 文件上传失败怎么办？**
A:

- 检查文件大小限制
- 确认文件类型支持
- 验证上传接口参数
- 检查网络连接状态

### 6. 联系支持

如果问题仍然存在，请提供：

- 完整的错误日志
- 网络请求详情
- 微信开发者工具版本
- 项目配置信息
