import { createSSRApp } from "vue";
import { createPinia } from "pinia";
import App from "./App";
import share from "./utils/share";

export function createApp() {
  const app = createSSRApp(App);
  const pinia = createPinia();
  app.use(pinia);
  app.mixin(share);

  return {
    app,
    pinia,
  };
}
