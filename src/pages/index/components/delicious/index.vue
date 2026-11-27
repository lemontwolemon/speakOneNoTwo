<script setup>
import { ref, onMounted } from "vue";
import { getSrc } from "@/utils";
import { useFoodStore } from "@/store/food.Store";
import { storeToRefs } from "pinia";

const { dishes, page } = storeToRefs(useFoodStore());

const foodStore = useFoodStore();

const handleAdd = () => {
  uni.navigateTo({
    url: "/pages/index/components/delicious/components/add",
  });
};

// 触底加载模拟
const isLoadingMore = ref(false);

const handleLoadMore = async () => {
  if (isLoadingMore.value) return;
  isLoadingMore.value = true;
  foodStore.addPage();
  await foodStore.getDishes();
  isLoadingMore.value = false;
};

const handleDetail = (id) => {
  uni.navigateTo({
    url: `/pages/index/components/delicious/components/detail?id=${id}`,
  });
};

onMounted(() => {
  foodStore.init();
  foodStore.getDishes();
});
</script>

<template>
  <view class="delicious-page">
    <!-- 顶部横幅卡片 -->
    <view class="hero-card" @tap="handleAdd">
      <!-- 柔和底纹与流光 -->
      <view class="hero-pattern" />
      <view class="hero-shine" />

      <view class="hero-left">
        <text class="hero-title">点击研发新菜</text>
        <text class="hero-sub">一起做些甜甜的尝试吧</text>
      </view>
      <!-- 贴纸装饰 -->
      <view class="hero-sticker">🥣</view>
      <view class="hero-decoration hero-bubble-1" />
      <view class="hero-decoration hero-bubble-2" />
      <view class="hero-decoration hero-bubble-3" />
    </view>

    <!-- 空状态 -->
    <view v-if="!dishes.length" class="empty" @tap="handleAdd">
      <view class="empty-decor e1" />
      <view class="empty-decor e2" />
      <view class="empty-emoji">🍰</view>
      <text class="empty-title">还没有灵感菜呀</text>
      <text class="empty-sub">来做一道甜甜的尝试吧</text>
      <view class="empty-btn">去研发新菜</view>
    </view>

    <!-- 两列宫格卡片（独立滚动区域） -->
    <scroll-view
      v-else
      class="grid-scroll"
      scroll-y
      lower-threshold="80"
      @scrolltolower="handleLoadMore"
    >
      <view class="grid">
        <view
          v-for="item in dishes"
          :key="item.id"
          class="card"
          @tap="handleDetail(item.id)"
        >
          <view class="thumb">
            <view class="thumb-grad" />
            <image :src="getSrc(item.file)" mode="aspectFill" class="img" />
          </view>
          <view class="meta">
            <text class="name">{{ item.name }}</text>
            <text class="desc">{{ item.desc }}</text>
          </view>
        </view>
      </view>
      <view class="loading-more" v-if="isLoadingMore">
        <text class="loading-text">加载中...</text>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.delicious-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #fff6d8 0%, #ffe4ec 100%);
  padding: 28rpx 24rpx 40rpx;
  box-sizing: border-box;
  overflow: hidden;
}

/* 顶部横幅 */
.hero-card {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ffffff;
  border-radius: 24rpx;
  padding: 28rpx;
  margin-bottom: 28rpx;
  box-shadow: 0 12rpx 36rpx rgba(255, 170, 0, 0.15);
  border: 2rpx solid rgba(255, 170, 0, 0.25);
  overflow: hidden;
}
/* 底纹与流光 */
.hero-pattern {
  position: absolute;
  inset: 0;
  background: repeating-linear-gradient(
    45deg,
    rgba(255, 223, 141, 0.12) 0rpx,
    rgba(255, 223, 141, 0.12) 12rpx,
    rgba(255, 159, 177, 0.08) 12rpx,
    rgba(255, 159, 177, 0.08) 24rpx
  );
  pointer-events: none;
}
.hero-shine {
  position: absolute;
  top: -40%;
  left: -20%;
  width: 60%;
  height: 200%;
  background: linear-gradient(
    90deg,
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.55) 50%,
    rgba(255, 255, 255, 0) 100%
  );
  transform: rotate(20deg);
  animation: shine-move 4.5s linear infinite;
  pointer-events: none;
}
@keyframes shine-move {
  0% {
    transform: translateX(-60%) rotate(20deg);
  }
  100% {
    transform: translateX(220%) rotate(20deg);
  }
}
.hero-left {
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 2;
}
.hero-title {
  font-size: 30rpx;
  color: #ff7a00;
  font-weight: 700;
}
.hero-sub {
  margin-top: 8rpx;
  font-size: 22rpx;
  color: #b36b6b;
}
/* 贴纸 */
.hero-sticker {
  position: absolute;
  right: 24rpx;
  top: -8rpx;
  font-size: 64rpx;
  transform: rotate(12deg);
  filter: drop-shadow(0 6rpx 10rpx rgba(255, 143, 171, 0.25));
  animation: floaty 3.6s ease-in-out infinite;
  z-index: 2;
}
@keyframes floaty {
  0%,
  100% {
    transform: translateY(0) rotate(12deg);
  }
  50% {
    transform: translateY(-10rpx) rotate(12deg);
  }
}

/* 装饰泡泡 */
.hero-decoration {
  position: absolute;
  border-radius: 50%;
  filter: blur(6rpx);
  opacity: 0.18;
}
.hero-bubble-1 {
  width: 160rpx;
  height: 160rpx;
  background: #ffd166;
  right: -40rpx;
  top: -40rpx;
}
.hero-bubble-2 {
  width: 120rpx;
  height: 120rpx;
  background: #ff99c8;
  left: -30rpx;
  bottom: -30rpx;
}
.hero-bubble-3 {
  width: 80rpx;
  height: 80rpx;
  background: #ffe45e;
  right: 80rpx;
  bottom: -24rpx;
}

/* 宫格 */
.grid-scroll {
  flex: 1;
  overflow: hidden;
}
.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24rpx;
}
.loading-more {
  padding: 20rpx 0 10rpx;
  text-align: center;
  color: #a87575;
}
.loading-text {
  font-size: 22rpx;
}
.card {
  background: #ffffff;
  border-radius: 20rpx;
  overflow: hidden;
  box-shadow: 0 10rpx 28rpx rgba(0, 0, 0, 0.06);
  border: 2rpx solid rgba(255, 202, 212, 0.6);
}
.thumb {
  position: relative;
  height: 150rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.thumb-grad {
  position: absolute;
  inset: 0;
  background: radial-gradient(
    120% 100% at 50% 0%,
    #fff0b3 0%,
    #ffd1e1 60%,
    #fff 100%
  );
}
.img {
  width: 100%;
  height: 100%;
  z-index: 1;
}
.empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #fff6d8 0%, #ffe4ec 100%);
  border: 2rpx dashed rgba(255, 170, 0, 0.25);
  border-radius: 24rpx;
  padding: 48rpx 24rpx;
  position: relative;
  overflow: hidden;
}
.empty-decor {
  position: absolute;
  border-radius: 50%;
  filter: blur(10rpx);
  opacity: 0.18;
}
.empty-decor.e1 {
  width: 200rpx;
  height: 200rpx;
  background: #ffd166;
  right: -60rpx;
  top: -60rpx;
}
.empty-decor.e2 {
  width: 160rpx;
  height: 160rpx;
  background: #ff99c8;
  left: -50rpx;
  bottom: -40rpx;
}
.empty-emoji {
  font-size: 120rpx;
  margin-bottom: 16rpx;
  filter: drop-shadow(0 10rpx 20rpx rgba(255, 143, 171, 0.25));
}
.empty-title {
  font-size: 30rpx;
  color: #ff7a00;
  font-weight: 800;
}
.empty-sub {
  margin-top: 10rpx;
  font-size: 24rpx;
  color: #b36b6b;
}
.empty-btn {
  margin-top: 24rpx;
  padding: 18rpx 36rpx;
  background: linear-gradient(90deg, #ffcc00, #ff8fab);
  color: #fff;
  border-radius: 999rpx;
  font-size: 26rpx;
  font-weight: 700;
  box-shadow: 0 12rpx 28rpx rgba(255, 143, 171, 0.35);
}
.meta {
  padding: 18rpx 16rpx 20rpx;
}
.name {
  display: block;
  font-size: 26rpx;
  color: #333333;
  font-weight: 700;
}
.desc {
  display: block;
  margin-top: 6rpx;
  font-size: 22rpx;
  color: #9c6e6e;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
