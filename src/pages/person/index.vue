<script setup>
import { ref, watch, onMounted } from "vue";
import CustomTabBar from "@/custom-tab-bar/index.vue";
import { onShow } from "@dcloudio/uni-app";
import { useTabStore } from "@/store/tab.Store";
import { useUserStore } from "@/store/user.Store";
import { Storage, getSrc } from "@/utils";
import { recordApi, userApi } from "@/service/api";

const userStore = useUserStore();
const userInfo = ref({});
const isPageReady = ref(false);

const otherUserInfo = ref(Storage.get("otherUserInfo", {}));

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
  useTabStore().setSelectedIndex(1);
  getRecords();

  try {
    // 重新从接口获取用户信息
    if (userStore.hasUserInfo && userStore.userInfo.id) {
      await userStore.fetchUserInfo();
      userInfo.value = userStore.userInfo;

      // 如果用户有配偶，重新获取配偶信息
      if (userInfo.value.spouseId) {
        try {
          const otherUserResult = await userApi.getById(
            userInfo.value.spouseId
          );
          if (otherUserResult.success && otherUserResult.data) {
            otherUserInfo.value = otherUserResult.data;
            Storage.set("otherUserInfo", otherUserResult.data);
          }
        } catch (error) {
          console.error("获取配偶信息失败:", error);
        }
      }
    } else {
      // 如果用户信息还没加载完成，等待加载
      if (!isPageReady.value) {
        await waitForUserInfo();
      } else {
        // 如果已经加载完成，直接更新
        userInfo.value = userStore.userInfo;
      }
    }
  } catch (error) {
    console.error("获取用户信息失败:", error);
    // 如果获取失败，使用本地存储的信息
    userInfo.value = userStore.userInfo;
  }
});

const activities = ref([]);

const page = ref(1);
const pageSize = ref(3);
const isLoadingMore = ref(false);
const hasMore = ref(true);

const getAcitonStr = (type) => {
  if (type === 0) {
    return "打卡了一处地点";
  }
  return "研发了一道美食";
};

const getRecords = async () => {
  const result = await recordApi.get(page.value, pageSize.value);
  if (page.value === 1) {
    activities.value = [];
    hasMore.value = true;
  }
  if (result.success) {
    const newActivities = result.data.map((item) => ({
      id: item.id,
      nickname: item.user.nickname,
      action: getAcitonStr(item.type),
      file: item.file,
      color: item.type === 0 ? "red" : "green",
      icon: item.type === 0 ? "🎤" : "🔔",
      createTime: item.createTime,
    }));
    activities.value = activities.value.concat(newActivities);
    if (
      !Array.isArray(result.data) ||
      result.pagination.total < pageSize.value
    ) {
      hasMore.value = false;
    }
    return newActivities.length;
  }
  return 0;
};

const handleLoadMore = async () => {
  if (isLoadingMore.value || !hasMore.value) return;
  isLoadingMore.value = true;
  page.value += 1;
  try {
    const loaded = await getRecords();
    if (loaded < pageSize.value) {
      hasMore.value = false;
    }
  } finally {
    isLoadingMore.value = false;
  }
};

// 跳转到编辑页面
const goToEdit = () => {
  uni.navigateTo({
    url: "/pages/person/components/edit",
  });
};

uni.$on("refresh", () => {
  page.value = 1;
  getRecords();
});

const preview = (file) => {
  if (!file) return;
  uni.previewImage({
    current: getSrc(file),
    urls: [getSrc(file)],
    indicator: "default",
  });
};
</script>

<template>
  <view class="person-container">
    <!-- 用户信息和绑定关系区域 -->
    <view class="user-info-section">
      <!-- 个人信息区域 -->
      <view class="profile-content" @click="goToEdit">
        <view class="avatar">
          <image
            class="avatar-img"
            :src="getSrc(userInfo.avatar)"
            mode="aspectFill"
          />
        </view>
        <view class="user-info">
          <text class="nickname">{{ userInfo.nickname }}</text>
        </view>
      </view>

      <!-- 分割线 -->
      <view class="divider"></view>

      <!-- 绑定关系状态区域 -->
      <view class="binding-content">
        <!-- 未绑定状态 -->
        <view v-if="!userInfo.spouseId" class="unbound-state">
          <!-- 邀请卡片 -->
          <view class="invite-card">
            <view class="invite-header">
              <text class="invite-icon">💌</text>
              <text class="invite-title">邀请另一半</text>
            </view>
            <view class="invite-content">
              <button open-type="share" class="invite-button">
                <text class="button-text">立即邀请</text>
                <text class="button-icon">💕</text>
              </button>
            </view>
            <!-- 装饰性元素 -->
            <view class="decoration-hearts">
              <text class="heart heart-1">💖</text>
              <text class="heart heart-2">💝</text>
              <text class="heart heart-3">💗</text>
            </view>
          </view>
        </view>

        <!-- 已绑定状态 -->
        <view v-else class="bound-state">
          <!-- 连接线装饰 -->
          <view class="connection-line">
            <view class="line-dot"></view>
            <view class="line-dot"></view>
            <view class="line-dot"></view>
          </view>

          <!-- 配对用户信息 -->
          <view class="bound-user">
            <view class="user-pair">
              <view class="user-item current-user">
                <image
                  class="pair-avatar-img"
                  :src="getSrc(userInfo.avatar)"
                  mode="aspectFill"
                />
                <text class="pair-nickname">{{ userInfo.nickname }}</text>
              </view>

              <view class="pair-connector">
                <text class="pair-icon">💕</text>
              </view>

              <view class="user-item other-user">
                <image
                  class="pair-avatar-img"
                  :src="getSrc(otherUserInfo.avatar)"
                  mode="aspectFill"
                />
                <text class="pair-nickname">{{ otherUserInfo.nickname }}</text>
              </view>
            </view>

            <!-- 绑定状态指示 -->
            <view class="bound-status">
              <text class="status-icon">✨</text>
              <text class="status-text">已建立专属连接</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- 时间线活动记录 -->
    <view class="timeline-section">
      <view class="timeline-header">
        <text class="timeline-title">
          {{ userInfo.spouseId ? "共同记录" : "活动记录" }}
        </text>
        <view v-if="userInfo.spouseId" class="timeline-badge">
          <text class="badge-icon">💕</text>
          <text class="badge-text">双人模式</text>
        </view>
      </view>

      <!-- 未绑定状态的活动记录 -->
      <scroll-view
        v-if="!userInfo.spouseId || activities.length === 0"
        class="timeline-scroll"
        scroll-y="true"
      >
        <view class="empty-timeline">
          <view class="empty-content">
            <text class="empty-icon">📝</text>
            <text class="empty-title">暂无活动记录</text>
            <text class="empty-desc"
              >邀请另一半后，你们的活动记录将在这里显示</text
            >
          </view>
        </view>
      </scroll-view>

      <!-- 已绑定状态的活动记录 -->
      <scroll-view
        v-else
        class="timeline-scroll"
        scroll-y="true"
        lower-threshold="80"
        @scrolltolower="handleLoadMore"
      >
        <view class="timeline">
          <view class="timeline-line"></view>
          <view
            v-for="(activity, index) in activities"
            :key="activity.id"
            class="timeline-item"
          >
            <view class="timeline-icon" :class="`icon-${activity.color}`">
              <text class="icon">{{ activity.icon }}</text>
            </view>
            <view class="activity-content">
              <view class="activity-time-info">
                <text class="activity-date">{{ activity.createTime }}</text>
                <view
                  class="activity-user-badge"
                  :class="`badge-${activity.color}`"
                >
                  <text class="user-name">{{ activity.nickname }}</text>
                </view>
              </view>
              <view class="activity-card" :class="`card-${activity.color}`">
                <text class="activity-text">{{ activity.action }}</text>
                <image
                  class="activity-image"
                  :src="getSrc(activity.file)"
                  mode="aspectFill"
                  @tap="preview(activity.file)"
                />
              </view>
            </view>
          </view>
        </view>
        <view class="loading-more" v-if="isLoadingMore">
          <text class="loading-text">加载中...</text>
        </view>
        <view class="no-more" v-else-if="!hasMore && activities.length">
          <text class="no-more-text">没有更多了~</text>
        </view>
      </scroll-view>
    </view>

    <!-- 自定义TabBar -->
    <CustomTabBar />
  </view>
</template>

<style scoped>
.person-container {
  height: calc(100vh - 100rpx);
  background: linear-gradient(135deg, #fff3cd 0%, #f8d7da 100%);
  padding: 40rpx 30rpx 20rpx;
  display: flex;
  flex-direction: column;
  gap: 40rpx;
}

/* 用户信息和绑定关系区域 */
.user-info-section {
  background: #ffffff;
  border-radius: 24rpx;
  box-shadow: 0 8rpx 32rpx rgba(0, 0, 0, 0.08);
  overflow: hidden;
  border: 1rpx solid rgba(255, 193, 7, 0.1);
  transition: all 0.3s ease;
}

.profile-content {
  display: flex;
  align-items: center;
  padding: 30rpx 40rpx;
  min-height: 140rpx;
  gap: 30rpx;
}

.avatar {
  width: 100rpx;
  height: 100rpx;
  background: linear-gradient(135deg, #ffc107 0%, #ff9800 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6rpx 20rpx rgba(255, 193, 7, 0.4);
  position: relative;
  overflow: hidden;
  flex-shrink: 0;
}

.avatar::before {
  content: "";
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(
    45deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  transform: rotate(45deg);
  animation: shine 3s infinite;
}

@keyframes shine {
  0% {
    transform: translateX(-100%) translateY(-100%) rotate(45deg);
  }
  50% {
    transform: translateX(100%) translateY(100%) rotate(45deg);
  }
  100% {
    transform: translateX(-100%) translateY(-100%) rotate(45deg);
  }
}

.avatar-img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  z-index: 1;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  flex: 1;
}

.nickname {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
  text-shadow: 0 2rpx 4rpx rgba(0, 0, 0, 0.1);
}

/* 分割线 */
.divider {
  height: 1rpx;
  background: #e0e0e0;
  margin: 0 40rpx;
}

/* 绑定关系状态区域 */
.binding-content {
  padding: 30rpx 40rpx;
  min-height: 200rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

/* 未绑定状态样式 */
.unbound-state {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 30rpx;
  animation: slideInUp 0.6s ease-out;
}

.invite-card {
  background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
  border-radius: 20rpx;
  padding: 40rpx 30rpx;
  position: relative;
  overflow: hidden;
  border: 2rpx solid #ffc107;
  box-shadow: 0 8rpx 32rpx rgba(255, 193, 7, 0.3);
}

.invite-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15rpx;
  margin-bottom: 20rpx;
}

.invite-icon {
  font-size: 40rpx;
  animation: bounce 2s ease-in-out infinite;
}

.invite-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #d63031;
  text-shadow: 0 2rpx 4rpx rgba(0, 0, 0, 0.1);
}

.invite-content {
  text-align: center;
  margin-bottom: 20rpx;
}

.invite-button {
  background: linear-gradient(135deg, #ff6b9d 0%, #ff8fab 100%);
  color: white;
  border: none;
  border-radius: 50rpx;
  padding: 20rpx 40rpx;
  font-size: 28rpx;
  font-weight: bold;
  box-shadow: 0 6rpx 20rpx rgba(255, 107, 157, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.invite-button::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.3),
    transparent
  );
  transition: left 0.5s ease;
}

.invite-button:active::before {
  left: 100%;
}

.button-text {
  font-size: 28rpx;
  font-weight: bold;
}

.button-icon {
  font-size: 24rpx;
  animation: heartBeat 1.5s ease-in-out infinite;
}

.decoration-hearts {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.heart {
  position: absolute;
  font-size: 20rpx;
  opacity: 0.6;
  animation: float 3s ease-in-out infinite;
}

.heart-1 {
  top: 20rpx;
  right: 30rpx;
  animation-delay: 0s;
}

.heart-2 {
  top: 60rpx;
  right: 60rpx;
  animation-delay: 1s;
}

.heart-3 {
  top: 100rpx;
  right: 20rpx;
  animation-delay: 2s;
}

/* 已绑定状态样式 */
.bound-state {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30rpx;
  animation: slideInDown 0.6s ease-out;
}

.connection-line {
  display: flex;
  align-items: center;
  gap: 10rpx;
  margin-bottom: 20rpx;
}

.line-dot {
  width: 12rpx;
  height: 12rpx;
  background: linear-gradient(135deg, #ff6b9d 0%, #ff8fab 100%);
  border-radius: 50%;
  animation: dotPulse 2s ease-in-out infinite;
}

.line-dot:nth-child(2) {
  animation-delay: 0.3s;
}

.line-dot:nth-child(3) {
  animation-delay: 0.6s;
}

.bound-user {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20rpx;
}

.user-pair {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20rpx;
  width: 100%;
}

.user-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10rpx;
  flex: 1;
}

.pair-avatar-img {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  box-shadow: 0 6rpx 20rpx rgba(0, 0, 0, 0.2);
  border: 3rpx solid #fff;
}

.pair-nickname {
  font-size: 24rpx;
  font-weight: bold;
  color: #333;
  text-align: center;
  max-width: 120rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pair-connector {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 60rpx;
  height: 60rpx;
  background: linear-gradient(135deg, #ff6b9d 0%, #ff8fab 100%);
  border-radius: 50%;
  box-shadow: 0 4rpx 15rpx rgba(255, 107, 157, 0.4);
  animation: connectorPulse 2s ease-in-out infinite;
}

.pair-icon {
  font-size: 28rpx;
  animation: heartBeat 1.5s ease-in-out infinite;
}

.bound-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  padding: 15rpx 30rpx;
  background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
  border-radius: 25rpx;
  border: 1rpx solid #28a745;
}

.status-icon {
  font-size: 24rpx;
  animation: sparkle 2s ease-in-out infinite;
}

.status-text {
  font-size: 24rpx;
  color: #28a745;
  font-weight: bold;
}

/* 动画效果 */
@keyframes bounce {
  0%,
  20%,
  50%,
  80%,
  100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-10rpx);
  }
  60% {
    transform: translateY(-5rpx);
  }
}

@keyframes heartBeat {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
  }
}

@keyframes float {
  0%,
  100% {
    transform: translateY(0) rotate(0deg);
    opacity: 0.6;
  }
  50% {
    transform: translateY(-20rpx) rotate(180deg);
    opacity: 0.8;
  }
}

@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
    opacity: 0.8;
  }
  50% {
    transform: scale(1.1);
    opacity: 1;
  }
}

@keyframes dotPulse {
  0%,
  100% {
    transform: scale(1);
    opacity: 0.6;
  }
  50% {
    transform: scale(1.3);
    opacity: 1;
  }
}

@keyframes connectorPulse {
  0%,
  100% {
    transform: scale(1);
    box-shadow: 0 4rpx 15rpx rgba(255, 107, 157, 0.4);
  }
  50% {
    transform: scale(1.05);
    box-shadow: 0 6rpx 25rpx rgba(255, 107, 157, 0.6);
  }
}

@keyframes sparkle {
  0%,
  100% {
    transform: scale(1) rotate(0deg);
    opacity: 0.8;
  }
  50% {
    transform: scale(1.2) rotate(180deg);
    opacity: 1;
  }
}

/* 过渡动画 */
@keyframes slideInUp {
  0% {
    transform: translateY(50rpx);
    opacity: 0;
  }
  100% {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes slideInDown {
  0% {
    transform: translateY(-50rpx);
    opacity: 0;
  }
  100% {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes fadeInScale {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

/* 绑定状态切换时的过渡效果 */
.binding-content {
  transition: all 0.5s ease-in-out;
}

.timeline-section {
  transition: all 0.5s ease-in-out;
}

/* 时间线活动记录 */
.timeline-section {
  flex: 1;
  background: #ffffff;
  border-radius: 24rpx;
  margin-bottom: 50rpx;
  box-shadow: 0 8rpx 32rpx rgba(0, 0, 0, 0.08);
  overflow: hidden;
  border: 1rpx solid rgba(255, 193, 7, 0.1);
  transition: all 0.3s ease;
}

.timeline-header {
  padding: 30rpx 40rpx 20rpx;
  border-bottom: 1rpx solid #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.timeline-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
}

.timeline-badge {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 8rpx 16rpx;
  background: linear-gradient(135deg, #ff6b9d 0%, #ff8fab 100%);
  border-radius: 20rpx;
  box-shadow: 0 4rpx 15rpx rgba(255, 107, 157, 0.3);
}

.badge-icon {
  font-size: 20rpx;
  animation: heartBeat 2s ease-in-out infinite;
}

.badge-text {
  font-size: 22rpx;
  color: white;
  font-weight: bold;
}

/* 空状态样式 */
.empty-timeline {
  padding: 80rpx 40rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400rpx;
}

.empty-content {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 30rpx;
}

.empty-icon {
  font-size: 80rpx;
  opacity: 0.6;
  animation: float 3s ease-in-out infinite;
}

.empty-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #666;
}

.empty-desc {
  font-size: 26rpx;
  color: #999;
  line-height: 1.5;
  max-width: 400rpx;
}

.timeline-scroll {
  flex: 1;
  height: 100%;
  overflow-y: auto; /* 确保可以滚动 */
}

.timeline {
  position: relative;
  padding: 40rpx 40rpx 80rpx 80rpx; /* 增加底部内边距，为底部文本留出空间 */
}

.timeline-line {
  position: absolute;
  left: 40rpx;
  top: 0;
  bottom: 0;
  width: 2rpx;
  background: #e0e0e0;
}

.timeline-item {
  position: relative;
  margin-bottom: 40rpx;
  display: flex;
  align-items: flex-start;
}

.timeline-item:last-child {
  margin-bottom: 0;
}

.activity-content {
  flex: 1;
  margin-left: 20rpx;
}

.timeline-icon {
  position: absolute;
  left: -50rpx;
  width: 40rpx;
  height: 40rpx;
  background: #ffffff;
  border: 3rpx solid #e0e0e0;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
  transition: all 0.3s ease;
}

.timeline-icon .icon {
  font-size: 20rpx;
}

/* 不同颜色的时间线图标 */
.icon-green {
  background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
  border-color: #28a745;
  box-shadow: 0 4rpx 15rpx rgba(40, 167, 69, 0.3);
}

.icon-red {
  background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
  border-color: #dc3545;
  box-shadow: 0 4rpx 15rpx rgba(220, 53, 69, 0.3);
}

.icon-grey {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-color: #6c757d;
  box-shadow: 0 4rpx 15rpx rgba(108, 117, 125, 0.3);
}

.activity-card {
  padding: 20rpx 30rpx;
  border-radius: 15rpx;
  box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.1);
  flex: 1;
}

.card-green {
  background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
  border-left: 6rpx solid #28a745;
}

.card-red {
  background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
  border-left: 6rpx solid #dc3545;
}

.card-grey {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-left: 6rpx solid #6c757d;
}

.activity-time-info {
  display: flex;
  align-items: center;
  margin-bottom: 10rpx;
  padding: 0 10rpx;
  gap: 15rpx;
  flex-wrap: wrap;
}

.activity-date {
  font-size: 20rpx;
  color: #999;
  font-weight: 400;
}

.activity-user-badge {
  padding: 4rpx 12rpx;
  border-radius: 12rpx;
  font-size: 18rpx;
  font-weight: bold;
  margin-left: auto;
}

.badge-green {
  background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
  color: #28a745;
  border: 1rpx solid #28a745;
}

.badge-red {
  background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
  color: #dc3545;
  border: 1rpx solid #dc3545;
}

.badge-grey {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  color: #6c757d;
  border: 1rpx solid #6c757d;
}

.user-name {
  font-size: 18rpx;
  font-weight: bold;
}

.activity-text {
  font-size: 26rpx;
  color: #333;
  font-weight: 500;
  display: block;
  margin-bottom: 8rpx;
}

.image-hint {
  font-size: 22rpx;
  color: #666;
  font-style: italic;
  margin-top: 8rpx;
  display: block;
}

.activity-image {
  width: 100%;
  height: 300rpx; /* 固定高度，可按需调整 */
  border-radius: 12rpx;
  margin-top: 12rpx;
  display: block;
  background: #f5f5f5;
}

.loading-more {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20rpx 0;
  margin: 20rpx 0;
}

.loading-text {
  font-size: 24rpx;
  color: #999;
}

.no-more {
  display: flex;
  justify-content: center;
  align-items: center;
}

.no-more-text {
  font-size: 24rpx;
  color: #999;
}
</style>
