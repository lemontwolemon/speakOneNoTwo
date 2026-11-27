<script setup>
import { ref, onMounted } from "vue";
import { locationApi } from "@/service/api";
import { getSrc } from "@/utils";
import BottomDrawerForm from "@/components/BottomDrawerForm.vue";

const latitude = ref();
const longitude = ref();

const initConverData = (data) => {
  return data.map((item, index) => ({
    id: Number(item.id) || index + 1,
    latitude: Number(item.latitude),
    longitude: Number(item.longitude),
    title: item.title,
    content: item.content,
    files: item.files,
    createdAtMs: (() => {
      const t = Date.parse(item.createTime);
      return Number.isFinite(t) ? t : 0;
    })(), // 解析为时间戳，排序用
    width: 30,
    height: 30,
    iconPath: "/static/marker.svg",
    anchor: {
      x: 0.5,
      y: 0.5,
    },
    customCallout: {
      anchorX: 0,
      anchorY: 0,
      display: "ALWAYS",
    },
  }));
};

const covers = ref([]);
const allMarkers = ref([]); // 存储所有原始标记点
const currentZoom = ref(10); // 当前缩放级别
const visibleMarkerIds = ref(new Set()); // 视口内可见的 marker id 集
let updateVisibleTimer = null; // 防抖定时器
const loadedImageIds = ref(new Set()); // 已加载图片的 marker id 集
const loadingImageIds = ref(new Set()); // 正在加载图片的 marker id 集
const outsideImageIds = ref(new Set()); // 视口外待加载的 marker id 集
const isViewportImagesLoaded = ref(false); // 视口内图片是否全部加载完成

// 根据地图缩放级别和距离过滤标记点
const filterMarkersByZoom = (markers, zoomLevel, keepLoadedImages = true) => {
  // 根据缩放级别确定距离阈值（米）
  const distanceThresholds = {
    3: 20000, // 世界级远
    4: 8000, // 洲际远
    5: 1000, // 很远的距离
    6: 500, // 远距离
    7: 200, // 中等距离
    8: 100, // 近距离
    9: 50, // 很近
    10: 20, // 非常近
    11: 10, // 极近
    12: 5, // 超近
    13: 2, // 几乎重叠
    14: 1, // 重叠
    15: 1, // 完全重叠
    16: 1, // 像素级
    17: 1, // 像素级
    18: 1, // 像素级
    19: 0.5, // 像素级
    20: 0.1, // 像素级
  };

  const threshold =
    distanceThresholds[zoomLevel] !== undefined
      ? distanceThresholds[zoomLevel]
      : zoomLevel <= 4
      ? 20000
      : 100;

  const result = [];
  const processed = new Set();

  for (const marker of markers) {
    if (processed.has(marker.id)) continue;

    // 找到与当前标记点距离小于阈值的所有点
    const nearbyMarkers = markers.filter((other) => {
      if (other.id === marker.id || processed.has(other.id)) return false;
      const distance = getDistance(
        marker.latitude,
        marker.longitude,
        other.latitude,
        other.longitude
      );
      return distance < threshold;
    });

    // 只显示最新的那个（当前marker）
    const markerWithVisibility = {
      ...marker,
      isVisible: true, // 符合过滤条件的标记点
      isLoaded: loadedImageIds.value.has(marker.id), // 是否已加载图片
    };
    result.push(markerWithVisibility);
    processed.add(marker.id);

    // 标记附近的其他点为已处理，不显示
    nearbyMarkers.forEach((nearby) => processed.add(nearby.id));
  }

  // 如果需要保留已加载的图片，添加被过滤掉但已加载的标记点
  if (keepLoadedImages) {
    const filteredIds = new Set(result.map((m) => m.id));
    markers.forEach((marker) => {
      if (!filteredIds.has(marker.id) && loadedImageIds.value.has(marker.id)) {
        result.push({
          ...marker,
          isVisible: false, // 不符合过滤条件，但保留在DOM中
          isLoaded: true,
        });
      }
    });
  }

  // 为了确保渲染层级中"最新"在最上层（许多地图组件后绘制的在上层），
  // 将结果按时间从旧到新排序，使最新项位于数组最后。
  return result.sort((a, b) => a.createdAtMs - b.createdAtMs);
};

// 计算两点间距离（米）
const getDistance = (lat1, lng1, lat2, lng2) => {
  const R = 6371000; // 地球半径（米）
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLng = ((lng2 - lng1) * Math.PI) / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos((lat1 * Math.PI) / 180) *
      Math.cos((lat2 * Math.PI) / 180) *
      Math.sin(dLng / 2) *
      Math.sin(dLng / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
};

const getCovers = async () => {
  const res = await locationApi.get();
  if (res.success) {
    allMarkers.value = initConverData(res.data);
    // 根据当前缩放级别过滤标记点，保留已加载的图片
    covers.value = filterMarkersByZoom(
      allMarkers.value,
      currentZoom.value,
      true
    ).reverse();

    // 刷新视口内可见图片集合（防抖）
    scheduleUpdateVisibleMarkers();

    // 重置加载状态
    isViewportImagesLoaded.value = false;
    loadingImageIds.value.clear();
    outsideImageIds.value.clear();
  }
};

const currentLatitude = ref();
const currentLongitude = ref();

const onRegionChange = (e) => {
  if (e.type === "end") {
    currentLatitude.value = e.detail.centerLocation.latitude;
    currentLongitude.value = e.detail.centerLocation.longitude;

    // 更新缩放级别并重新过滤标记点
    if (e.detail.scale !== undefined) {
      const newZoom = Math.round(e.detail.scale);
      if (newZoom !== currentZoom.value) {
        currentZoom.value = newZoom;
        // 重新过滤标记点，保留已加载的图片
        covers.value = filterMarkersByZoom(allMarkers.value, newZoom, true);
      }
    }

    // 区域变化完成后更新视口内可见的 markers（防抖）
    scheduleUpdateVisibleMarkers();
  } else if (e.type === "begin") {
    showContent.value = false;
  }
};

// 添加新标记点的方法
const drawerOpen = ref(false);

const addNewMarker = () => {
  drawerOpen.value = true;
};

// 获取当前位置
const getCurrentLocation = () => {
  uni.getLocation({
    type: "gcj02",
    success: (res) => {
      latitude.value = res.latitude;
      longitude.value = res.longitude;

      const mapContext = uni.createMapContext("myMap");
      mapContext.moveToLocation({
        latitude: res.latitude,
        longitude: res.longitude,
      });
    },
    fail: (err) => {
      uni.showToast({
        title: "定位失败",
        icon: "error",
      });
    },
  });
};

const showContent = ref(false);
const selectedMarker = ref(null);

const onMarkerTap = (e) => {
  const marker = covers.value.find((item) => item.id === e.detail.markerId);
  selectedMarker.value = marker || null;
  showContent.value = true;
};

const previewSelectedImage = () => {
  if (!selectedMarker.value || !selectedMarker.value.files) return;
  const files = Array.isArray(selectedMarker.value.files)
    ? selectedMarker.value.files
    : [selectedMarker.value.files];
  const urls = files.map((f) => getSrc(f)).filter(Boolean);
  if (!urls.length) return;
  uni.previewImage({
    current: urls[0],
    urls,
    indicator: "default",
  });
};

const handleSubmit = async () => {
  await getCovers();
  uni.showToast({
    title: "发布成功",
    icon: "success",
  });
};

onMounted(() => {
  getCurrentLocation();
  getCovers();
});

// 防抖调度：减少频繁更新导致的闪烁
const scheduleUpdateVisibleMarkers = (delay = 200) => {
  if (updateVisibleTimer) clearTimeout(updateVisibleTimer);
  updateVisibleTimer = setTimeout(() => {
    updateVisibleMarkers();
  }, delay);
};

// 检查视口内图片是否全部加载完成
const checkViewportImagesLoaded = () => {
  const visibleIds = Array.from(visibleMarkerIds.value);
  const loadedIds = Array.from(loadedImageIds.value);
  const loadingIds = Array.from(loadingImageIds.value);

  // 检查视口内是否有图片需要加载
  const needsLoading = visibleIds.some(
    (id) => !loadedIds.includes(id) && !loadingIds.includes(id)
  );

  if (!needsLoading && visibleIds.length > 0) {
    // 视口内所有图片都已加载完成
    isViewportImagesLoaded.value = true;
    // 开始加载视口外的图片
    loadOutsideImages();
  } else {
    isViewportImagesLoaded.value = false;
  }
};

// 加载视口外的图片
const loadOutsideImages = () => {
  if (isViewportImagesLoaded.value) {
    // 找出视口外且未加载的图片
    const outsideIds = covers.value
      .filter(
        (marker) =>
          !visibleMarkerIds.value.has(marker.id) &&
          !loadedImageIds.value.has(marker.id) &&
          !loadingImageIds.value.has(marker.id)
      )
      .map((marker) => marker.id);

    outsideImageIds.value = new Set(outsideIds);

    // 开始加载视口外的图片（限制同时加载的数量，避免性能问题）
    const maxConcurrent = 3;
    const toLoad = Array.from(outsideImageIds.value).slice(0, maxConcurrent);

    toLoad.forEach((id) => {
      loadingImageIds.value.add(id);
    });
  }
};

// 根据当前地图可视区域，计算应加载图片的 marker 集合
const updateVisibleMarkers = () => {
  try {
    const mapContext = uni.createMapContext("myMap");
    mapContext.getRegion({
      success: (res) => {
        const { southwest, northeast } = res;
        let minLat = Math.min(southwest.latitude, northeast.latitude);
        let maxLat = Math.max(southwest.latitude, northeast.latitude);
        let minLng = Math.min(southwest.longitude, northeast.longitude);
        let maxLng = Math.max(southwest.longitude, northeast.longitude);

        // 扩大可视边界，避免边缘频繁进出导致闪烁（加入20%缓冲）
        const latSpan = Math.max(1e-8, maxLat - minLat);
        const lngSpan = Math.max(1e-8, maxLng - minLng);
        const latPad = latSpan * 0.2;
        const lngPad = lngSpan * 0.2;
        minLat -= latPad;
        maxLat += latPad;
        minLng -= lngPad;
        maxLng += lngPad;

        const nextSet = new Set();
        for (const m of covers.value) {
          if (
            m.latitude >= minLat &&
            m.latitude <= maxLat &&
            m.longitude >= minLng &&
            m.longitude <= maxLng
          ) {
            nextSet.add(m.id);
          }
        }
        visibleMarkerIds.value = nextSet;

        // 检查视口内图片加载状态
        checkViewportImagesLoaded();
      },
    });
  } catch (e) {
    // 非微信端可能不支持，忽略
  }
};
</script>

<template>
  <view class="page-body">
    <view class="page-section page-section-gap">
      <view class="map-container">
        <map
          id="myMap"
          class="map"
          :latitude="latitude"
          :longitude="longitude"
          :markers="covers"
          show-location
          @regionchange="onRegionChange"
          @callouttap="onMarkerTap"
        >
          <!-- 自定义气泡内容 - 动态生成 -->
          <cover-view slot="callout">
            <cover-view
              v-for="marker in covers"
              :key="marker.id"
              :marker-id="marker.id"
              class="custom-callout"
              :class="{ 'marker-hidden': !marker.isVisible }"
            >
              <cover-image
                v-if="
                  visibleMarkerIds.has(marker.id) ||
                  marker.isLoaded ||
                  loadingImageIds.has(marker.id)
                "
                :src="getSrc(marker.files)"
                class="callout-image"
                :class="{
                  'loading-image':
                    loadingImageIds.has(marker.id) && !marker.isLoaded,
                }"
                @load="
                  () => {
                    // 图片加载成功后标记为已加载
                    loadedImageIds.add(marker.id);
                    loadingImageIds.delete(marker.id);
                    // 检查是否还有更多视口外图片需要加载
                    if (isViewportImagesLoaded) {
                      loadOutsideImages();
                    }
                    // 检查视口内图片是否全部加载完成
                    checkViewportImagesLoaded();
                  }
                "
                @error="
                  () => {
                    // 图片加载失败时也要从加载中集合移除
                    loadingImageIds.delete(marker.id);
                    // 检查是否还有更多视口外图片需要加载
                    if (isViewportImagesLoaded) {
                      loadOutsideImages();
                    }
                  }
                "
              ></cover-image>
            </cover-view>
          </cover-view>
        </map>
        <!-- 固定在地图中心的图标 -->
        <view class="center-marker">
          <view class="center-icon"></view>
        </view>
        <view class="map-bottom" :class="{ show: showContent }">
          <view class="fab-group">
            <view class="fab fab-checkin" @tap="addNewMarker">
              <image
                class="fab-icon"
                src="/static/checkin.svg"
                mode="widthFix"
              />
            </view>
            <view class="fab fab-locate" @tap="getCurrentLocation">
              <image
                class="fab-icon"
                src="/static/locate.svg"
                mode="widthFix"
              />
            </view>
          </view>
          <view class="map-content" :class="{ showContent: showContent }">
            <view class="content-header">
              <text class="content-title">{{
                selectedMarker?.title || ""
              }}</text>
              <text class="close-btn" @tap="showContent = false">×</text>
            </view>
            <view class="content-body">
              <text class="content-text">
                {{ selectedMarker?.content || "" }}
              </text>
              <view class="content-image-wrap">
                <image
                  v-if="selectedMarker && selectedMarker.files"
                  :src="
                    getSrc(
                      Array.isArray(selectedMarker.files)
                        ? selectedMarker.files[0]
                        : selectedMarker.files
                    )
                  "
                  class="content-image"
                  mode="heightFix"
                  @tap="previewSelectedImage"
                />
                <view v-else class="content-image placeholder">
                  <text class="placeholder-text">无图片</text>
                </view>
              </view>
            </view>
          </view>
        </view>
      </view>
    </view>
  </view>
  <BottomDrawerForm
    v-model="drawerOpen"
    :longitude="currentLongitude"
    :latitude="currentLatitude"
    @submit="handleSubmit"
  />
</template>

<style scoped>
.map-container {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
}

.map {
  width: 100%;
  height: 100%;
}

.center-marker {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 999;
  pointer-events: none;
}

.center-icon {
  width: 20rpx;
  height: 20rpx;
  background-color: #007aff;
  border: 2rpx solid #ffffff;
  border-radius: 50%;
  box-shadow: 0 2rpx 4rpx rgba(0, 0, 0, 0.3);
  position: relative;
}

.center-icon::after {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 8rpx;
  height: 8rpx;
  background-color: #ffffff;
  border-radius: 50%;
}

/* 自定义气泡样式 */
.custom-callout {
  width: 80rpx;
  height: 80rpx;
  background: white;
  padding: 8rpx;
  border-radius: 8rpx;
  border: 1px solid #ccc;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 80rpx;
  transition: opacity 0.3s ease-in-out;
}

/* 隐藏的标记点样式 */
.custom-callout.marker-hidden {
  opacity: 0;
  pointer-events: none;
}

.callout-image {
  width: 80rpx;
  height: 80rpx;
  object-fit: cover;
  display: block;
  border-radius: 4rpx;
  margin-bottom: 4rpx;
  transition: opacity 0.3s ease-in-out;
}

.loading-image {
  opacity: 0.6;
  background: #f0f0f0;
  position: relative;
}

.loading-image::after {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 20rpx;
  height: 20rpx;
  border: 2rpx solid #ccc;
  border-top: 2rpx solid #007aff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% {
    transform: translate(-50%, -50%) rotate(0deg);
  }
  100% {
    transform: translate(-50%, -50%) rotate(360deg);
  }
}

.map-bottom {
  position: absolute;
  left: 50%;
  bottom: -160px;
  transform: translateX(-50%);
  z-index: 999;
  width: 90%;
  display: flex;
  flex-direction: column;
  transition: bottom 0.5s ease-in-out;
  gap: 80rpx;
}

.action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 10rpx;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12rpx;
  padding: 12rpx 18rpx;
  box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.12);
}

.action-icon {
  width: 44rpx;
  height: 44rpx;
  display: block;
}

.action-text {
  font-size: 24rpx;
  color: #333;
}

.fab-group {
  display: flex;
  justify-content: space-between;
  z-index: 1000;
  height: 112rpx;
  position: relative;
}

.fab {
  width: 88rpx;
  height: 88rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: 0 8rpx 20rpx rgba(0, 0, 0, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
}

.fab-locate {
  position: absolute;
  top: 50%;
  right: 0;
  transform: translateY(-50%);
  background: #ffd54f;
}

.fab-checkin {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: #ff80ab;
}

.fab-icon {
  width: 44rpx;
  height: 44rpx;
}

/* 仅放大第一个按钮（打卡） */
.fab-checkin {
  width: 112rpx;
  height: 112rpx;
}
.fab-checkin .fab-icon {
  width: 56rpx;
  height: 56rpx;
}

.map-content {
  width: 100%;
  min-height: 140rpx;
  background-color: #fff;
  border-radius: 10rpx;
  box-shadow: 0 0 10px 0 rgba(0, 0, 0, 0.1);
  padding: 10rpx;
  opacity: 0;
  transition: opacity 0.5s ease-in-out;
}

.map-bottom.show {
  bottom: 30px;
}

.map-content.showContent {
  opacity: 1;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}

.content-title {
  font-size: 24rpx;
  font-weight: bold;
  color: #333;
}

.close-btn {
  font-size: 20rpx;
  color: #999;
  cursor: pointer;
}

.content-body {
  flex: 1;
}

.content-text {
  font-size: 20rpx;
  color: #444;
}

.content-image-wrap {
  margin-top: 10rpx;
  height: 220rpx; /* 固定高度 */
  width: 100%;
  border-radius: 8rpx;
  overflow: hidden;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}

.content-image {
  width: auto; /* 宽度自适应 */
  height: 100%; /* 固定高度适配 */
}

.content-image.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
}

.placeholder-text {
  font-size: 18rpx;
  color: #999;
}
</style>
