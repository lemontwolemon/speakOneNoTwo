<script setup>
import { ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";
import { foodApi } from "@/service/api";
import { getSrc } from "@/utils";

const detail = ref({ name: "", desc: "", file: "" });

const getDetail = async (id) => {
  if (!id) return;
  const result = await foodApi.getById(id);
  if (result?.success) {
    detail.value = result.data || {};
    if (detail.value?.name) {
      uni.setNavigationBarTitle({ title: detail.value.name });
    }
  }
};

onLoad((options) => {
  const id = options?.id;
  getDetail(id);
});
</script>

<template>
  <view class="detail-page">
    <view class="hero">
      <image
        v-if="detail.file"
        :src="getSrc(detail.file)"
        mode="aspectFill"
        class="hero-img"
      />
      <view v-else class="hero-placeholder">暂无图片</view>
      <view class="hero-overlay" />

      <view class="title-wrap">
        <text class="title">{{ detail.name || "未命名菜品" }}</text>
      </view>
    </view>

    <view class="card desc-card">
      <view class="card-title">
        <view class="dot d1" />
        <view class="dot d2" />
        <text>小记</text>
      </view>
      <text class="desc">{{ detail.desc || "还没有描述呢～" }}</text>
    </view>

    <view class="bottom-scene">
      <view class="float f1">✦</view>
      <view class="float f2">♥</view>
      <view class="float f3">✿</view>
      <view class="float f4">🍰</view>
      <view class="float f5">🧁</view>
      <view class="float f6">✦</view>
    </view>

    <view class="decor-bubble b1" />
    <view class="decor-bubble b2" />
    <view class="decor-bubble b3" />
  </view>
</template>

<style scoped>
.detail-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff6d8 0%, #ffe4ec 100%);
  padding-bottom: 40rpx;
}
.hero {
  position: relative;
  height: 420rpx;
  margin: 24rpx 24rpx 0 24rpx;
  border-radius: 28rpx;
  overflow: hidden;
  background: linear-gradient(135deg, #fff0b3 0%, #ffd1e1 100%);
  box-shadow: 0 16rpx 40rpx rgba(255, 170, 0, 0.12);
  border: 2rpx solid rgba(255, 170, 0, 0.25);
}
.hero-img {
  width: 100%;
  height: 100%;
}
.hero-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c05674;
  font-size: 28rpx;
}
.hero-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    180deg,
    rgba(255, 204, 0, 0.15) 0%,
    rgba(255, 143, 171, 0.25) 100%
  );
}
.title-wrap {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  bottom: 24rpx;
  display: flex;
  flex-direction: column;
}
.title {
  margin-top: 10rpx;
  font-size: 44rpx;
  font-weight: 800;
  color: #5a2a2a;
  text-shadow: 0 4rpx 10rpx rgba(255, 143, 171, 0.35);
}
.card {
  position: relative;
  margin: 24rpx;
  background: #ffffff;
  border-radius: 24rpx;
  border: 2rpx solid rgba(255, 170, 0, 0.25);
  box-shadow: 0 12rpx 30rpx rgba(255, 143, 171, 0.18);
}
.desc-card {
  padding: 24rpx;
}
.card-title {
  display: flex;
  align-items: center;
  gap: 12rpx;
  font-size: 26rpx;
  color: #b36b6b;
  margin-bottom: 12rpx;
}
.dot {
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
}
.d1 {
  background: #ffcc00;
}
.d2 {
  background: #ff8fab;
}
.desc {
  font-size: 28rpx;
  line-height: 1.8;
  color: #6b3f3f;
  white-space: pre-wrap;
}
.decor-bubble {
  position: absolute;
  border-radius: 50%;
  filter: blur(8rpx);
  opacity: 0.18;
}
.b1 {
  width: 160rpx;
  height: 160rpx;
  background: #ffd166;
  right: -40rpx;
  top: -40rpx;
}
.b2 {
  width: 120rpx;
  height: 120rpx;
  background: #ff99c8;
  left: -30rpx;
  bottom: 200rpx;
}
.b3 {
  width: 80rpx;
  height: 80rpx;
  background: #ffe45e;
  right: 80rpx;
  bottom: -24rpx;
}

.bottom-scene {
  position: relative;
  margin: 0 24rpx;
  height: 260rpx;
  overflow: hidden;
}
.float {
  position: absolute;
  color: #c05674;
  opacity: 0.7;
  font-size: 32rpx;
  animation: float-up 6s ease-in-out infinite;
}
.f1 {
  left: 24rpx;
  bottom: 24rpx;
  animation-delay: 0s;
}
.f2 {
  left: 120rpx;
  bottom: 40rpx;
  animation-delay: 0.6s;
}
.f3 {
  left: 210rpx;
  bottom: 30rpx;
  animation-delay: 1.2s;
}
.f4 {
  right: 120rpx;
  bottom: 20rpx;
  animation-delay: 1.8s;
}
.f5 {
  right: 40rpx;
  bottom: 42rpx;
  animation-delay: 2.4s;
}
.f6 {
  left: 60rpx;
  bottom: 80rpx;
  animation-delay: 3s;
}

@keyframes float-up {
  0% {
    transform: translateY(0) scale(1);
    opacity: 0;
  }
  10% {
    opacity: 0.7;
  }
  50% {
    transform: translateY(-26rpx) scale(1.06);
  }
  90% {
    opacity: 0.7;
  }
  100% {
    transform: translateY(0) scale(1);
    opacity: 0;
  }
}
</style>
