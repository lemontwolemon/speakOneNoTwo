/**
 * 请求工具函数
 */
import { BASE_CONFIG, STATUS_CODE, ERROR_MESSAGES } from "./config.js";

/**
 * 显示加载提示
 */
const showLoading = (title = "加载中...") => {
  uni.showLoading({
    title,
    mask: true,
  });
};

/**
 * 隐藏加载提示
 */
const hideLoading = () => {
  uni.hideLoading();
};

/**
 * 显示错误提示
 */
const showError = (message) => {
  if (message === ERROR_MESSAGES.ALLOWED_ERROR) {
    return;
  }
  uni.showToast({
    title: message,
    icon: "none",
    duration: 2000,
  });
};

/**
 * 获取token
 */
const getToken = () => {
  return uni.getStorageSync("token") || "";
};

/**
 * 获取openid
 */
const getOpenid = () => {
  const res = uni.getStorageSync("openid") || "";
  if (res) {
    return JSON.parse(res).value;
  }
  return "";
};

/**
 * 获取coupleId
 */
const getCoupleId = () => {
  const res = uni.getStorageSync("userInfo") || "";
  if (res) {
    return JSON.parse(res).value.coupleId;
  }
  return "";
};

/**
 * 设置token
 */
const setToken = (token) => {
  uni.setStorageSync("token", token);
};

/**
 * 清除token
 */
const clearToken = () => {
  uni.removeStorageSync("token");
};

/**
 * 处理响应数据
 */
const handleResponse = (response) => {
  const { statusCode, data } = response;

  // 隐藏加载提示
  hideLoading();

  // 根据状态码处理
  switch (statusCode) {
    case STATUS_CODE.SUCCESS:
      return {
        pagination: data.pagination || null,
        success: true,
        data: data.data || data,
        message: data.message || "请求成功",
      };

    case STATUS_CODE.UNAUTHORIZED:
      clearToken();
      showError(ERROR_MESSAGES.UNAUTHORIZED);
      return {
        success: false,
        data: null,
        message: ERROR_MESSAGES.UNAUTHORIZED,
      };

    case STATUS_CODE.FORBIDDEN:
      showError(ERROR_MESSAGES.FORBIDDEN);
      return {
        success: false,
        data: null,
        message: ERROR_MESSAGES.FORBIDDEN,
      };

    case STATUS_CODE.NOT_FOUND:
      showError(ERROR_MESSAGES.NOT_FOUND);
      return {
        success: false,
        data: null,
        message: ERROR_MESSAGES.NOT_FOUND,
      };

    case STATUS_CODE.SERVER_ERROR:
      showError(ERROR_MESSAGES.SERVER_ERROR);
      return {
        success: false,
        data: null,
        message: ERROR_MESSAGES.SERVER_ERROR,
      };

    default:
      showError(data.message || ERROR_MESSAGES.UNKNOWN_ERROR);
      return {
        success: false,
        data: null,
        message: data.message || ERROR_MESSAGES.UNKNOWN_ERROR,
      };
  }
};

/**
 * 处理请求错误
 */
const handleError = (error) => {
  hideLoading();

  let message = ERROR_MESSAGES.UNKNOWN_ERROR;

  if (error.errMsg) {
    if (error.errMsg.includes("timeout")) {
      message = ERROR_MESSAGES.TIMEOUT_ERROR;
    } else if (error.errMsg.includes("fail")) {
      message = ERROR_MESSAGES.NETWORK_ERROR;
    }
  }

  showError(message);

  return {
    success: false,
    data: null,
    message,
  };
};

/**
 * 构建完整URL
 */
const buildUrl = (url) => {
  if (url.startsWith("http")) {
    return url;
  }
  return `${BASE_CONFIG.BASE_URL}${url.startsWith("/") ? url : "/" + url}`;
};

/**
 * 构建请求头
 */
const buildHeaders = (customHeaders = {}) => {
  const token = getToken();
  const openid = getOpenid();
  const coupleid = getCoupleId();
  const headers = {
    ...BASE_CONFIG.HEADERS,
    ...customHeaders,
  };

  // 微信小程序特殊处理
  if (typeof wx !== "undefined" && wx.getSystemInfoSync) {
    // 在微信小程序环境中，移除可能导致问题的请求头
    delete headers["Content-Type"];
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  if (openid) {
    headers.openid = openid;
  }

  if (coupleid) {
    headers.coupleid = coupleid;
  }

  return headers;
};

/**
 * 通用请求方法
 */
const request = (options) => {
  return new Promise((resolve) => {
    const {
      url,
      method = "GET",
      data = {},
      headers = {},
      showLoading: showLoadingFlag = true,
      loadingText = "加载中...",
    } = options;

    // 显示加载提示
    if (showLoadingFlag) {
      showLoading(loadingText);
    }

    // 检查网络状态
    uni.getNetworkType({
      success: (networkRes) => {
        if (networkRes.networkType === "none") {
          hideLoading();
          showError("网络连接不可用，请检查网络设置");
          resolve({
            success: false,
            data: null,
            message: "网络连接不可用",
          });
          return;
        }

        // 发起请求
        uni.request({
          url: buildUrl(url),
          method: method.toUpperCase(),
          data,
          header: buildHeaders(headers),
          timeout: BASE_CONFIG.TIMEOUT,
          success: (response) => {
            resolve(handleResponse(response));
          },
          fail: (error) => {
            console.log(error);
            resolve(handleError(error));
          },
        });
      },
      fail: () => {
        // 如果无法获取网络状态，直接发起请求
        uni.request({
          url: buildUrl(url),
          method: method.toUpperCase(),
          data,
          header: buildHeaders(headers),
          timeout: BASE_CONFIG.TIMEOUT,
          success: (response) => {
            resolve(handleResponse(response));
          },
          fail: (error) => {
            resolve(handleError(error));
          },
        });
      },
    });
  });
};

/**
 * GET请求
 */
export const get = (url, params = {}, options = {}) => {
  return request({
    url,
    method: "GET",
    data: params,
    ...options,
  });
};

/**
 * POST请求
 */
export const post = (url, data = {}, options = {}) => {
  return request({
    url,
    method: "POST",
    data,
    ...options,
  });
};

/**
 * PUT请求
 */
export const put = (url, data = {}, options = {}) => {
  return request({
    url,
    method: "PUT",
    data,
    ...options,
  });
};

/**
 * DELETE请求
 */
export const del = (url, params = {}, options = {}) => {
  return request({
    url,
    method: "DELETE",
    data: params,
    ...options,
  });
};

/**
 * 文件上传
 */
export const upload = (options) => {
  return new Promise((resolve) => {
    const {
      url,
      filePath,
      name = "file",
      formData = {},
      headers = {},
      showLoading: showLoadingFlag = true,
      loadingText = "上传中...",
    } = options;

    // 显示加载提示
    if (showLoadingFlag) {
      showLoading(loadingText);
    }

    // 检查网络状态
    uni.getNetworkType({
      success: (networkRes) => {
        if (networkRes.networkType === "none") {
          hideLoading();
          showError("网络连接不可用，请检查网络设置");
          resolve({
            success: false,
            data: null,
            message: "网络连接不可用",
          });
          return;
        }

        // 发起上传请求
        uni.uploadFile({
          url: buildUrl(url),
          filePath,
          name,
          formData,
          header: buildHeaders(headers),
          timeout: BASE_CONFIG.UPLOAD_CONFIG.TIMEOUT,
          success: (response) => {
            try {
              const data = JSON.parse(response.data);
              resolve(
                handleResponse({
                  statusCode: response.statusCode,
                  data,
                })
              );
            } catch (error) {
              resolve(
                handleError({
                  errMsg: "数据解析失败",
                })
              );
            }
          },
          fail: (error) => {
            resolve(handleError(error));
          },
        });
      },
      fail: () => {
        // 如果无法获取网络状态，直接发起上传请求
        uni.uploadFile({
          url: buildUrl(url),
          filePath,
          name,
          formData,
          header: buildHeaders(headers),
          timeout: BASE_CONFIG.UPLOAD_CONFIG.TIMEOUT,
          success: (response) => {
            try {
              const data = JSON.parse(response.data);
              resolve(
                handleResponse({
                  statusCode: response.statusCode,
                  data,
                })
              );
            } catch (error) {
              resolve(
                handleError({
                  errMsg: "数据解析失败",
                })
              );
            }
          },
          fail: (error) => {
            resolve(handleError(error));
          },
        });
      },
    });
  });
};

/**
 * 批量文件上传
 */
export const uploadMultiple = async (files, options = {}) => {
  const results = [];

  for (let i = 0; i < files.length; i++) {
    const file = files[i];
    const result = await upload({
      ...options,
      filePath: file.path || file,
      formData: {
        ...options.formData,
        index: i,
      },
    });
    results.push(result);
  }

  return results;
};

/**
 * 检查文件是否符合要求
 */
export const validateFile = (file) => {
  const { MAX_SIZE, ALLOWED_TYPES } = BASE_CONFIG.UPLOAD_CONFIG;

  // 检查文件大小
  if (file.size && file.size > MAX_SIZE * 1024 * 1024) {
    return {
      valid: false,
      message: `${ERROR_MESSAGES.UPLOAD_SIZE_ERROR}，最大支持${MAX_SIZE}MB`,
    };
  }

  // 检查文件类型
  if (file.type && !ALLOWED_TYPES.includes(file.type)) {
    return {
      valid: false,
      message: `${
        ERROR_MESSAGES.UPLOAD_TYPE_ERROR
      }，支持的类型：${ALLOWED_TYPES.join(", ")}`,
    };
  }

  return {
    valid: true,
    message: "文件验证通过",
  };
};

// 导出工具函数
export {
  getToken,
  setToken,
  clearToken,
  getOpenid,
  showLoading,
  hideLoading,
  showError,
};
