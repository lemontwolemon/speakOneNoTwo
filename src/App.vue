<script>
import { userApi } from "@/service";
import { Storage } from "@/utils";
import { useUserStore } from "@/store/user.Store";

const login = async (userStore) => {
  userStore.setLoading(true);

  try {
    uni.login({
      success: async (res) => {
        if (res.errMsg === "login:ok") {
          const result = await userApi.login({
            code: res.code,
          });
          if (result.success) {
            Storage.set("openid", result.data.openid);
            userStore.setUserInfo(result.data.userInfo);

            if (result.data.userInfo.spouseId) {
              const otherUserInfo = await userApi.getById(
                result.data.userInfo.spouseId
              );
              Storage.set("otherUserInfo", otherUserInfo.data);
            }
          }
        }
      },
      fail: () => {
        userStore.setLoading(false);
      },
    });
  } catch (error) {
    console.error("登录失败:", error);
    userStore.setLoading(false);
  }
};

export default {
  onLaunch: function () {
    console.log("App Launch");

    // 在 onLaunch 中初始化用户信息
    try {
      const userStore = useUserStore();

      // 初始化用户信息
      userStore.initUserInfo();

      // 如果没有用户信息，则进行登录
      if (!userStore.hasUserInfo) {
        login(userStore);
      }
    } catch (error) {
      console.error("初始化用户信息失败:", error);
    }
  },
  onShow: function () {
    console.log("App Show");
  },
  onHide: function () {
    console.log("App Hide");
  },
};
</script>
