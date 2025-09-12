<script setup>
import { ref, onMounted } from "vue";

const latitude = ref();
const longitude = ref();

const covers = ref([
  {
    id: 1,
    latitude: 23.125163,
    longitude: 113.264435,
    width: 30,
    height: 30,
    iconPath:
      "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAiIGhlaWdodD0iMzAiIHZpZXdCb3g9IjAgMCAzMCAzMCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iMTIiIGZpbGw9IiNmZjAwMDAiLz4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iNiIgZmlsbD0iI2ZmZmZmZiIvPgo8L3N2Zz4K",
    anchor: {
      x: 0.5,
      y: 0.5,
    },
    customCallout: {
      anchorX: 0,
      anchorY: 0,
      display: "ALWAYS",
    },
  },
  {
    id: 2,
    latitude: 23.130163,
    longitude: 113.270435,
    width: 30,
    height: 30,
    iconPath:
      "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAiIGhlaWdodD0iMzAiIHZpZXdCb3g9IjAgMCAzMCAzMCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iMTIiIGZpbGw9IiMwMDc4ZmYiLz4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iNiIgZmlsbD0iI2ZmZmZmZiIvPgo8L3N2Zz4K",
    anchor: {
      x: 0.5,
      y: 0.5,
    },
    customCallout: {
      anchorX: 0,
      anchorY: 0,
      display: "ALWAYS",
    },
  },
  {
    id: 3,
    latitude: 23.120163,
    longitude: 113.280435,
    width: 30,
    height: 30,
    iconPath:
      "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAiIGhlaWdodD0iMzAiIHZpZXdCb3g9IjAgMCAzMCAzMCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iMTIiIGZpbGw9IiNmZmZmMDAiLz4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iNiIgZmlsbD0iI2ZmZmZmZiIvPgo8L3N2Zz4K",
    anchor: {
      x: 0.5,
      y: 0.5,
    },
    customCallout: {
      anchorX: 0,
      anchorY: 0,
      display: "ALWAYS",
    },
  },
]);

const currentLatitude = ref();
const currentLongitude = ref();

const onRegionChange = (e) => {
  if (e.type === "end") {
    currentLatitude.value = e.detail.centerLocation.latitude;
    currentLongitude.value = e.detail.centerLocation.longitude;
  } else if (e.type === "begin") {
    showContent.value = false;
  }
};

// 添加新标记点的方法
const addNewMarker = () => {
  const newId = covers.value.length + 1;
  const newMarker = {
    id: newId,
    latitude: currentLatitude.value || 23.125163 + (Math.random() - 0.5) * 0.01,
    longitude:
      currentLongitude.value || 113.264435 + (Math.random() - 0.5) * 0.01,
    width: 30,
    height: 30,
    iconPath: `data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAiIGhlaWdodD0iMzAiIHZpZXdCb3g9IjAgMCAzMCAzMCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iMTIiIGZpbGw9IiM${Math.floor(
      Math.random() * 16777215
    )
      .toString(16)
      .padStart(
        6,
        "0"
      )}Ii8+CjxjpcmNsZSBjeD0iMTUiIGN5PSIxNSIgcj0iNiIgZmlsbD0iI2ZmZmZmZiIvPgo8L3N2Zz4K`,
    anchor: {
      x: 0.5,
      y: 0.5,
    },
    customCallout: {
      anchorX: 0,
      anchorY: 0,
      display: "ALWAYS",
    },
  };
  covers.value.push(newMarker);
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

const onMarkerTap = (e) => {
  const marker = covers.value.find((item) => item.id === e.detail.markerId);
  console.log(marker, "marker");
  showContent.value = true;
};

onMounted(() => {
  getCurrentLocation();
});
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
            >
              <cover-image
                src="/static/logo.png"
                class="callout-image"
              ></cover-image>
            </cover-view>
          </cover-view>
        </map>
        <!-- 固定在地图中心的图标 -->
        <view class="center-marker">
          <view class="center-icon"></view>
        </view>
        <view class="map-content" :class="{ show: showContent }">
          <view class="content-header">
            <text class="content-title">标记点信息</text>
            <text class="close-btn" @tap="showContent = false">×</text>
          </view>
          <view class="content-body">
            <text class="content-text">点击地图上的标记点查看详细信息</text>
          </view>
        </view>
      </view>
    </view>
    <view class="page-section">
      <button @click="getCurrentLocation" type="primary">获取当前位置</button>
    </view>
  </view>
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
  width: 20px;
  height: 20px;
  background-color: #007aff;
  border: 2px solid #ffffff;
  border-radius: 50%;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  position: relative;
}

.center-icon::after {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 8px;
  height: 8px;
  background-color: #ffffff;
  border-radius: 50%;
}

/* 自定义气泡样式 */
.custom-callout {
  background: white;
  padding: 8px;
  border-radius: 8px;
  border: 1px solid #ccc;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 80px;
}

.callout-image {
  width: 40px;
  height: 40px;
  border-radius: 4px;
  margin-bottom: 4px;
}

.map-content {
  position: absolute;
  left: 50%;
  bottom: -150px;
  transform: translateX(-50%);
  z-index: 999;
  width: 90%;
  height: 100px;
  background-color: #fff;
  border-radius: 10px;
  box-shadow: 0 0 10px 0 rgba(0, 0, 0, 0.1);
  padding: 10px;
  opacity: 0;
  transition: bottom 0.5s ease-in-out, opacity 0.5s ease-in-out;
}

.map-content.show {
  bottom: 30px;
  opacity: 1;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.content-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.close-btn {
  font-size: 20px;
  color: #999;
  cursor: pointer;
}

.content-body {
  flex: 1;
}

.content-text {
  font-size: 14px;
  color: #666;
}
</style>
