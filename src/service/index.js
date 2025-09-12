/**
 * Service 入口文件
 * 统一导出所有接口和工具函数
 */

// 导出配置文件
export * from './config.js'

// 导出请求工具函数
export * from './request.js'

// 导出上传工具函数
export * from './upload.js'

// 导出API接口
export * from './api.js'

// 默认导出API接口（方便使用）
import { demoApi } from './api.js'

export default {
  demo: demoApi,
}
