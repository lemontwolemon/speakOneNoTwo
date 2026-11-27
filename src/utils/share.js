import { Storage, getSrc } from "@/utils";
export default {
  onShareAppMessage: () => {
    const userInfo = Storage.get("userInfo", {});
    return {
      title: `${userInfo.nickname || "我"}邀请你一起记录美好时光`,
      path: `/pages/index/index?inviteCode=${
        userInfo.id
      }&inviterName=${encodeURIComponent(userInfo.nickname)}`,
      imageUrl: getSrc(userInfo.avatar),
    };
  },
};
