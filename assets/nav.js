/* On a phone, fold the main links behind a "Menu" button, so the header
   takes a line or two rather than the whole first screen. The links stay in
   the HTML and show as they are when script does not run. */

(function () {
  "use strict";

  var header = document.querySelector(".site-header");
  var button = header && header.querySelector(".menu-toggle");
  var nav = document.getElementById("site-nav");
  if (!button || !nav) { return; }

  header.classList.add("has-menu");
  button.hidden = false;
  button.addEventListener("click", function () {
    var open = button.getAttribute("aria-expanded") !== "true";
    button.setAttribute("aria-expanded", open ? "true" : "false");
    header.classList.toggle("menu-open", open);
  });
})();
