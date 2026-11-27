import { defineConfig } from "vite";
import uni from "@dcloudio/vite-plugin-uni";

export default defineConfig({
  plugins: [uni()],
  server: {
    port: 3000,
    open: true,
    // 添加CORS配置
    cors: true,
    // 代理配置，解决跨域问题
    proxy: {
      "/api": {
        target: "https://api.sanqiu3.cn",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, "/api"),
      },
    },
  },
  define: {
    // 确保环境变量可以在客户端代码中访问
    __VUE_OPTIONS_API__: true,
    __VUE_PROD_DEVTOOLS__: false,
    // 定义环境变量默认值
    "import.meta.env.VITE_APP_BASE_URL": JSON.stringify(
      process.env.VITE_APP_BASE_URL || "https://api.sanqiu3.cn/api"
    ),
    "import.meta.env.VITE_APP_TIMEOUT": JSON.stringify(
      process.env.VITE_APP_TIMEOUT || "10000"
    ),
    "import.meta.env.VITE_APP_TITLE": JSON.stringify(
      process.env.VITE_APP_TITLE || "Speak One No Two"
    ),
  },
  // 微信小程序特殊配置
  build: {
    rollupOptions: {
      external: ["uni-app"],
    },
  },
});
