/* Period buttons on the landing chart: move the highlighter and say how much
   the price changed. The server already rendered every value used here. */
(function () {
  "use strict";

  var highlight = document.getElementById("highlight");
  var change = document.getElementById("period-change");
  var buttons = document.querySelectorAll(".periods button");

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      buttons.forEach(function (other) {
        other.setAttribute("aria-pressed", String(other === button));
      });
      highlight.style.setProperty("--from", button.dataset.from + "%");
      change.textContent = button.dataset.change;
      change.className = "change " + button.dataset.direction;
    });
  });
})();
