/* Site behaviour: reveal-on-scroll + contact form that opens WhatsApp.
   No server, no third-party scripts. */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  /* Reveal: rAF scan instead of IntersectionObserver alone — a jump to an
     anchor can skip past an element without crossing a threshold, leaving it
     invisible forever. Everything above the fold line is revealed. */
  function setupReveal() {
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var pending = Array.prototype.slice.call(document.querySelectorAll(".rv"));
    if (reduce) {
      pending.forEach(function (el) {
        el.classList.add("in");
      });
      return;
    }
    function tick() {
      pending = pending.filter(function (el) {
        if (el.getBoundingClientRect().top < window.innerHeight * 0.86) {
          el.classList.add("in");
          return false;
        }
        return true;
      });
      if (pending.length) window.requestAnimationFrame(tick);
    }
    window.requestAnimationFrame(tick);
  }

  /* Israeli phone: digits only, 972 prefix → 0, then 0 + 8-9 digits. */
  function isValidPhone(raw) {
    var d = String(raw).replace(/\D/g, "").replace(/^972/, "0");
    return /^0\d{8,9}$/.test(d);
  }

  function showError(input, message) {
    var id = input.id + "-error";
    var el = document.getElementById(id);
    if (!el) {
      el = document.createElement("p");
      el.id = id;
      el.className = "error";
      input.insertAdjacentElement("afterend", el);
    }
    el.textContent = message;
    input.setAttribute("aria-invalid", "true");
    input.setAttribute("aria-describedby", id);
  }

  function clearErrors(form) {
    form.querySelectorAll(".error").forEach(function (el) {
      el.remove();
    });
    form.querySelectorAll("[aria-invalid]").forEach(function (el) {
      el.removeAttribute("aria-invalid");
      el.removeAttribute("aria-describedby");
    });
  }

  function buildMessage(form) {
    var lines = ["היי, הגעתי מהאתר."];
    var name = form.elements.name.value.trim();
    var workshop = form.elements.workshop ? form.elements.workshop.value : "";
    var message = form.elements.message.value.trim();
    lines.push("שמי " + name + ".");
    if (workshop) lines.push("אשמח לפרטים על: " + workshop + ".");
    if (message) lines.push(message);
    lines.push("טלפון: " + form.elements.phone.value.trim());
    return lines.join("\n");
  }

  function setupContactForm() {
    var form = document.getElementById("contact-form");
    if (!form) return;
    var status = document.getElementById("form-status");
    var waNumber = form.getAttribute("data-wa");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      clearErrors(form);
      var ok = true;
      if (!form.elements.name.value.trim()) {
        showError(form.elements.name, "נא למלא שם.");
        ok = false;
      }
      if (!isValidPhone(form.elements.phone.value)) {
        showError(
          form.elements.phone,
          "נא למלא מספר טלפון תקין, למשל 050-0000000.",
        );
        ok = false;
      }
      if (!form.elements.consent.checked) {
        showError(
          form.elements.consent,
          "צריך לאשר את מדיניות הפרטיות כדי לשלוח.",
        );
        ok = false;
      }
      if (!ok) {
        form.querySelector("[aria-invalid]").focus();
        return;
      }
      var url =
        "https://wa.me/" +
        waNumber +
        "?text=" +
        encodeURIComponent(buildMessage(form));
      var win = window.open(url, "_blank", "noopener");
      if (!win) window.location.href = url;
      status.textContent =
        'פתחנו וואטסאפ עם ההודעה מוכנה — נשאר רק ללחוץ "שליחה".';
    });
  }

  setupReveal();
  setupContactForm();
})();
