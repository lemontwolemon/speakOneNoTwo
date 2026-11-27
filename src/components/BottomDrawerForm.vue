<template>
  <view
    class="bottom-drawer"
    :class="{ 'is-open': modelValue }"
    @touchmove.stop.prevent
  >
    <!-- 遮罩层 -->
    <view class="mask" @tap="onCancel" v-show="modelValue" />

    <!-- 抽屉内容 -->
    <view class="panel" :style="panelStyle">
      <!-- 顶部信息头 -->
      <view class="header">
        <view class="left">
          <view class="badge">💛</view>
          <view class="title-block">
            <text class="subtitle">记录一个温柔的小瞬间</text>
          </view>
        </view>
        <button class="publish-btn" :loading="submitting" @tap="onConfirm">
          发布
        </button>
      </view>

      <!-- 内容分区 -->
      <scroll-view
        class="content"
        :scroll-y="true"
        :enhanced="true"
        :show-scrollbar="false"
        :scroll-with-animation="true"
      >
        <!-- 标题卡片 -->
        <view class="section card">
          <view class="section-title">
            <text class="dot" />
            <text>标题</text>
          </view>
          <input
            class="input large"
            type="text"
            :placeholder="titlePlaceholder"
            v-model.trim="params.title"
            :maxlength="titleMaxlength"
          />
        </view>

        <!-- 正文卡片 -->
        <view class="section card">
          <view class="section-title">
            <text class="dot" />
            <text>内容</text>
          </view>
          <view class="textarea-wrap">
            <textarea
              class="textarea"
              :placeholder="contentPlaceholder"
              v-model.trim="params.content"
              :maxlength="contentMaxlength"
              :auto-height="true"
            />
            <text class="counter"
              >{{ (params.content || "").length }}/{{ contentMaxlength }}</text
            >
          </view>
        </view>

        <!-- 图片卡片（单图） -->
        <view class="section card">
          <view class="section-title">
            <text class="dot" />
            <text>图片</text>
          </view>
          <view class="images">
            <view v-if="params.file" class="image-item">
              <image
                :src="getSrc(params.file)"
                mode="aspectFill"
                class="image"
                @tap="preview()"
              />
              <view class="remove" @tap.stop="remove()">×</view>
            </view>
            <view v-else class="uploader" @tap="chooseImages">
              <text class="plus">＋</text>
              <text class="tip">添加</text>
            </view>
          </view>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup>
import { reactive, ref, computed, watch } from "vue";
import { chooseAndUploadImage } from "@/service/upload.js";
import { getSrc } from "@/utils";
import { fileApi, locationApi } from "@/service";

const props = defineProps({
  longitude: { type: Number, default: 0 },
  latitude: { type: Number, default: 0 },
  file: { type: String, default: "" },
  modelValue: { type: Boolean, default: false },
  maxCount: { type: Number, default: 1 },
  titlePlaceholder: { type: String, default: "请输入标题" },
  contentPlaceholder: { type: String, default: "请输入内容" },
  titleMaxlength: { type: Number, default: 50 },
  contentMaxlength: { type: Number, default: 500 },
  panelHeight: { type: String, default: "85vh" },
  uploadUrl: { type: String, default: "/file/upload" },
  formData: { type: Object, default: () => ({}) },
  headers: { type: Object, default: () => ({}) },
});

const params = ref({
  title: "",
  content: "",
  longitude: 0,
  latitude: 0,
  file: "",
});

const emit = defineEmits(["update:modelValue", "submit"]);

const submitting = ref(false);

const panelStyle = computed(() => `height: ${props.panelHeight};`);

watch(
  () => props.modelValue,
  (val) => {
    emit("update:modelValue", val);
  }
);

watch(
  () => props.longitude,
  () => {
    params.value.longitude = props.longitude;
    params.value.latitude = props.latitude;
    params.value.file = props.file;
  }
);

function onCancel() {
  emit("update:modelValue", false);
}

async function chooseImages() {
  if (params.value.file) return;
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
          params.value.file = result.data.file_id;
          uni.showToast({
            title: "图片上传成功",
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
        title: "选择图片失败",
        icon: "none",
      });
    },
  });
}

function preview() {
  if (!params.value.file) return;
  uni.previewImage({
    current: getSrc(params.value.file),
    urls: [getSrc(params.value.file)],
    indicator: "default",
  });
}

function remove() {
  params.value.file = "";
}

async function onConfirm() {
  if (submitting.value) return;
  submitting.value = true;
  const data = {
    title: params.value.title,
    content: params.value.content,
    longitude: params.value.longitude,
    latitude: params.value.latitude,
    files: params.value.file,
  };
  const result = await locationApi.add(data);
  if (result.success) {
    params.value.title = "";
    params.value.content = "";
    params.value.file = "";
    params.value.longitude = 0;
    params.value.latitude = 0;
    emit("submit");
  } else {
    uni.showToast({
      title: "发布失败",
      icon: "none",
    });
  }
  submitting.value = false;
  emit("update:modelValue", false);
}
</script>

<style scoped lang="scss">
.bottom-drawer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  top: 0;
  z-index: 10000;
  pointer-events: none;
  &.is-open {
    pointer-events: auto;
  }

  .mask {
    position: absolute;
    left: 0;
    right: 0;
    top: 0;
    bottom: 0;
    background: linear-gradient(
      135deg,
      rgba(255, 243, 205, 0.35),
      rgba(248, 215, 218, 0.35)
    );
    backdrop-filter: blur(6px);
  }

  .panel {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(180deg, #ffffff 0%, #fffefe 60%, #fff7fb 100%);
    border-top-left-radius: 28rpx;
    border-top-right-radius: 28rpx;
    transform: translateY(100%);
    transition: transform 0.28s ease;
    padding-bottom: env(safe-area-inset-bottom);
    box-shadow: 0 -12rpx 40rpx rgba(230, 126, 34, 0.08),
      0 -6rpx 18rpx rgba(0, 0, 0, 0.06);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  &.is-open .panel {
    transform: translateY(0);
  }

  .header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 28rpx 28rpx;
    background: linear-gradient(135deg, #fff3cd 0%, #f8d7da 100%);
    border-bottom: 1rpx solid rgba(255, 193, 7, 0.2);
    position: relative; /* 供右侧按钮绝对定位 */
    .left {
      display: flex;
      align-items: center;
      gap: 16rpx;
      padding-right: 140rpx; /* 预留给右侧发布按钮的空间，避免遮挡 */
      .badge {
        width: 56rpx;
        height: 56rpx;
        border-radius: 16rpx;
        background: linear-gradient(135deg, #ffe08a, #ffc0cb);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 6rpx 16rpx rgba(255, 193, 7, 0.25);
        border: 1rpx solid rgba(255, 193, 7, 0.5);
      }
      .title-block {
        display: flex;
        flex-direction: column;
        .subtitle {
          margin-top: 6rpx;
          font-size: 22rpx;
          color: #b08900;
        }
      }
    }
    .publish-btn {
      padding: 14rpx 26rpx;
      background: linear-gradient(135deg, #ffc107 0%, #f8d7da 100%);
      color: #8a4b00;
      border-radius: 999rpx;
      border: 1rpx solid rgba(255, 193, 7, 0.55);
      box-shadow: 0 6rpx 16rpx rgba(255, 193, 7, 0.25);
      font-size: 26rpx;
      line-height: 1;
      position: absolute; /* 固定到最右边 */
      right: 20rpx;
      top: 50%;
      transform: translateY(-50%);
      z-index: 1;
    }
  }

  .content {
    padding: 18rpx 24rpx 32rpx;
    /* 作为 scroll-view：需要明确高度或弹性占位 */
    flex: 1;
    height: 100%;
    box-sizing: border-box;
    .section {
      & + .section {
        margin-top: 24rpx;
      }
    }
    .section-title {
      display: flex;
      align-items: center;
      gap: 12rpx;
      color: #7f8c8d;
      font-size: 26rpx;
      .dot {
        width: 12rpx;
        height: 12rpx;
        background: linear-gradient(135deg, #ffc107, #f8d7da);
        border-radius: 50%;
        display: inline-block;
      }
      .hint {
        margin-left: 8rpx;
        font-size: 22rpx;
        color: #b08900;
      }
    }
    .card {
      background: #fff;
      border-radius: 20rpx;
      padding: 20rpx 22rpx;
      box-shadow: 0 8rpx 24rpx rgba(255, 193, 7, 0.12),
        0 2rpx 8rpx rgba(0, 0, 0, 0.04);
      border: 2rpx solid rgba(255, 193, 7, 0.25);
    }
    .input.large {
      margin-top: 16rpx;
      background: linear-gradient(180deg, #fff 0%, #fffdf6 100%);
      border-radius: 16rpx;
      padding: 28rpx; /* 增加内边距以增高 */
      font-size: 30rpx;
      border: 2rpx solid rgba(255, 193, 7, 0.35);
      box-shadow: inset 0 1rpx 0 rgba(255, 255, 255, 0.6);
      box-sizing: border-box;
      width: 100%;
      min-height: 96rpx; /* 保证足够高度 */
      display: block; /* 统一渲染行为 */
    }
    .textarea-wrap {
      position: relative;
      margin-top: 16rpx;
    }
    .textarea {
      width: 100%;
      background: linear-gradient(180deg, #fff 0%, #fffdf6 100%);
      border-radius: 16rpx;
      padding: 22rpx 22rpx 40rpx;
      min-height: 200rpx;
      font-size: 28rpx;
      border: 2rpx solid rgba(255, 193, 7, 0.35);
      box-shadow: inset 0 1rpx 0 rgba(255, 255, 255, 0.6);
      box-sizing: border-box;
    }
    .counter {
      position: absolute;
      right: 16rpx;
      bottom: 12rpx;
      font-size: 22rpx;
      color: #b08900;
    }

    .images {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      grid-gap: 16rpx;
      margin-top: 16rpx;
      .image-item,
      .uploader {
        height: 200rpx;
      }
      .image-item {
        position: relative;
        border-radius: 18rpx;
        overflow: hidden;
        box-shadow: 0 6rpx 16rpx rgba(255, 193, 7, 0.18);
        border: 2rpx solid rgba(255, 193, 7, 0.35);
      }
      .image {
        width: 100%;
        height: 100%;
      }
      .remove {
        position: absolute;
        right: 8rpx;
        top: 8rpx;
        width: 40rpx;
        height: 40rpx;
        border-radius: 50%;
        background: linear-gradient(135deg, #ffc107, #f8d7da);
        color: #8a4b00;
        text-align: center;
        line-height: 40rpx;
        font-size: 24rpx;
        box-shadow: 0 4rpx 10rpx rgba(255, 193, 7, 0.25);
        border: 1rpx solid rgba(255, 193, 7, 0.55);
      }
      .uploader {
        border-radius: 18rpx;
        background: linear-gradient(180deg, #fff 0%, #fffdf6 100%);
        border: 2rpx dashed rgba(255, 193, 7, 0.55);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
        box-shadow: 0 6rpx 16rpx rgba(255, 193, 7, 0.12);
        .plus {
          font-size: 48rpx;
          color: #e6a700;
          line-height: 1;
        }
        .tip {
          margin-top: 6rpx;
          font-size: 22rpx;
          color: #b08900;
        }
      }
    }
  }

  /* 底部操作条已移除 */
}
</style>
