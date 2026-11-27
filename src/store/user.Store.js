import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { Storage } from "@/utils";
import { userApi } from "@/service/api";

export const useUserStore = defineStore("user", () => {
  const userInfo = ref({});
  const isUserInfoLoaded = ref(false);
  const isLoading = ref(false);

  // 计算属性
  const hasUserInfo = computed(() => {
    return userInfo.value && Object.keys(userInfo.value).length > 0;
  });

  // 初始化用户信息
  const initUserInfo = () => {
    const storedUserInfo = Storage.get("userInfo", {});
    if (storedUserInfo && Object.keys(storedUserInfo).length > 0) {
      userInfo.value = storedUserInfo;
      isUserInfoLoaded.value = true;
    }
  };

  // 设置用户信息
  const setUserInfo = (newUserInfo) => {
    userInfo.value = newUserInfo;
    isUserInfoLoaded.value = true;
    Storage.set("userInfo", newUserInfo);
  };

  // 设置加载状态
  const setLoading = (loading) => {
    isLoading.value = loading;
  };

  // 从接口获取用户信息
  const fetchUserInfo = async () => {
    try {
      setLoading(true);
      const result = await userApi.getById(userInfo.value.id);
      if (result.success && result.data) {
        setUserInfo(result.data);
        return result.data;
      }
      throw new Error(result.message || "获取用户信息失败");
    } catch (error) {
      console.error("获取用户信息失败:", error);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // 等待用户信息加载完成
  const waitForUserInfo = () => {
    return new Promise((resolve) => {
      if (isUserInfoLoaded.value && hasUserInfo.value) {
        resolve(userInfo.value);
      } else {
        // 如果还没加载完成，等待加载完成
        const checkUserInfo = () => {
          if (isUserInfoLoaded.value && hasUserInfo.value) {
            resolve(userInfo.value);
          } else {
            setTimeout(checkUserInfo, 100);
          }
        };
        checkUserInfo();
      }
    });
  };

  return {
    userInfo,
    isUserInfoLoaded,
    isLoading,
    hasUserInfo,
    initUserInfo,
    setUserInfo,
    setLoading,
    fetchUserInfo,
    waitForUserInfo,
  };
});
