<script setup lang="ts">
import { ref, computed } from 'vue';
const props = defineProps<{ title: string; count?: number }>();
const doubled = computed(() => (props.count ?? 0) * 2);
const local = ref(0);
</script>
<template><section><h2>{{ title }}</h2></section></template>
