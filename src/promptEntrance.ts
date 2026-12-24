import type { MessageId } from "@t3tools/contracts";

// An acknowledgement can replace the optimistic message before its first paint.
// Claim each local send once, even if the list later recycles the row.
const localSends = new Set<MessageId>();

export function markPromptSent(id: MessageId) {
  localSends.add(id);
  setTimeout(() => localSends.delete(id), 2000);
}

export function revealSentPrompt(bubble: HTMLElement | null, id: MessageId) {
  if (!bubble || !localSends.delete(id)) return;
  const view = bubble.ownerDocument.defaultView;
  if (!view || view.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  // A long timeline may mount the new row below the viewport before scrolling to it.
  const observer = new view.IntersectionObserver((entries) => {
    const entry = entries.findLast((item) => item.isIntersecting);
    if (!entry || bubble.dataset.promptEntry !== "waiting") return;
    observer.disconnect();
    // Read the launch point once. The timeline handles scrolling during the flight.
    const composer = bubble
      .closest("[data-chat-column]")
      ?.querySelector("[data-chat-composer-main-surface]");
    if (composer) {
      const offset = composer.getBoundingClientRect().top - 12 - entry.boundingClientRect.bottom;
      bubble.style.setProperty("--rf-prompt-travel", `${Math.round(offset)}px`);
    }
    bubble.dataset.promptEntry = "visible";
  });
  bubble.dataset.promptEntry = "waiting";
  observer.observe(bubble);
  view.setTimeout(() => {
    observer.disconnect();
    delete bubble.dataset.promptEntry;
    bubble.style.removeProperty("--rf-prompt-travel");
  }, 1800);
}
