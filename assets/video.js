"use strict";

for (const button of document.querySelectorAll("button[data-video]")) {
    button.addEventListener("click", () => {
        const iframe = document.createElement("iframe");
        iframe.src = "https://www.youtube-nocookie.com/embed/" + button.dataset.video;
        iframe.title = "AvaVistA tutorial video";
        iframe.referrerPolicy = "strict-origin-when-cross-origin";
        iframe.allowFullscreen = true;
        button.closest(".player").replaceChildren(iframe);
        iframe.focus();
    }, { once: true });
}
