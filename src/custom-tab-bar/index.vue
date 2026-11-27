<script setup>
import { ref, onMounted, watch } from "vue";
import { useTabStore } from "@/store/tab.Store";
import { storeToRefs } from "pinia";
import BottomDrawerForm from "@/components/BottomDrawerForm.vue";
import { fileApi } from "@/service";

const tabStore = useTabStore();
const { selectedIndex } = storeToRefs(tabStore);

const emit = defineEmits(["refresh"]);

const tabList = ref([
  {
    pagePath: "/pages/index/index",
    text: "首页",
    iconClass: "icon-home",
  },
  {
    pagePath: "/pages/person/index",
    text: "我的",
    iconClass: "icon-person",
  },
]);

const switchTab = (index, pagePath) => {
  if (selectedIndex.value === index) return;
  uni.switchTab({
    url: pagePath,
  });
};

// 示例：抽屉开关与表单
const drawerOpen = ref(false);

const drawerParams = ref({
  longitude: 0,
  latitude: 0,
  file: "",
});

const openDrawer = () => {
  uni.getLocation({
    type: "gcj02",
    isHighAccuracy: true,
    success: (res) => {
      // 调起相机拍照
      uni.chooseImage({
        count: 1,
        sourceType: ["camera"],
        sizeType: ["compressed"],
        success: async (imgRes) => {
          drawerOpen.value = true;
          const tempFilePath = imgRes.tempFilePaths[0];
          const result = await fileApi.uploadImage(tempFilePath);
          if (result.success) {
            drawerOpen.value = true;
            drawerParams.value.file = result.data.file_id;
            drawerParams.value.longitude = res.longitude;
            drawerParams.value.latitude = res.latitude;
          } else {
            uni.showToast({ title: "上传失败", icon: "none" });
          }
        },
        fail: () => {
          uni.showToast({ title: "相机打开失败", icon: "none" });
        },
      });
    },
    fail: () => {
      uni.showToast({ title: "无法获取定位", icon: "none" });
    },
  });
};

const handleSubmit = () => {
  uni.showToast({
    title: "发布成功",
    icon: "success",
  });
  uni.$emit("refresh");
};
</script>

<template>
  <view class="custom-tab-bar">
    <view
      v-for="(item, index) in tabList"
      :key="index"
      class="tab-item"
      :class="{ active: selectedIndex === index }"
      @click="switchTab(index, item.pagePath)"
    >
      <view class="tab-icon">
        <text class="iconfont" :class="item.iconClass"></text>
      </view>
      <text class="tab-text">{{ item.text }}</text>
    </view>
    <view class="camera">
      <text class="camera-icon" @tap="openDrawer">📷</text>
    </view>
  </view>
  <!-- 将抽屉移出 TabBar 容器，避免影响底部栏布局 -->
  <BottomDrawerForm
    v-model="drawerOpen"
    v-bind="drawerParams"
    @submit="handleSubmit"
  />
</template>

<style scoped>
.custom-tab-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 100rpx;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 150rpx;
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.1);
  z-index: 999;
  border-top: 1rpx solid #f0f0f0;
}

.tab-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  position: relative;
}

/* 移除缩放动画，保持简洁 */

.tab-icon {
  width: 48rpx;
  height: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 8rpx;
}

.tab-item.active .tab-icon {
  background: rgba(255, 193, 7, 0.25);
  border-radius: 50%;
}

.iconfont {
  font-size: 32rpx;
  color: #999999;
}

.tab-item.active .iconfont {
  color: #e67e22;
  font-size: 32rpx;
}

.tab-text {
  font-size: 20rpx;
  color: #999999;
  font-weight: 500;
}

.tab-item.active .tab-text {
  color: #e67e22;
  font-weight: 600;
  font-size: 20rpx;
}

/* 移除顶部指示条 */

/* 图标样式 - 使用emoji */
.icon-home::before {
  content: "🏠";
  font-size: 32rpx;
}

.icon-person::before {
  content: "☺";
  font-size: 32rpx;
}

.camera {
  position: absolute;
  width: 100rpx;
  height: 100rpx;
  background: linear-gradient(135deg, #fff3cd 0%, #f8d7da 100%);
  border-radius: 50%;
  left: 50%;
  top: 0;
  transform: translate(-50%, -50%);
}

.camera-icon {
  font-size: 60rpx;
  color: #e67e22;
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -62%);
}
</style>
