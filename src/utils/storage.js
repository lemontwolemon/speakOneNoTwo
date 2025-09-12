/**
 * Storage 存储工具封装
 * 支持同步和异步操作，支持过期时间
 */

// 内部辅助函数
const setStorage = (key, value, expire = null) => {
  try {
    const data = {
      value,
      expire: expire ? Date.now() + expire : null,
    }
    uni.setStorageSync(key, JSON.stringify(data))
    return true
  } catch (error) {
    console.error('存储数据失败:', error)
    return false
  }
}

const getStorage = (key, defaultValue = null) => {
  try {
    const dataStr = uni.getStorageSync(key)
    if (!dataStr) {
      return defaultValue
    }

    const data = JSON.parse(dataStr)

    // 检查是否过期
    if (data.expire && Date.now() > data.expire) {
      // 数据已过期，删除并返回默认值
      removeStorage(key)
      return defaultValue
    }

    return data.value
  } catch (error) {
    console.error('获取数据失败:', error)
    return defaultValue
  }
}

const removeStorage = (key) => {
  try {
    uni.removeStorageSync(key)
    return true
  } catch (error) {
    console.error('删除数据失败:', error)
    return false
  }
}

const clearStorage = () => {
  try {
    uni.clearStorageSync()
    return true
  } catch (error) {
    console.error('清空数据失败:', error)
    return false
  }
}

const getStorageInfo = () => {
  try {
    return uni.getStorageInfoSync()
  } catch (error) {
    console.error('获取存储信息失败:', error)
    return null
  }
}

const hasStorage = (key) => {
  try {
    const dataStr = uni.getStorageSync(key)
    if (!dataStr) {
      return false
    }

    const data = JSON.parse(dataStr)

    // 检查是否过期
    if (data.expire && Date.now() > data.expire) {
      removeStorage(key)
      return false
    }

    return true
  } catch (error) {
    console.error('检查键是否存在失败:', error)
    return false
  }
}

/**
 * 存储工具类
 */
export class Storage {
  /**
   * 设置数据
   * @param {string} key 键名
   * @param {any} value 值
   * @param {number} expire 过期时间（毫秒）
   */
  static set(key, value, expire = null) {
    return setStorage(key, value, expire)
  }

  /**
   * 获取数据
   * @param {string} key 键名
   * @param {any} defaultValue 默认值
   */
  static get(key, defaultValue = null) {
    return getStorage(key, defaultValue)
  }

  /**
   * 删除数据
   * @param {string} key 键名
   */
  static remove(key) {
    return removeStorage(key)
  }

  /**
   * 清空所有数据
   */
  static clear() {
    return clearStorage()
  }

  /**
   * 检查键是否存在
   * @param {string} key 键名
   */
  static has(key) {
    return hasStorage(key)
  }

  /**
   * 获取存储信息
   */
  static info() {
    return getStorageInfo()
  }
}

// 默认导出
export default Storage
