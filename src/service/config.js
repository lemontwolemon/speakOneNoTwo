/**
 * 接口请求配置文件
 */

// 基础配置
export const BASE_CONFIG = {
  // 基础URL - 从环境变量获取，如果没有则使用默认值
  BASE_URL: import.meta.env.VITE_APP_BASE_URL,

  // 请求超时时间 - 从环境变量获取
  TIMEOUT: Number(import.meta.env.VITE_APP_TIMEOUT),

  // 请求头配置
  HEADERS: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },

  // 文件上传配置
  UPLOAD_CONFIG: {
    // 文件大小限制 (单位: MB)
    MAX_SIZE: 10,
    // 允许的文件类型
    ALLOWED_TYPES: [
      "image/jpeg",
      "image/png",
      "image/gif",
      "image/webp",
      "application/pdf",
      "text/plain",
    ],
    // 上传超时时间
    TIMEOUT: 30000,
  },
};

// 状态码配置
export const STATUS_CODE = {
  SUCCESS: 200,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  NOT_FOUND: 404,
  SERVER_ERROR: 500,
};

// 错误信息配置
export const ERROR_MESSAGES = {
  NETWORK_ERROR: "网络连接失败，请检查网络设置",
  TIMEOUT_ERROR: "请求超时，请稍后重试",
  UPLOAD_ERROR: "文件上传失败",
  UPLOAD_SIZE_ERROR: "文件大小超出限制",
  UPLOAD_TYPE_ERROR: "文件类型不支持",
  UNAUTHORIZED: "登录已过期，请重新登录",
  FORBIDDEN: "没有权限访问该资源",
  NOT_FOUND: "请求的资源不存在",
  SERVER_ERROR: "服务器内部错误",
  UNKNOWN_ERROR: "未知错误",
  ALLOWED_ERROR: "缺少请求头 coupleId",
};
