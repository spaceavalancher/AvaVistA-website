"use strict";

for (const button of document.querySelectorAll("button[data-video]")) {
    button.addEventListener("click", () => {
        const iframe = document.createElement("iframe");
        iframe.src = "https://www.youtube-nocookie.com/embed/" + button.dataset.video + "?autoplay=1";
        iframe.title = button.dataset.title;
        iframe.referrerPolicy = "strict-origin-when-cross-origin";
        iframe.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        iframe.allowFullscreen = true;
        button.closest(".player").replaceChildren(iframe);
        iframe.focus();
    }, { once: true });
}
