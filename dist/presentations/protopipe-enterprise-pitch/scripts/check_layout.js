// Runs in Chromium on a PDF export or the current Reveal slide. Inspect individual lines rather
// than container bounds; Reveal uses full-height sections and layered cards.
(screenSlide = false) => {
  const issues = [];
  const slides = [];
  const footerHeight = 40;
  const pages = screenSlide ? [document.documentElement] : document.querySelectorAll(".pdf-page");
  for (const [index, page] of pages.entries()) {
    const slide = screenSlide ? Reveal.getCurrentSlide() : page.querySelector("section");
    const title = slide.querySelector(
      slide.id === "title-slide" ? ".subtitle" : "h1, h2"
    )?.innerText.trim();
    slides.push({title, text: slide.innerText});
    const bounds = screenSlide
      ? {left: 0, right: innerWidth, top: 0, bottom: innerHeight}
      : page.getBoundingClientRect();
    const content = [];
    const report = message => issues.push(`Page ${screenSlide ? Reveal.getSlidePastCount() + 1 : index + 1} (${slide.id}): ${message}`);
    if (!title) report("missing slide heading");

    function inspect(rect, label) {
      if (!rect.width || !rect.height) return;
      if (rect.left < bounds.left - 1 || rect.right > bounds.right + 1 ||
          rect.top < bounds.top - 1 || rect.bottom > bounds.bottom - footerHeight) {
        report("outside canvas or in footer: " + label);
      }
      for (const {rect: other, label: otherLabel} of content) {
        const width = Math.min(rect.right, other.right) - Math.max(rect.left, other.left);
        const height = Math.min(rect.bottom, other.bottom) - Math.max(rect.top, other.top);
        // Font ascent/descent boxes can touch across closely spaced lines.
        if (width > 3 && height > 0.25 * Math.min(rect.height, other.height)) {
          report("overlapping content: " + label + " / " + otherLabel);
        }
      }
      content.push({rect, label});
    }

    const walker = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const value = node.textContent.trim();
      if (!value || node.parentElement.closest("aside.notes, svg, script, style")) continue;
      range.selectNodeContents(node);
      for (const rect of range.getClientRects()) inspect(rect, value.slice(0, 45));
    }
    for (const el of slide.querySelectorAll("img, iframe")) {
      inspect(el.getBoundingClientRect(), el.alt || el.title || el.tagName);
    }
  }
  return {issues, slides};
}
