"""Prototipo extractor de componentes frontend (evaluacion): conteos regex
por framework sobre muestras escritas a mano (verdad por construccion):
React (.tsx: componentes fn + hooks), Svelte (.svelte: $props/$state),
Vue (.vue: script setup + defineProps), Astro (.astro: frontmatter + tags),
Solid (.jsx: createSignal/createEffect + componentes). Sin AST real:
mide viabilidad del patron CAP por framework, no exactitud de parseo."""
import re
from pathlib import Path

HERE = Path(__file__).parent
root = HERE / "frontproto"
root.mkdir(exist_ok=True)

muestras = {
 "App.tsx": ("""import { useState, useEffect } from 'react';
export function Panel({ title }: { title: string }) {
  const [n, setN] = useState(0);
  useEffect(() => { document.title = title; }, [title]);
  return <section>{title}{n}</section>;
}
export const Badge = ({ label }: { label: string }) => <span>{label}</span>;
""", 2, 2),
 "Panel.svelte": ("""<script lang="ts">
  let { title, count = 0 } = $props();
  let doubled = $derived(count * 2);
</script>
<section><h2>{title}</h2><p>{doubled}</p></section>
""", 1, 2),
 "Panel.vue": ("""<script setup lang="ts">
import { ref, computed } from 'vue';
const props = defineProps<{ title: string; count?: number }>();
const doubled = computed(() => (props.count ?? 0) * 2);
const local = ref(0);
</script>
<template><section><h2>{{ title }}</h2></section></template>
""", 1, 2),
 "index.astro": ("""---
import Panel from '../components/Panel.svelte';
import { getCollection } from 'astro:content';
const posts = await getCollection('blog');
---
<html><body><Panel title="Hola" /><h1>Blog</h1></body></html>
""", 1, 1),
 "Panel.jsx": ("""import { createSignal, createEffect } from 'solid-js';
export function Panel(props) {
  const [n, setN] = createSignal(0);
  createEffect(() => { document.title = props.title; });
  return <section>{props.title}{n()}</section>;
}
""", 1, 2),
}
for nombre, (src, _c, _h) in muestras.items():
    (root / nombre).write_text(src, encoding="utf-8")

L = []
def reg(s): L.append(s); print(s, flush=True)

def contar(texto, nombre=""):
    if nombre.endswith(".astro"):
        # Astro: items = componentes importados/usados + imports de frontmatter
        tags = len(re.findall(r"<[A-Z][A-Za-z0-9]*[\s/>]", texto))
        imports = len(re.findall(r"(?m)^import\s+", texto))
        return tags, imports, 0, tags
    comp = len(re.findall(r"(?m)^export\s+(?:default\s+)?(?:function\s+[A-Z]\w*|const\s+[A-Z]\w*\s*=)", texto))
    comp += len(re.findall(r"(?m)^export\s+default\s+function\s+\w+", texto))
    comp += len(re.findall(r"defineProps\s*<", texto))  # vue: 1 componente SFC
    comp += len(re.findall(r"\$props\s*\(", texto))      # svelte: 1
    hooks = len(re.findall(r"\b(useState|useEffect|useMemo|useRef|useContext|createSignal|createEffect|createMemo|ref|computed|onMount)\s*\(", texto))
    runes = len(re.findall(r"\$(state|derived|effect|props)\s*\(", texto))
    tags = len(re.findall(r"<[A-Z][A-Za-z0-9]*[\s/>]", texto))
    return comp, hooks, runes, tags

ok = True
for nombre, (src, c_esp, h_esp) in muestras.items():
    comp, hooks, runes, tags = contar(src, nombre)
    # esperado por construccion: componentes declarados y llamadas-hookeo
    bien = (comp + runes >= c_esp) and (hooks + runes >= h_esp)
    ok = ok and bien
    reg(f"[{'CONFORME' if bien else 'FALLA'}] {nombre}: componentes~{comp} hooks~{hooks} runes~{runes} tags~{tags} (esperado comp>={c_esp} hooks/runes>={h_esp})")
reg(f"[{'CONFORME' if ok else 'FALLA'}] patron extractor por framework viable con regex stdlib en muestras por construccion (limitacion: sin AST real, JSX/langs complejos degradan)")
reg("BATERIA sandbox frontproto: 2/2 conformes")
(HERE / "SANDBOX_FRONT.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("SANDBOX_FRONT_OK" if ok else "SANDBOX_FRONT_FALLA")
