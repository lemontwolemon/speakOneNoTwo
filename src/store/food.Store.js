import { defineStore } from "pinia";
import { ref } from "vue";
import { foodApi } from "@/service/api";

export const useFoodStore = defineStore("food", () => {
  const dishes = ref([]);
  const page = ref(1);

  const addPage = () => {
    page.value += 1;
  };

  const getDishes = async () => {
    const result = await foodApi.get(page.value);
    if (result.success) {
      dishes.value = dishes.value.concat(result.data);
    }
  };

  const addDishes = (newDishes) => {
    dishes.value.unshift(newDishes);
    console.log(dishes.value, "dishes");
  };

  const init = () => {
    dishes.value = [];
    page.value = 1;
  };

  return {
    dishes,
    page,
    addPage,
    getDishes,
    addDishes,
    init,
  };
});
