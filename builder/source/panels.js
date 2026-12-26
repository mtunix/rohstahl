// The small things that open on top of the page: menus, dialogs and short messages.

const MESSAGE_TIME = 7000; // milliseconds

let messageEnd; // the timer that takes the message away

/** A menu closes with a click elsewhere, with Escape and with every button marked data-closes. */
export function connectMenus() {
  const menus = [...document.querySelectorAll("details.menu")];
  document.addEventListener("click", (event) => {
    for (const menu of menus) if (!menu.contains(event.target) || event.target.closest("[data-closes]")) menu.open = false;
  });
  for (const menu of menus) {
    menu.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !menu.open) return;
      menu.open = false;
      menu.querySelector("summary").focus();
    });
  }
}

/** A dialog closes with Escape, with its own button and with a click beside it. */
export function connectDialogs() {
  for (const dialog of document.querySelectorAll("dialog")) {
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
  }
}

/** Shows a message at the lower edge for a while, or until the next one. It is above dialogs, too. */
export function say(text, { stays = false } = {}) {
  const message = document.getElementById("message");
  hideMessage(message);
  message.textContent = "";
  message.showPopover?.();
  message.classList.add("is-shown"); // for browsers without popovers
  message.textContent = text;
  if (!stays) messageEnd = setTimeout(() => hideMessage(message), MESSAGE_TIME);
}

function hideMessage(message) {
  clearTimeout(messageEnd);
  if (message.classList.contains("is-shown")) message.hidePopover?.();
  message.classList.remove("is-shown");
}
