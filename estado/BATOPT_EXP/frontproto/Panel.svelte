<script lang="ts">
  let { title, count = 0 } = $props();
  let doubled = $derived(count * 2);
</script>
<section><h2>{title}</h2><p>{doubled}</p></section>
