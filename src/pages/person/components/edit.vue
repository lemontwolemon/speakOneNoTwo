<script setup>
import { ref, reactive, onMounted } from "vue";
import { Storage, getSrc } from "@/utils";
import { userApi, fileApi } from "@/service";
import { useUserStore } from "@/store/user.Store";

const userStore = useUserStore();

// 响应式数据
const formData = reactive({
  id: "",
  nickname: "",
  loveDate: "",
  avatar: "",
});

const isLoading = ref(false);

// 初始化数据
onMounted(() => {
  const userInfo = Storage.get("userInfo", {});
  formData.nickname = userInfo.nickname || "";
  formData.loveDate = userInfo.loveDate || "";
  formData.avatar = userInfo.avatar || "";
  formData.id = userInfo.id || "";
});

// 选择头像
const chooseAvatar = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ["compressed"],
    sourceType: ["album", "camera"],
    success: async (res) => {
      const tempFilePath = res.tempFilePaths[0];
      try {
        // 使用改进的upload方法
        const result = await fileApi.uploadImage(tempFilePath);
        if (result.success) {
          formData.avatar = result.data.file_id;
          uni.showToast({
            title: "头像上传成功",
            icon: "success",
          });
        } else {
          uni.showToast({
            title: result.message || "上传失败",
            icon: "none",
          });
        }
      } catch (error) {
        uni.showToast({
          title: "上传失败，请重试",
          icon: "none",
        });
      }
    },
    fail: (err) => {
      uni.showToast({
        title: "选择头像失败",
        icon: "none",
      });
    },
  });
};

// 相恋日期选择器变化事件
const onBirthdayChange = (e) => {
  formData.loveDate = e.detail.value;
};

// 保存信息
const saveInfo = async () => {
  if (!formData.nickname.trim()) {
    uni.showToast({
      title: "请输入昵称",
      icon: "none",
    });
    return;
  }

  isLoading.value = true;

  try {
    const res = await userApi.update(formData);
    if (res.success) {
      const userInfo = Storage.get("userInfo", {});
      const updatedUserInfo = {
        ...userInfo,
        ...res.data,
      };
      Storage.set("userInfo", updatedUserInfo);
      userStore.setUserInfo(updatedUserInfo);
      uni.showToast({
        title: "保存成功",
        icon: "success",
      });
    } else {
      uni.showToast({
        title: res.message,
        icon: "none",
      });
    }
  } catch (error) {
    uni.showToast({
      title: "保存失败",
      icon: "none",
    });
  } finally {
    isLoading.value = false;
  }
};
</script>

<template>
  <view class="edit-container">
    <!-- 编辑内容 -->
    <view class="edit-content">
      <!-- 头像区域 -->
      <view class="avatar-section">
        <view class="avatar-container" @click="chooseAvatar">
          <image
            class="avatar-img"
            :src="
              formData.avatar
                ? formData.avatar.includes('http')
                  ? formData.avatar
                  : getSrc(formData.avatar)
                : ''
            "
            mode="aspectFill"
          />
        </view>
        <text class="avatar-hint">点击更换头像</text>
      </view>

      <!-- 表单区域 -->
      <view class="form-section">
        <!-- 昵称 -->
        <view class="form-item">
          <text class="form-label">昵称</text>
          <input
            class="form-input"
            v-model="formData.nickname"
            placeholder="请输入昵称"
            maxlength="20"
          />
        </view>

        <!-- 相恋日期 -->
        <view class="form-item">
          <text class="form-label">相恋日期</text>
          <view class="loveDate-container">
            <picker
              mode="date"
              :value="formData.loveDate"
              @change="onBirthdayChange"
              class="loveDate-picker"
            >
              <view class="loveDate-display">
                <text
                  class="loveDate-text"
                  :class="{ placeholder: !formData.loveDate }"
                >
                  {{ formData.loveDate || "请选择相恋日期" }}
                </text>
                <text class="calendar-icon">📅</text>
              </view>
            </picker>
          </view>
        </view>
      </view>

      <!-- 保存按钮 -->
      <view class="save-section">
        <button class="save-btn" @click="saveInfo" :disabled="isLoading">
          <text class="save-text" :class="{ saving: isLoading }">
            {{ isLoading ? "保存中..." : "保存信息" }}
          </text>
        </button>
      </view>
    </view>
  </view>
</template>

<style scoped>
.edit-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff3cd 0%, #f8d7da 100%);
  padding: 0 30rpx 40rpx;
}

.save-text {
  font-size: 28rpx;
  color: #fff;
  font-weight: 600;
}

.saving {
  opacity: 0.7;
}

/* 编辑内容 */
.edit-content {
  display: flex;
  flex-direction: column;
  gap: 40rpx;
}

/* 头像区域 */
.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20rpx;
  padding: 40rpx 0;
}

.avatar-container {
  position: relative;
  width: 200rpx;
  height: 200rpx;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: 0 8rpx 32rpx rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.avatar-container:active {
  transform: scale(0.95);
}

.avatar-img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
}

.camera-icon {
  font-size: 40rpx;
  color: #fff;
}

.change-text {
  font-size: 24rpx;
  color: #fff;
  font-weight: 500;
}

.avatar-hint {
  font-size: 24rpx;
  color: #666;
  font-weight: 500;
}

/* 表单区域 */
.form-section {
  background: #ffffff;
  border-radius: 24rpx;
  padding: 40rpx;
  box-shadow: 0 8rpx 32rpx rgba(0, 0, 0, 0.08);
  border: 1rpx solid rgba(255, 193, 7, 0.1);
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  margin-bottom: 40rpx;
}

.form-item:last-child {
  margin-bottom: 0;
}

.form-label {
  font-size: 28rpx;
  font-weight: 600;
  color: #333;
}

.form-input {
  padding: 20rpx 30rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 15rpx;
  font-size: 28rpx;
  color: #333;
  background: #fafafa;
  transition: all 0.3s ease;
}

.form-input:focus {
  border-color: #ffc107;
  background: #fff;
  box-shadow: 0 0 0 4rpx rgba(255, 193, 7, 0.1);
}

.loveDate-container {
  position: relative;
  display: flex;
  align-items: center;
}

.loveDate-picker {
  flex: 1;
  width: 100%;
}

.loveDate-display {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20rpx 30rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 15rpx;
  background: #fafafa;
  transition: all 0.3s ease;
}

.loveDate-display:active {
  border-color: #ffc107;
  background: #fff;
  box-shadow: 0 0 0 4rpx rgba(255, 193, 7, 0.1);
}

.loveDate-text {
  font-size: 28rpx;
  color: #333;
  flex: 1;
}

.loveDate-text.placeholder {
  color: #999;
}

.calendar-icon {
  font-size: 32rpx;
  color: #ffc107;
  margin-left: 10rpx;
}

.save-btn {
  width: 100%;
  padding: 0 40rpx;
  background: linear-gradient(135deg, #ffc107 0%, #ff9800 100%);
  border-radius: 25rpx;
  border: none;
  box-shadow: 0 8rpx 25rpx rgba(255, 193, 7, 0.4);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.save-btn::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  transition: left 0.5s;
}

.save-btn:active::before {
  left: 100%;
}

.save-btn:active {
  transform: translateY(2rpx);
  box-shadow: 0 6rpx 20rpx rgba(255, 193, 7, 0.3);
}

.save-btn:disabled {
  opacity: 0.6;
  transform: none;
  box-shadow: none;
}

.save-text {
  font-size: 32rpx;
  color: #fff;
  font-weight: 600;
  text-align: center;
  position: relative;
  z-index: 1;
  text-shadow: 0 2rpx 4rpx rgba(0, 0, 0, 0.2);
  letter-spacing: 2rpx;
}
</style>
