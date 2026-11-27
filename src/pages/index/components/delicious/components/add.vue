<script setup>
import { ref, computed } from "vue";
import { foodApi, fileApi } from "@/service/api";
import { getSrc } from "@/utils";
import { useFoodStore } from "@/store/food.Store";

const foodStore = useFoodStore();

const name = ref("");
const desc = ref("");
const file = ref("");

const descCount = computed(() => desc.value.length);
const maxDesc = ref(120);

const pickImage = () => {
  if (file.value) return;
  uni.chooseImage({
    count: 1,
    sizeType: ["compressed"],
    sourceType: ["album", "camera"],
    success: async (res) => {
      const tempFilePath = res.tempFilePaths[0];
      const result = await fileApi.uploadImage(tempFilePath);
      if (result.success) {
        file.value = result.data.file_id;
        uni.showToast({ title: "图片上传成功", icon: "success" });
      } else {
        uni.showToast({ title: "图片上传失败", icon: "none" });
      }
    },
  });
};

const removeImage = () => {
  file.value = "";
};

const validate = () => {
  if (!name.value.trim()) {
    uni.showToast({ title: "请填写菜名", icon: "none" });
    return false;
  }
  if (desc.value.length > maxDesc.value) {
    uni.showToast({ title: `描述不超过${maxDesc.value}字`, icon: "none" });
    return false;
  }
  return true;
};

const handleSubmit = async () => {
  if (!validate()) return;
  const data = {
    name: name.value,
    desc: desc.value,
    file: file.value,
  };
  const result = await foodApi.add(data);
  if (result.success) {
    uni.showToast({ title: "创建成功", icon: "success" });
    setTimeout(() => {
      foodStore.addDishes({
        id: result.data.id,
        name: name.value,
        desc: desc.value,
        file: file.value,
      });
      file.value = "";
      name.value = "";
      desc.value = "";
      uni.navigateBack();
    }, 500);
  }
};
</script>

<template>
  <view class="add-page">
    <view class="form-card">
      <view class="card-header">
        <text class="title">添加灵感菜</text>
        <text class="sub">小小厨房 · 甜甜的味道</text>
        <view class="shine" />
      </view>

      <view class="form-body">
        <!-- 菜名 -->
        <view class="form-item">
          <text class="label">菜名</text>
          <input
            class="input"
            placeholder="给它取个甜甜的名字吧"
            v-model="name"
            maxlength="40"
          />
        </view>

        <!-- 描述 -->
        <view class="form-item">
          <text class="label">描述</text>
          <textarea
            class="textarea"
            placeholder="口味/食材灵感/小记..."
            v-model="desc"
            :maxlength="maxDesc"
            auto-height
            show-confirm-bar="false"
          />
          <text class="count">{{ descCount }}/{{ maxDesc }}</text>
        </view>

        <!-- 图片 -->
        <view class="form-item">
          <text class="label">图片</text>
          <view v-if="!file" class="uploader" @tap="pickImage">
            <view class="plus">＋</view>
            <text class="uploader-tip">添加一张甜甜的照片</text>
          </view>
          <view v-else class="preview">
            <image :src="getSrc(file)" mode="aspectFill" class="img" />
            <view class="remove" @tap="removeImage">✕</view>
          </view>
        </view>
      </view>

      <view class="footer">
        <button class="submit" @tap="handleSubmit">提交</button>
      </view>

      <view class="decor-bubble b1" />
      <view class="decor-bubble b2" />
      <view class="decor-bubble b3" />
    </view>
  </view>
</template>

<style scoped>
.add-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff6d8 0%, #ffe4ec 100%);
  padding: 28rpx 24rpx 40rpx;
  box-sizing: border-box;
}
.form-card {
  position: relative;
  background: #ffffff;
  border-radius: 28rpx;
  box-shadow: 0 16rpx 40rpx rgba(255, 170, 0, 0.12);
  border: 2rpx solid rgba(255, 170, 0, 0.25);
  overflow: hidden;
}
.card-header {
  position: relative;
  padding: 28rpx 28rpx 8rpx;
}
.title {
  font-size: 34rpx;
  font-weight: 800;
  color: #ff7a00;
}
.sub {
  margin-top: 8rpx;
  font-size: 22rpx;
  color: #b36b6b;
}
.shine {
  position: absolute;
  top: 0;
  left: -40%;
  width: 60%;
  height: 200%;
  background: linear-gradient(
    90deg,
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.55) 50%,
    rgba(255, 255, 255, 0) 100%
  );
  transform: rotate(20deg);
  animation: shine 5s linear infinite;
}
@keyframes shine {
  0% {
    transform: translateX(-60%) rotate(20deg);
  }
  100% {
    transform: translateX(220%) rotate(20deg);
  }
}
.form-body {
  padding: 12rpx 28rpx 24rpx;
}
.form-item {
  margin-top: 22rpx;
  position: relative;
}
.label {
  display: block;
  font-size: 24rpx;
  color: #9c6e6e;
  margin-bottom: 12rpx;
}
.input {
  width: 100%;
  height: 76rpx;
  padding: 0 24rpx;
  background: #fffaf0;
  border: 2rpx solid rgba(255, 204, 0, 0.35);
  border-radius: 18rpx;
  box-shadow: inset 0 2rpx 0 rgba(255, 255, 255, 0.7);
  box-sizing: border-box;
}
.textarea {
  width: 100%;
  min-height: 200rpx;
  padding: 16rpx 24rpx 40rpx 24rpx;
  background: #fff7fb;
  border: 2rpx solid rgba(255, 143, 171, 0.35);
  border-radius: 18rpx;
  box-shadow: inset 0 2rpx 0 rgba(255, 255, 255, 0.7);
  line-height: 1.6;
  box-sizing: border-box;
}
.count {
  position: absolute;
  right: 18rpx;
  bottom: 12rpx;
  font-size: 20rpx;
  color: #c07e7e;
}
.uploader {
  height: 220rpx;
  border: 2rpx dashed rgba(255, 143, 171, 0.6);
  border-radius: 18rpx;
  background: linear-gradient(135deg, #fff0b3 0%, #ffd1e1 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #c05674;
}
.plus {
  font-size: 56rpx;
  line-height: 1;
}
.uploader-tip {
  margin-top: 6rpx;
  font-size: 22rpx;
}
.preview {
  position: relative;
  height: 220rpx;
  border-radius: 18rpx;
  overflow: hidden;
}
.img {
  width: 100%;
  height: 100%;
}
.remove {
  position: absolute;
  right: 12rpx;
  top: 12rpx;
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.45);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
}
.footer {
  padding: 16rpx 28rpx 28rpx;
}
.submit {
  width: 100%;
  height: 88rpx;
  border-radius: 999rpx;
  background: linear-gradient(90deg, #ffcc00, #ff8fab);
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 700;
  box-shadow: 0 12rpx 28rpx rgba(255, 143, 171, 0.35);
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
  bottom: 120rpx;
}
.b3 {
  width: 80rpx;
  height: 80rpx;
  background: #ffe45e;
  right: 80rpx;
  bottom: -24rpx;
}
</style>
