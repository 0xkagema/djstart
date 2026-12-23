/*!
 * DukaZetu POS — HTMX navigation, active sidebar sync, toast & modal helpers.
 * Uses Bootstrap 5 + HTMX only (no extra frontend frameworks).
 */
(function () {
  "use strict";

  var TOAST_BG = {
    success: "text-bg-success",
    error: "text-bg-danger",
    danger: "text-bg-danger",
    warning: "text-bg-warning",
    info: "text-bg-info",
    primary: "text-bg-primary",
  };

  var TOAST_ICON = {
    success: "bi-check-circle-fill",
    error: "bi-exclamation-triangle-fill",
    danger: "bi-exclamation-triangle-fill",
    warning: "bi-exclamation-circle-fill",
    info: "bi-info-circle-fill",
    primary: "bi-bell-fill",
  };

  function showToast(message, level) {
    var container = document.getElementById("dz-toast-container");
    if (!container || !message) return;

    var key = (level || "info").toLowerCase();
    var bgClass = TOAST_BG[key] || TOAST_BG.info;
    var iconClass = TOAST_ICON[key] || TOAST_ICON.info;

    var toastEl = document.createElement("div");
    toastEl.className = "toast align-items-center " + bgClass + " border-0 mb-2";
    toastEl.setAttribute("role", "status");
    toastEl.setAttribute("aria-live", "polite");
    toastEl.setAttribute("aria-atomic", "true");

    var inner = document.createElement("div");
    inner.className = "d-flex";

    var body = document.createElement("div");
    body.className = "toast-body d-flex align-items-center gap-2";
    var icon = document.createElement("i");
    icon.className = "bi " + iconClass + " flex-shrink-0";
    var text = document.createElement("span");
    text.textContent = message;
    body.appendChild(icon);
    body.appendChild(text);

    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn-close btn-close-white me-2 m-auto";
    closeBtn.setAttribute("data-bs-dismiss", "toast");
    closeBtn.setAttribute("aria-label", "Close");

    inner.appendChild(body);
    inner.appendChild(closeBtn);
    toastEl.appendChild(inner);
    container.appendChild(toastEl);

    if (window.bootstrap && window.bootstrap.Toast) {
      var instance = new window.bootstrap.Toast(toastEl, { delay: 4500 });
      toastEl.addEventListener("hidden.bs.toast", function () {
        toastEl.remove();
      });
      instance.show();
    } else {
      setTimeout(function () {
        toastEl.remove();
      }, 4500);
    }
  }

  window.DukaZetu = window.DukaZetu || {};
  window.DukaZetu.showToast = showToast;

  /**
   * Synchronize AdminLTE sidebar active link and open parent treeviews
   * with the current browser pathname after HTMX navigation or history restore.
   */
  function syncSidebarActive(pathname) {
    var nav = document.getElementById("navigation");
    if (!nav) return;

    var current = (pathname || window.location.pathname).replace(/\/+$/, "") || "/";
    var links = nav.querySelectorAll("a.nav-link[href]");
    var bestMatch = null;
    var bestLen = -1;

    links.forEach(function (link) {
      link.classList.remove("active");
      var rawHref = link.getAttribute("href");
      if (!rawHref || rawHref === "#" || /^https?:\/\//i.test(rawHref)) return;

      var linkPath;
      try {
        linkPath = new URL(rawHref, window.location.origin).pathname.replace(/\/+$/, "") || "/";
      } catch (e) {
        return;
      }

      var isMatch = false;
      if (linkPath === "/") {
        isMatch = current === "/";
      } else {
        isMatch = current === linkPath || current.indexOf(linkPath + "/") === 0;
      }

      if (isMatch && linkPath.length > bestLen) {
        bestLen = linkPath.length;
        bestMatch = link;
      }
    });

    if (bestMatch) {
      bestMatch.classList.add("active");
      var item = bestMatch.closest("li.nav-item");
      while (item && nav.contains(item)) {
        var parentTree = item.parentElement && item.parentElement.closest("li.nav-item");
        if (parentTree && nav.contains(parentTree)) {
          parentTree.classList.add("menu-open");
          var parentLink = parentTree.querySelector(":scope > a.nav-link");
          if (parentLink) parentLink.classList.add("active");
        }
        item = parentTree;
      }
    }
  }

  function closeSharedModal() {
    var modalEl = document.getElementById("dz-modal");
    if (modalEl && window.bootstrap && window.bootstrap.Modal) {
      var instance = window.bootstrap.Modal.getInstance(modalEl);
      if (instance) instance.hide();
    }
  }

  function handleHtmxEvents() {
    document.body.addEventListener("showToast", function (event) {
      var detail = event.detail || {};
      showToast(detail.message || "", detail.level || "info");
    });

    document.body.addEventListener("closeModal", function () {
      closeSharedModal();
    });

    document.body.addEventListener("htmx:afterSwap", function (event) {
      var target = event.detail && event.detail.target;
      if (target && target.id === "main-content") {
        syncSidebarActive(window.location.pathname);
        window.scrollTo({ top: 0, behavior: "instant" });
      }
      if (target && target.id === "dz-modal-dialog") {
        var modalEl = document.getElementById("dz-modal");
        if (modalEl && window.bootstrap && window.bootstrap.Modal) {
          window.bootstrap.Modal.getOrCreateInstance(modalEl).show();
        }
      }
    });

    document.body.addEventListener("htmx:historyRestore", function () {
      syncSidebarActive(window.location.pathname);
    });

    document.body.addEventListener("htmx:responseError", function (event) {
      var xhr = event.detail && event.detail.xhr;
      var status = xhr ? xhr.status : 0;
      if (status === 401 || status === 403) {
        showToast("You do not have permission to perform this action.", "danger");
      } else if (status === 404) {
        showToast("The requested resource was not found.", "warning");
      } else if (status >= 500) {
        showToast("A server error occurred. Please try again.", "danger");
      } else if (status > 0) {
        showToast("Request failed (HTTP " + status + ").", "danger");
      }
    });

    document.body.addEventListener("htmx:sendError", function () {
      showToast("Network error. Please check your connection and try again.", "danger");
    });

    // Clear modal content when closed so stale forms never flash
    document.addEventListener("hidden.bs.modal", function (event) {
      if (event.target && event.target.id === "dz-modal") {
        var dialog = document.getElementById("dz-modal-dialog");
        if (dialog) dialog.innerHTML = "";
      }
    });

    // Confirm dialog trigger for HTMX actions using data-confirm
    document.body.addEventListener("htmx:confirm", function (event) {
      var question = event.detail && event.detail.question;
      if (!question) return;
      var modalEl = document.getElementById("dz-confirm-modal");
      if (!modalEl || !window.bootstrap || !window.bootstrap.Modal) return;

      event.preventDefault();
      var bodyEl = modalEl.querySelector("[data-dz-confirm-message]");
      var okBtn = modalEl.querySelector("[data-dz-confirm-ok]");
      if (bodyEl) bodyEl.textContent = question;

      var modal = window.bootstrap.Modal.getOrCreateInstance(modalEl);
      var newOk = okBtn.cloneNode(true);
      okBtn.parentNode.replaceChild(newOk, okBtn);
      newOk.addEventListener("click", function () {
        modal.hide();
        event.detail.issueRequest(true);
      });
      modal.show();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    syncSidebarActive(window.location.pathname);
    handleHtmxEvents();
  });
})();
