import { defineStore } from "pinia";
import { ref } from "vue";

export const useTabStore = defineStore("tab", () => {
  const selectedIndex = ref(0);

  const setSelectedIndex = (index) => {
    selectedIndex.value = index;
  };

  return {
    selectedIndex,
    setSelectedIndex,
  };
});
