/**
 * 文件上传工具函数
 */
import { upload, uploadMultiple, validateFile } from './request.js'
import { BASE_CONFIG } from './config.js'

/**
 * 选择并上传图片
 */
export const chooseAndUploadImage = (options = {}) => {
  return new Promise((resolve) => {
    const {
      count = 1,
      sizeType = ['original', 'compressed'],
      sourceType = ['album', 'camera'],
      uploadUrl = '/api/upload/image',
      formData = {},
      headers = {},
      showLoading = true,
      loadingText = '上传图片中...',
    } = options

    // 选择图片
    uni.chooseImage({
      count,
      sizeType,
      sourceType,
      success: async (res) => {
        const tempFilePaths = res.tempFilePaths

        // 验证文件
        for (let i = 0; i < tempFilePaths.length; i++) {
          const file = {
            path: tempFilePaths[i],
            size: res.tempFiles[i].size,
            type: res.tempFiles[i].type || 'image/jpeg',
          }

          const validation = validateFile(file)
          if (!validation.valid) {
            uni.showToast({
              title: validation.message,
              icon: 'none',
              duration: 2000,
            })
            resolve({
              success: false,
              data: null,
              message: validation.message,
            })
            return
          }
        }

        // 上传文件
        if (count === 1) {
          // 单张图片上传
          const result = await upload({
            url: uploadUrl,
            filePath: tempFilePaths[0],
            formData,
            headers,
            showLoading,
            loadingText,
          })
          resolve(result)
        } else {
          // 多张图片上传
          const files = tempFilePaths.map((path, index) => ({
            path,
            size: res.tempFiles[index].size,
            type: res.tempFiles[index].type || 'image/jpeg',
          }))

          const results = await uploadMultiple(files, {
            url: uploadUrl,
            formData,
            headers,
            showLoading,
            loadingText,
          })

          // 检查所有上传结果
          const successResults = results.filter((result) => result.success)
          const failedResults = results.filter((result) => !result.success)

          resolve({
            success: failedResults.length === 0,
            data: successResults.map((result) => result.data),
            message:
              failedResults.length === 0
                ? '所有图片上传成功'
                : `${successResults.length}张图片上传成功，${failedResults.length}张上传失败`,
          })
        }
      },
      fail: (error) => {
        uni.showToast({
          title: '选择图片失败',
          icon: 'none',
          duration: 2000,
        })
        resolve({
          success: false,
          data: null,
          message: '选择图片失败',
        })
      },
    })
  })
}

/**
 * 选择并上传视频
 */
export const chooseAndUploadVideo = (options = {}) => {
  return new Promise((resolve) => {
    const {
      sourceType = ['album', 'camera'],
      maxDuration = 60,
      uploadUrl = '/api/upload/video',
      formData = {},
      headers = {},
      showLoading = true,
      loadingText = '上传视频中...',
    } = options

    // 选择视频
    uni.chooseVideo({
      sourceType,
      maxDuration,
      success: async (res) => {
        const file = {
          path: res.tempFilePath,
          size: res.size,
          type: 'video/mp4',
        }

        // 验证文件
        const validation = validateFile(file)
        if (!validation.valid) {
          uni.showToast({
            title: validation.message,
            icon: 'none',
            duration: 2000,
          })
          resolve({
            success: false,
            data: null,
            message: validation.message,
          })
          return
        }

        // 上传视频
        const result = await upload({
          url: uploadUrl,
          filePath: res.tempFilePath,
          formData,
          headers,
          showLoading,
          loadingText,
        })
        resolve(result)
      },
      fail: (error) => {
        uni.showToast({
          title: '选择视频失败',
          icon: 'none',
          duration: 2000,
        })
        resolve({
          success: false,
          data: null,
          message: '选择视频失败',
        })
      },
    })
  })
}

/**
 * 选择并上传文件
 */
export const chooseAndUploadFile = (options = {}) => {
  return new Promise((resolve) => {
    const {
      uploadUrl = '/api/upload/file',
      formData = {},
      headers = {},
      showLoading = true,
      loadingText = '上传文件中...',
    } = options

    // 选择文件
    uni.chooseMessageFile({
      count: 1,
      type: 'file',
      success: async (res) => {
        const file = res.tempFiles[0]

        // 验证文件
        const validation = validateFile(file)
        if (!validation.valid) {
          uni.showToast({
            title: validation.message,
            icon: 'none',
            duration: 2000,
          })
          resolve({
            success: false,
            data: null,
            message: validation.message,
          })
          return
        }

        // 上传文件
        const result = await upload({
          url: uploadUrl,
          filePath: file.path,
          formData,
          headers,
          showLoading,
          loadingText,
        })
        resolve(result)
      },
      fail: (error) => {
        uni.showToast({
          title: '选择文件失败',
          icon: 'none',
          duration: 2000,
        })
        resolve({
          success: false,
          data: null,
          message: '选择文件失败',
        })
      },
    })
  })
}

/**
 * 压缩图片
 */
export const compressImage = (filePath, quality = 0.8) => {
  return new Promise((resolve) => {
    uni.compressImage({
      src: filePath,
      quality,
      success: (res) => {
        resolve({
          success: true,
          data: res.tempFilePath,
          message: '图片压缩成功',
        })
      },
      fail: (error) => {
        resolve({
          success: false,
          data: null,
          message: '图片压缩失败',
        })
      },
    })
  })
}

/**
 * 获取图片信息
 */
export const getImageInfo = (filePath) => {
  return new Promise((resolve) => {
    uni.getImageInfo({
      src: filePath,
      success: (res) => {
        resolve({
          success: true,
          data: res,
          message: '获取图片信息成功',
        })
      },
      fail: (error) => {
        resolve({
          success: false,
          data: null,
          message: '获取图片信息失败',
        })
      },
    })
  })
}

/**
 * 预览图片
 */
export const previewImage = (urls, current = 0) => {
  uni.previewImage({
    urls,
    current: typeof current === 'number' ? current : urls.indexOf(current),
  })
}

/**
 * 保存图片到相册
 */
export const saveImageToPhotosAlbum = (filePath) => {
  return new Promise((resolve) => {
    uni.saveImageToPhotosAlbum({
      filePath,
      success: () => {
        uni.showToast({
          title: '保存成功',
          icon: 'success',
          duration: 2000,
        })
        resolve({
          success: true,
          data: null,
          message: '保存成功',
        })
      },
      fail: (error) => {
        uni.showToast({
          title: '保存失败',
          icon: 'none',
          duration: 2000,
        })
        resolve({
          success: false,
          data: null,
          message: '保存失败',
        })
      },
    })
  })
}

/**
 * 获取文件信息
 */
export const getFileInfo = (filePath) => {
  return new Promise((resolve) => {
    uni.getFileInfo({
      filePath,
      success: (res) => {
        resolve({
          success: true,
          data: res,
          message: '获取文件信息成功',
        })
      },
      fail: (error) => {
        resolve({
          success: false,
          data: null,
          message: '获取文件信息失败',
        })
      },
    })
  })
}
