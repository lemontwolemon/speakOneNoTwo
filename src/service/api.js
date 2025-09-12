/**
 * API接口定义
 */
import { get, post, upload } from './request.js'
import { chooseAndUploadImage } from './upload.js'

/**
 * 演示API接口
 */
export const demoApi = {
  // 获取用户信息
  getUserInfo: () => get('/api/user/info'),

  // 用户登录
  login: (data) => post('/api/user/login', data),

  // 上传图片
  uploadImage: (filePath, formData = {}) =>
    upload({
      url: '/api/upload/image',
      filePath,
      name: 'image',
      formData,
    }),

  // 选择并上传图片
  chooseAndUploadImage: (options = {}) =>
    chooseAndUploadImage({
      uploadUrl: '/api/upload/image',
      ...options,
    }),
}
