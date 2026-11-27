/**
 * API接口定义
 */
import { get, post, upload } from "./request.js";
import { chooseAndUploadImage } from "./upload.js";

export const userApi = {
  login: (data) => post("/wechat/login", data),
  getById: (id) => post("/user/getUserById", { id }),
  update: (data) => post("/user/update", data),
  bindSpouse: (spouseId) => post("/user/bindSpouse", { spouseId }),
};

export const locationApi = {
  get: () => post("/location/list"),
  add: (data) => post("/location/add", data),
};

export const foodApi = {
  add: (data) => post("/food/add", data),
  get: (page) => post("/food/list", { page }),
  getById: (id) => post("/food/getById", { id }),
};

export const recordApi = {
  get: (page, pageSize) => post("/record/list", { page, pageSize }),
};

export const fileApi = {
  uploadImage: (filePath, formData = {}) =>
    upload({
      url: "/file/upload",
      filePath,
      name: "file",
      formData,
    }),
};

/**
 * 演示API接口
 */
// export const demoApi = {
//   getUserInfo: () => get("/api/user/info"),

//   login: (data) => post("/login", data),

//   uploadImage: (filePath, formData = {}) =>
//     upload({
//       url: "/api/upload/image",
//       filePath,
//       name: "image",
//       formData,
//     }),

//   chooseAndUploadImage: (options = {}) =>
//     chooseAndUploadImage({
//       uploadUrl: "/api/upload/image",
//       ...options,
//     }),
// };
