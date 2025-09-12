# Service 接口请求封装

这是一个为 uni-app 项目设计的完整接口请求封装，包含文件上传功能。

## 文件结构

```
src/service/
├── config.js          # 配置文件
├── request.js         # 请求工具函数
├── upload.js          # 文件上传工具函数
├── api.js            # API接口定义
├── index.js          # 入口文件
└── README.md         # 说明文档
```

## 功能特性

### 1. 基础请求功能

- 支持 GET、POST、PUT、DELETE 请求
- 自动处理请求头和认证
- 统一的错误处理和响应格式
- 支持请求拦截和响应拦截
- 自动显示加载提示

### 2. 文件上传功能

- 支持图片、视频、文件上传
- 支持单文件和批量上传
- 文件类型和大小验证
- 图片压缩功能
- 选择文件并上传的便捷方法

### 3. 工具函数

- 图片预览和保存
- 文件信息获取
- Token 管理
- 错误提示

## 使用方法

### 1. 基础配置

在 `config.js` 中修改基础配置：

```javascript
export const BASE_CONFIG = {
  BASE_URL: 'https://your-api-domain.com', // 修改为你的API地址
  TIMEOUT: 10000, // 请求超时时间
  UPLOAD_CONFIG: {
    MAX_SIZE: 10, // 文件大小限制(MB)
    ALLOWED_TYPES: ['image/jpeg', 'image/png', 'image/gif'], // 允许的文件类型
  },
}
```

### 2. 在页面中使用

```javascript
// 导入API
import api from '@/service'

// 或者按需导入
import { userApi, uploadApi } from '@/service'

// 使用示例
export default {
  methods: {
    // 用户登录
    async login() {
      const result = await api.user.login({
        username: 'test',
        password: '123456',
      })

      if (result.success) {
        console.log('登录成功', result.data)
      }
    },

    // 上传图片
    async uploadImage() {
      const result = await api.upload.chooseAndUploadImage({
        count: 1,
        uploadUrl: '/api/upload/image',
      })

      if (result.success) {
        console.log('上传成功', result.data)
      }
    },

    // 批量上传图片
    async uploadMultipleImages() {
      const result = await api.upload.chooseAndUploadImage({
        count: 9,
        uploadUrl: '/api/upload/image',
      })

      if (result.success) {
        console.log('批量上传成功', result.data)
      }
    },
  },
}
```

### 3. 直接使用请求工具

```javascript
import { get, post, upload } from '@/service'

// GET请求
const result = await get('/api/user/info')

// POST请求
const result = await post('/api/user/login', {
  username: 'test',
  password: '123456',
})

// 文件上传
const result = await upload({
  url: '/api/upload/image',
  filePath: 'temp_file_path',
  name: 'image',
})
```

### 4. 文件上传工具

```javascript
import {
  chooseAndUploadImage,
  chooseAndUploadVideo,
  chooseAndUploadFile,
  compressImage,
  previewImage,
} from '@/service'

// 选择并上传图片
const result = await chooseAndUploadImage({
  count: 1,
  sizeType: ['original', 'compressed'],
  sourceType: ['album', 'camera'],
})

// 选择并上传视频
const result = await chooseAndUploadVideo({
  sourceType: ['album', 'camera'],
  maxDuration: 60,
})

// 选择并上传文件
const result = await chooseAndUploadFile()

// 压缩图片
const result = await compressImage('temp_file_path', 0.8)

// 预览图片
previewImage(['url1', 'url2'], 0)
```

## API 接口说明

### 用户相关 (userApi)

- `login(data)` - 用户登录
- `register(data)` - 用户注册
- `getUserInfo()` - 获取用户信息
- `updateUserInfo(data)` - 更新用户信息
- `changePassword(data)` - 修改密码
- `logout()` - 用户登出
- `uploadAvatar(filePath, formData)` - 上传头像
- `chooseAndUploadAvatar(options)` - 选择并上传头像

### 文件上传 (uploadApi)

- `uploadImage(filePath, formData)` - 上传图片
- `uploadVideo(filePath, formData)` - 上传视频
- `uploadFile(filePath, formData)` - 上传文件
- `uploadImages(filePaths, formData)` - 批量上传图片
- `chooseAndUploadImage(options)` - 选择并上传图片
- `chooseAndUploadVideo(options)` - 选择并上传视频
- `chooseAndUploadFile(options)` - 选择并上传文件

### 内容相关 (contentApi)

- `getContentList(params)` - 获取内容列表
- `getContentDetail(id)` - 获取内容详情
- `createContent(data)` - 创建内容
- `updateContent(id, data)` - 更新内容
- `deleteContent(id)` - 删除内容
- `likeContent(id)` - 点赞内容
- `unlikeContent(id)` - 取消点赞
- `collectContent(id)` - 收藏内容
- `uncollectContent(id)` - 取消收藏
- `commentContent(id, data)` - 评论内容
- `getComments(id, params)` - 获取评论列表

### 其他接口

- `categoryApi` - 分类相关接口
- `searchApi` - 搜索相关接口
- `notificationApi` - 通知相关接口
- `systemApi` - 系统相关接口
- `statisticsApi` - 统计相关接口

## 响应格式

所有接口都返回统一的响应格式：

```javascript
{
  success: boolean,    // 请求是否成功
  data: any,          // 响应数据
  message: string     // 响应消息
}
```

## 错误处理

- 自动处理网络错误、超时错误
- 自动处理认证失败（401）
- 自动处理权限不足（403）
- 自动处理资源不存在（404）
- 自动处理服务器错误（500）
- 文件上传时自动验证文件类型和大小

## 注意事项

1. 请根据实际项目需求修改 `config.js` 中的配置
2. 请根据实际 API 接口修改 `api.js` 中的接口定义
3. 文件上传需要确保服务器端支持相应的文件类型和大小限制
4. 建议在项目启动时检查网络权限和存储权限
5. 可以根据需要添加更多的拦截器和工具函数
