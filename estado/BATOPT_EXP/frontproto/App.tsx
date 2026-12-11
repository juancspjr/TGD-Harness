import { useState, useEffect } from 'react';
export function Panel({ title }: { title: string }) {
  const [n, setN] = useState(0);
  useEffect(() => { document.title = title; }, [title]);
  return <section>{title}{n}</section>;
}
export const Badge = ({ label }: { label: string }) => <span>{label}</span>;
