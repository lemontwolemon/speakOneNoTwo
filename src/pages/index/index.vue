<script setup>
import { ref, computed, onMounted, watch } from "vue";
import CustomTabBar from "@/custom-tab-bar/index.vue";
import { onShow, onLoad } from "@dcloudio/uni-app";
import { useTabStore } from "@/store/tab.Store";
import { useUserStore } from "@/store/user.Store";
import { Storage } from "@/utils";
import { userApi } from "@/service";

const userStore = useUserStore();
const userInfo = ref({});
const isPageReady = ref(false);

// 等待用户信息加载完成
const waitForUserInfo = async () => {
  try {
    const userData = await userStore.waitForUserInfo();
    userInfo.value = userData;
    isPageReady.value = true;
  } catch (error) {
    console.error("等待用户信息失败:", error);
  }
};

// 监听用户信息变化
watch(
  () => userStore.userInfo,
  (newUserInfo) => {
    if (newUserInfo && Object.keys(newUserInfo).length > 0) {
      userInfo.value = newUserInfo;
      if (!isPageReady.value) {
        isPageReady.value = true;
      }
    }
  },
  { immediate: true }
);

// 立即检查是否已有用户信息
if (userStore.hasUserInfo) {
  userInfo.value = userStore.userInfo;
  isPageReady.value = true;
}

onShow(async () => {
  useTabStore().setSelectedIndex(0);

  // 如果用户信息还没加载完成，等待加载
  if (!isPageReady.value) {
    await waitForUserInfo();
  } else {
    // 如果已经加载完成，直接更新
    userInfo.value = userStore.userInfo;
  }
});

// 处理分享参数
onLoad(async (options) => {
  // 等待用户信息加载完成
  if (!isPageReady.value) {
    await waitForUserInfo();
  }
  // 检查是否有邀请参数
  if (options.inviteCode && options.inviterName) {
    const inviterName = decodeURIComponent(options.inviterName);
    // 显示邀请提示
    uni.showModal({
      title: "收到邀请",
      content: `${inviterName}邀请你一起记录美好时光，是否接受邀请？`,
      confirmText: "接受",
      cancelText: "拒绝",
      success: (res) => {
        if (res.confirm) {
          // 用户接受邀请，可以在这里处理绑定逻辑
          handleInviteAccept(options.inviteCode, inviterName);
        }
      },
    });
  }
});

// 处理邀请接受
const handleInviteAccept = async (inviteCode, inviterName) => {
  const result = await userApi.bindSpouse(inviteCode);
  if (result.success) {
    Storage.set("userInfo", result.data);
    userStore.setUserInfo(result.data);
    if (result.data.spouseId) {
      const otherUserInfo = await userApi.getById(result.data.spouseId);
      Storage.set("otherUserInfo", otherUserInfo.data);
    }

    uni.showToast({
      title: "邀请已接受",
      icon: "success",
    });
  }
};

// 计算在一起的天数
const togetherDays = computed(() => {
  if (!userInfo.value || !userInfo.value.loveDate) {
    return 0;
  }

  const startDate = new Date(userInfo.value.loveDate);
  const today = new Date();
  const diffTime = Math.abs(today - startDate);
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

  return diffDays;
});

// 计算星星数量（基于天数）
const starCount = computed(() => {
  const days = togetherDays.value;
  if (days < 30) return 3; // 3颗星星
  if (days < 100) return 5; // 5颗星星
  if (days < 365) return 8; // 8颗星星
  if (days < 730) return 10; // 10颗星星
  return 12; // 12颗星星
});

// 生成星星数据
const stars = computed(() => {
  const count = starCount.value;
  return Array.from({ length: count }, (_, index) => ({
    id: index,
    delay: Math.random() * 5, // 随机延迟0-5秒
    duration: 3 + Math.random() * 4, // 随机持续时间3-7秒
    left: Math.random() * 100, // 随机水平位置
    size: 8 + Math.random() * 12, // 随机大小8-20rpx
  }));
});

const features = ref([
  {
    title: "生活的大风车",
    desc: "记录我们的成长历程，见证每一个美好瞬间",
    icon: "🐻",
    color: "#FF6B6B",
    pagePath: "/pages/index/components/map/index",
  },
  {
    title: "美食计划",
    desc: "享受美食时光，分享生活的甜蜜与温馨",
    icon: "🍽️",
    color: "#4ECDC4",
    pagePath: "/pages/index/components/delicious/index",
  },
]);

const handleFeatureClick = (pagePath) => {
  uni.navigateTo({
    url: pagePath,
  });
};
</script>

<template>
  <view class="home-container">
    <!-- 天数记录卡片 -->
    <view class="days-card">
      <!-- 星星飘落效果 -->
      <view
        v-for="star in stars"
        :key="star.id"
        class="star"
        :style="{
          left: star.left + '%',
          width: star.size + 'rpx',
          height: star.size + 'rpx',
          animationDelay: star.delay + 's',
          animationDuration: star.duration + 's',
        }"
      >
        ⭐
      </view>

      <view class="days-header">
        <text class="days-text">恋爱天数</text>
        <text class="days-emoji">💕</text>
      </view>
      <view class="days-content">
        <text class="days-number">{{ togetherDays }}</text>
        <text class="days-unit">天</text>
      </view>
      <view class="days-footer">
        <text class="days-date"
          >从 {{ userInfo.loveDate || "未知日期" }} 开始</text
        >
      </view>
    </view>

    <!-- 功能卡片列表 -->
    <view class="feature-cards">
      <view
        v-for="(feature, index) in features"
        :key="index"
        class="feature-card"
        :style="{ '--card-color': feature.color }"
      >
        <!-- 背景装饰 -->
        <view class="card-bg-decoration"></view>

        <!-- 主要内容 -->
        <view class="card-content" @tap="handleFeatureClick(feature.pagePath)">
          <view
            class="icon-container"
            :style="{ backgroundColor: feature.color + '20' }"
          >
            <text class="feature-icon">{{ feature.icon }}</text>
            <view
              class="icon-glow"
              :style="{ backgroundColor: feature.color }"
            ></view>
          </view>

          <view class="feature-info">
            <text class="feature-title">{{ feature.title }}</text>
            <text class="feature-desc">{{ feature.desc }}</text>
          </view>
        </view>

        <!-- 底部装饰线 -->
        <view
          class="card-bottom-line"
          :style="{ backgroundColor: feature.color }"
        ></view>
      </view>
    </view>

    <!-- 自定义TabBar -->
    <CustomTabBar />
  </view>
</template>

<style scoped>
.home-container {
  min-height: calc(100vh - 100rpx);
  background: linear-gradient(135deg, #fef7e0 0%, #f8d7da 100%);
  padding: 40rpx 30rpx 20rpx;
  position: relative;
}

/* 天数记录卡片 */
.days-card {
  position: relative;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 40rpx 30rpx;
  margin-bottom: 30rpx;
  box-shadow: 0 8rpx 25rpx rgba(255, 193, 7, 0.15);
  border: 2rpx solid rgba(255, 193, 7, 0.2);
  overflow: hidden;
}

/* 星星飘落效果 */
.star {
  position: absolute;
  top: -60rpx;
  font-size: 20rpx;
  color: #ffc107;
  animation: star-fall linear infinite;
  pointer-events: none;
  z-index: 1;
}

/* 星星飘落动画 */
@keyframes star-fall {
  0% {
    transform: translateY(-40rpx) rotate(0deg);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(460rpx) rotate(360deg);
    opacity: 0;
  }
}

.days-header {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 25rpx;
  gap: 10rpx;
  position: relative;
  z-index: 2;
}

.days-text {
  font-size: 28rpx;
  color: #333;
  font-weight: 500;
}

.days-emoji {
  font-size: 32rpx;
}

.days-content {
  display: flex;
  align-items: baseline;
  justify-content: center;
  margin-bottom: 25rpx;
  gap: 8rpx;
  position: relative;
  z-index: 2;
}

.days-number {
  font-size: 56rpx;
  color: #e67e22;
  font-weight: bold;
  text-shadow: 0 2rpx 4rpx rgba(230, 126, 34, 0.2);
}

.days-unit {
  font-size: 32rpx;
  color: #e67e22;
  font-weight: 600;
}

.days-footer {
  display: flex;
  flex-direction: column;
  gap: 15rpx;
  position: relative;
  z-index: 2;
}

.days-date {
  font-size: 22rpx;
  color: #999;
  text-align: center;
}

/* 功能卡片列表 */
.feature-cards {
  display: flex;
  flex-direction: column;
  gap: 28rpx;
}

.feature-card {
  position: relative;
  background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
  border-radius: 28rpx;
  padding: 0;
  min-height: 160rpx;
  box-shadow: 0 12rpx 40rpx rgba(0, 0, 0, 0.08),
    0 4rpx 16rpx rgba(0, 0, 0, 0.04), inset 0 1rpx 0 rgba(255, 255, 255, 0.8);
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  transition: all 0.5s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  overflow: hidden;
  backdrop-filter: blur(20rpx);
}

/* 背景装饰 */
.card-bg-decoration {
  position: absolute;
  top: 0;
  right: 0;
  width: 200rpx;
  height: 200rpx;
  background: radial-gradient(circle, var(--card-color) 0%, transparent 70%);
  opacity: 0.05;
  border-radius: 50%;
  transform: translate(50%, -50%);
  z-index: 1;
}

/* 主要内容 */
.card-content {
  display: flex;
  align-items: center;
  padding: 32rpx 28rpx;
  position: relative;
  z-index: 2;
}

/* 图标容器 */
.icon-container {
  position: relative;
  width: 88rpx;
  height: 88rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 24rpx;
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.1),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.3);
  transition: all 0.4s ease;
}

.icon-glow {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  opacity: 0;
  filter: blur(20rpx);
  transform: translate(-50%, -50%);
  transition: all 0.4s ease;
}

.feature-icon {
  font-size: 48rpx;
  filter: drop-shadow(0 2rpx 4rpx rgba(0, 0, 0, 0.1));
  transition: all 0.3s ease;
  z-index: 2;
  position: relative;
}

/* 功能信息 */
.feature-info {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
  flex: 1;
}

.feature-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #2c3e50;
  line-height: 1.3;
  letter-spacing: 0.5rpx;
  text-shadow: 0 1rpx 2rpx rgba(0, 0, 0, 0.05);
}

.feature-desc {
  font-size: 24rpx;
  color: #7f8c8d;
  line-height: 1.5;
  letter-spacing: 0.3rpx;
  opacity: 0.9;
}

/* 底部装饰线 */
.card-bottom-line {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 6rpx;
  border-radius: 0 0 28rpx 28rpx;
  background: var(--card-color);
  opacity: 0.8;
  transition: all 0.3s ease;
}
</style>
