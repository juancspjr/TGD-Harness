import { createSignal, createEffect } from 'solid-js';
export function Panel(props) {
  const [n, setN] = createSignal(0);
  createEffect(() => { document.title = props.title; });
  return <section>{props.title}{n()}</section>;
}
