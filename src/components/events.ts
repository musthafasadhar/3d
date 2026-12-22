/** Small messages between separate parts of the page. */
export const openVideo = (id: string) => window.dispatchEvent(new CustomEvent("open-video", { detail: id }));
export const filterClient = (id: string) => window.dispatchEvent(new CustomEvent("filter-client", { detail: id }));

export function listen(name: "open-video" | "filter-client", fn: (id: string) => void) {
  const h = (e: Event) => fn((e as CustomEvent<string>).detail);
  window.addEventListener(name, h);
  return () => window.removeEventListener(name, h);
}
