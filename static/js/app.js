// /* ============================================================
//    AI FRAUDGUARD - GLOBAL UI CONTROLLER
//    Sidebar, navigation, back button, transitions and toasts
//    ============================================================ */

// (function () {
//     "use strict";

//     /* ============================================================
//        GLOBAL PAGE TRANSITION
//        ============================================================ */

//     const NAV_DELAY = 500;
//     const TRANSITION_TIME = 500;


//     function qs(selector) {
//         return document.querySelector(selector);
//     }


//     /* ============================================================
//        GLOBAL THEME TOGGLE
//        ============================================================ */
//     function applyTheme(theme) {
//         const normalized = theme === "dark" ? "dark" : "light";
//         document.documentElement.dataset.theme = normalized;
//         try { localStorage.setItem("ai-fraudguard-theme", normalized); } catch (_) {}
//         const button = qs("#themeToggle");
//         if (button) {
//             const dark = normalized === "dark";
//             button.innerHTML = dark
//                 ? '<i class="bi bi-sun-fill" aria-hidden="true"></i>'
//                 : '<i class="bi bi-moon-stars-fill" aria-hidden="true"></i>';
//             button.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
//             button.setAttribute("title", dark ? "Switch to light mode" : "Switch to dark mode");
//         }
//     }

//     function initTheme() {
//         let theme = "light";
//         try { theme = localStorage.getItem("ai-fraudguard-theme") || "light"; } catch (_) {}
//         applyTheme(theme);
//         const button = qs("#themeToggle");
//         button?.addEventListener("click", (event) => {
//             event.preventDefault();
//             event.stopPropagation();
//             applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
//         });
//     }

//     /* ============================================================
//        SIDEBAR
//        ============================================================ */

//     function closeSidebar() {
//         const sidebar = qs("#sidebar");
//         const overlay = qs("#overlay");

//         sidebar?.classList.remove("open", "is-collapsed");
//         overlay?.classList.remove("show");

//         document.body.classList.remove(
//             "sidebar-open",
//             "sidebar-collapsed",
//             "menu-open",
//             "no-scroll"
//         );
//     }


//     function openSidebar() {
//         const sidebar = qs("#sidebar");
//         const overlay = qs("#overlay");

//         if (!sidebar) return;

//         sidebar.classList.add("open");
//         sidebar.classList.remove("is-collapsed");

//         overlay?.classList.add("show");

//         document.body.classList.add("sidebar-open");
//         document.body.classList.remove("sidebar-collapsed");
//     }


//     function toggleSidebar(event) {
//         event?.preventDefault();
//         event?.stopPropagation();

//         const sidebar = qs("#sidebar");

//         if (!sidebar) return;

//         if (sidebar.classList.contains("open")) {
//             closeSidebar();
//         } else {
//             openSidebar();
//         }
//     }


//     function forceCloseMobileSidebar() {
//         closeSidebar();
//     }


//     /* ============================================================
//        PAGE TRANSITIONS
//        ============================================================ */

//     function startExit() {
//         document.documentElement.classList.remove(
//             "page-transition-in",
//             "page-transition-in-active"
//         );

//         document.documentElement.classList.add(
//             "page-transition-out"
//         );
//     }


//     function startEnter() {
//         document.documentElement.classList.remove(
//             "page-transition-out"
//         );

//         document.documentElement.classList.add(
//             "page-transition-in"
//         );

//         requestAnimationFrame(() => {
//             requestAnimationFrame(() => {
//                 document.documentElement.classList.add(
//                     "page-transition-in-active"
//                 );
//             });
//         });

//         /*
//          * Remove transition classes after 1 second.
//          * This keeps the page normal after animation.
//          */
//         window.setTimeout(() => {
//             document.documentElement.classList.remove(
//                 "page-transition-in",
//                 "page-transition-in-active"
//             );
//         }, TRANSITION_TIME);
//     }


//     /* ============================================================
//        CHECK INTERNAL LINK
//        ============================================================ */

//     function isInternalLink(link) {
//         if (!link) return false;

//         const href = link.getAttribute("href");

//         if (!href || href === "#") return false;

//         /*
//          * Do not interfere with special links.
//          */
//         if (
//             link.target === "_blank" ||
//             link.hasAttribute("download")
//         ) {
//             return false;
//         }

//         if (
//             href.startsWith("#") ||
//             href.startsWith("mailto:") ||
//             href.startsWith("tel:") ||
//             href.startsWith("javascript:")
//         ) {
//             return false;
//         }

//         try {
//             const url = new URL(
//                 href,
//                 window.location.href
//             );

//             return (
//                 url.origin === window.location.origin
//             );
//         } catch (_) {
//             return false;
//         }
//     }


//     /* ============================================================
//        NAVIGATION
//        ============================================================ */

//     let navigationStarted = false;


//     function navigateTo(href) {
//         if (!href || navigationStarted) return;

//         navigationStarted = true;

//         /*
//          * Close sidebar before navigation.
//          */
//         closeSidebar();

//         /*
//          * Start 1 second exit animation.
//          */
//         startExit();

//         /*
//          * Wait for animation to finish,
//          * then navigate.
//          */
//         window.setTimeout(() => {
//             window.location.href = href;
//         }, NAV_DELAY);
//     }


//     /* ============================================================
//        EXPOSE SIDEBAR FUNCTIONS
//        Existing inline onclick handlers can still use them.
//        ============================================================ */

//     window.openSidebar = openSidebar;
//     window.closeSidebar = closeSidebar;
//     window.toggleSidebar = toggleSidebar;


//     /* ============================================================
//        BACK BUTTON
//        ============================================================ */

//     window.goBackOneStep = function (event) {
//         event?.preventDefault();
//         event?.stopPropagation();

//         closeSidebar();

//         if (navigationStarted) {
//             return false;
//         }

//         navigationStarted = true;

//         /*
//          * Start 1 second transition before going back.
//          */
//         startExit();

//         window.setTimeout(() => {

//             if (window.history.length > 1) {

//                 window.history.back();

//             } else {

//                 const fallback =
//                     qs(".back-dashboard")
//                         ?.getAttribute("data-back-url") ||
//                     "/accounts/dashboard/";

//                 window.location.href = fallback;
//             }

//         }, NAV_DELAY);

//         return false;
//     };


//     /* ============================================================
//        DOM READY
//        ============================================================ */

//     document.addEventListener(
//         "DOMContentLoaded",
//         () => {

//             /*
//              * Never inherit an accidentally open drawer
//              * after refresh.
//              */
//             forceCloseMobileSidebar();
//             initTheme();


//             /* ====================================================
//                HIGHLIGHT CURRENT SIDEBAR DESTINATION
//                ==================================================== */

//             document
//                 .querySelectorAll(".side-nav .nav-link")
//                 .forEach((link) => {

//                     try {

//                         const linkUrl =
//                             new URL(
//                                 link.href,
//                                 window.location.href
//                             );

//                         const current =
//                             window.location.pathname;

//                         if (
//                             linkUrl.pathname === current ||
//                             (
//                                 linkUrl.pathname !== "/" &&
//                                 current.startsWith(
//                                     linkUrl.pathname
//                                 )
//                             )
//                         ) {
//                             link.classList.add("active");
//                         }

//                     } catch (_) {}
//                 });


//             const sidebar = qs("#sidebar");
//             const menuButton = qs(".menu-btn");


//             /* ====================================================
//                MENU BUTTON
//                ==================================================== */

//             menuButton?.addEventListener(
//                 "click",
//                 toggleSidebar
//             );


//             /* ====================================================
//                GLOBAL CLICK HANDLER
//                ==================================================== */

//             document.addEventListener(
//                 "click",
//                 (event) => {

//                     const target = event.target;


//                     /* --------------------------------------------
//                        SIDEBAR CLOSE
//                        -------------------------------------------- */

//                     if (
//                         target.closest(".side-close")
//                     ) {
//                         closeSidebar();
//                         return;
//                     }


//                     /* --------------------------------------------
//                        OVERLAY CLICK
//                        -------------------------------------------- */

//                     if (
//                         target.closest("#overlay")
//                     ) {
//                         closeSidebar();
//                         return;
//                     }


//                     /* --------------------------------------------
//                        BACK BUTTON
//                        -------------------------------------------- */

//                     const backButton =
//                         target.closest(
//                             ".back-dashboard"
//                         );

//                     if (backButton) {

//                         event.preventDefault();
//                         event.stopPropagation();

//                         window.goBackOneStep(event);

//                         return;
//                     }


//                     /* --------------------------------------------
//                        CLOSE SIDEBAR WHEN CLICKING OUTSIDE
//                        -------------------------------------------- */

//                     if (
//                         sidebar?.classList.contains("open") &&
//                         window.innerWidth <= 1000 &&
//                         !sidebar.contains(target) &&
//                         !target.closest(".menu-btn")
//                     ) {
//                         closeSidebar();
//                     }


//                     /* --------------------------------------------
//                        GLOBAL INTERNAL LINK TRANSITION
//                        -------------------------------------------- */

//                     const link =
//                         target.closest("a");


//                     if (!isInternalLink(link)) {
//                         return;
//                     }


//                     /*
//                      * Same-page anchor should work normally.
//                      */
//                     const currentUrl =
//                         new URL(
//                             window.location.href
//                         );

//                     const targetUrl =
//                         new URL(
//                             link.href,
//                             window.location.href
//                         );


//                     if (
//                         currentUrl.pathname ===
//                             targetUrl.pathname &&
//                         currentUrl.search ===
//                             targetUrl.search
//                     ) {
//                         return;
//                     }


//                     /*
//                      * All internal project links
//                      * now get the 1 second transition.
//                      *
//                      * This includes:
//                      * - Sidebar links
//                      * - Header links
//                      * - Dashboard links
//                      * - Cards
//                      * - Buttons using <a>
//                      * - History links
//                      * - Profile links
//                      * - Report links
//                      * - Admin links
//                      */
//                     event.preventDefault();

//                     navigateTo(
//                         link.getAttribute("href")
//                     );

//                 },
//                 true
//             );


//             /* ====================================================
//                ESC KEY
//                ==================================================== */

//             document.addEventListener(
//                 "keydown",
//                 (event) => {

//                     if (event.key === "Escape") {
//                         closeSidebar();
//                     }

//                 }
//             );


//             /* ====================================================
//                FORM TRANSITION
//                ==================================================== */

//             document.addEventListener(
//                 "submit",
//                 (event) => {

//                     const form =
//                         event.target;

//                     if (
//                         !form ||
//                         form.hasAttribute(
//                             "data-no-transition"
//                         )
//                     ) {
//                         return;
//                     }

//                     closeSidebar();

//                     /*
//                      * Start transition when form
//                      * submits to another page.
//                      */
//                     startExit();

//                 },
//                 true
//             );


//             /* ====================================================
//                TOASTS
//                ==================================================== */

//             window.setTimeout(() => {

//                 document
//                     .querySelectorAll(".app-toast")
//                     .forEach((toast) => {

//                         toast.classList.add("hide");

//                         window.setTimeout(() => {
//                             toast.remove();
//                         }, 400);

//                     });

//             }, 4500);


//             /* ====================================================
//                INITIAL PAGE ENTER ANIMATION
//                ==================================================== */

//             startEnter();

//         }
//     );


//     /* ============================================================
//        PAGE SHOW
//        Handles browser back / forward / bfcache.
//        ============================================================ */

//     window.addEventListener(
//         "pageshow",
//         () => {

//             navigationStarted = false;

//             forceCloseMobileSidebar();

//             startEnter();

//         }
//     );


//     /* ============================================================
//        PAGE HIDE
//        Handles leaving page through browser navigation.
//        ============================================================ */

//     window.addEventListener(
//         "pagehide",
//         () => {

//             /*
//              * Keep sidebar closed while leaving page.
//              */
//             closeSidebar();

//         }
//     );


//     /* ============================================================
//        BROWSER BACK / FORWARD
//        ============================================================ */

//     window.addEventListener(
//         "popstate",
//         () => {

//             if (navigationStarted) {
//                 return;
//             }

//             startExit();

//         }
//     );


//     /* ============================================================
//        RESIZE
//        ============================================================ */

//     window.addEventListener(
//         "resize",
//         () => {

//             /*
//              * Sidebar behavior is identical on desktop,
//              * tablet and mobile.
//              *
//              * If it is not explicitly open,
//              * keep it closed.
//              */

//             if (
//                 !qs("#sidebar")?.classList.contains(
//                     "open"
//                 )
//             ) {
//                 closeSidebar();
//             }

//         }
//     );

// })();

// /* AI FraudGuard global password visibility */

// (function () {
//     "use strict";

//     function makePasswordToggle(input) {
//         if (!input || input.dataset.passwordToggleReady === "1") return;
//         input.dataset.passwordToggleReady = "1";

//         const wrapper = input.closest(".password-wrapper") || input.parentElement;
//         if (!wrapper) return;

//         if (wrapper.querySelector(".password-toggle")) return;

//         wrapper.classList.add("password-wrapper");

//         const btn = document.createElement("button");
//         btn.type = "button";
//         btn.className = "password-toggle";
//         btn.setAttribute("aria-label", "Show password");
//         btn.setAttribute("title", "Show password");
//         btn.innerHTML = "&#128065;";

//         Object.assign(btn.style, {
//             position: "absolute",
//             right: "10px",
//             top: "50%",
//             transform: "translateY(-50%)",
//             border: "0",
//             background: "transparent",
//             cursor: "pointer",
//             padding: "6px",
//             lineHeight: "1",
//             fontSize: "17px",
//             opacity: "0.7",
//             zIndex: "3"
//         });

//         if (getComputedStyle(wrapper).position === "static") {
//             wrapper.style.position = "relative";
//         }
//         input.style.paddingRight = Math.max(
//             parseInt(getComputedStyle(input).paddingRight || "12", 10),
//             42
//         ) + "px";

//         btn.addEventListener("click", function () {
//             const showing = input.type === "text";
//             input.type = showing ? "password" : "text";
//             btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
//             btn.setAttribute("title", showing ? "Show password" : "Hide password");
//             btn.innerHTML = showing ? "&#128065;" : "&#128064;";
//         });

//         wrapper.appendChild(btn);
//     }

//     function initPasswordToggles() {
//         document.querySelectorAll('input[type="password"]').forEach(makePasswordToggle);
//     }

//     document.addEventListener("DOMContentLoaded", initPasswordToggles);
//     window.addEventListener("load", initPasswordToggles);

//     const observer = new MutationObserver(initPasswordToggles);
//     observer.observe(document.documentElement, { childList: true, subtree: true });
// })();







/* ============================================================
   AI FRAUDGUARD - GLOBAL UI CONTROLLER
   Sidebar, navigation, theme, transitions, toasts
   ============================================================ */

// (function () {
//     "use strict";

//     const TRANSITION_TIME = 500;
//     const THEME_KEY = "aifg-theme";

//     function qs(selector) {
//         return document.querySelector(selector);
//     }

//     function qsa(selector) {
//         return document.querySelectorAll(selector);
//     }


//     /* ============================================================
//        THEME
//        ============================================================ */

//     function applyTheme(theme) {
//         const normalized = theme === "dark" ? "dark" : "light";

//         document.documentElement.setAttribute(
//             "data-theme",
//             normalized
//         );

//         try {
//             localStorage.setItem(THEME_KEY, normalized);
//         } catch (error) {
//             console.warn("Theme storage unavailable:", error);
//         }

//         const button = qs("#themeToggle");

//         if (!button) {
//             return;
//         }

//         const isDark = normalized === "dark";

//         button.innerHTML = isDark
//             ? '<i class="bi bi-sun-fill" aria-hidden="true"></i>'
//             : '<i class="bi bi-moon-stars-fill" aria-hidden="true"></i>';

//         button.setAttribute(
//             "aria-label",
//             isDark
//                 ? "Switch to light mode"
//                 : "Switch to dark mode"
//         );

//         button.setAttribute(
//             "title",
//             isDark
//                 ? "Switch to light mode"
//                 : "Switch to dark mode"
//         );
//     }


//     function initTheme() {
//         let theme = "light";

//         try {
//             theme =
//                 localStorage.getItem(THEME_KEY) ||
//                 "light";
//         } catch (error) {
//             theme = "light";
//         }

//         applyTheme(theme);

//         const button = qs("#themeToggle");

//         if (!button) {
//             return;
//         }

//         button.addEventListener("click", function (event) {

//             event.preventDefault();
//             event.stopPropagation();

//             const current =
//                 document.documentElement.getAttribute(
//                     "data-theme"
//                 ) || "light";

//             applyTheme(
//                 current === "dark"
//                     ? "light"
//                     : "dark"
//             );
//         });
//     }


//     /* ============================================================
//        SIDEBAR
//        ============================================================ */

//     function getSidebar() {
//         return qs("#sidebar");
//     }

//     function getOverlay() {
//         return qs("#overlay");
//     }


//     function openSidebar(event) {

//         if (event) {
//             event.preventDefault();
//             event.stopPropagation();
//         }

//         const sidebar = getSidebar();
//         const overlay = getOverlay();

//         if (!sidebar) {
//             return;
//         }

//         sidebar.classList.add("open");

//         if (overlay) {
//             overlay.classList.add("show");
//             overlay.setAttribute(
//                 "aria-hidden",
//                 "false"
//             );
//         }

//         document.body.classList.add(
//             "sidebar-open"
//         );

//         const menuButton =
//             qs("#menuToggle") ||
//             qs(".menu-btn");

//         menuButton?.setAttribute(
//             "aria-expanded",
//             "true"
//         );
//     }


//     function closeSidebar(event) {

//         if (event) {
//             event.preventDefault();
//             event.stopPropagation();
//         }

//         const sidebar = getSidebar();
//         const overlay = getOverlay();

//         sidebar?.classList.remove(
//             "open",
//             "is-collapsed"
//         );

//         overlay?.classList.remove("show");

//         overlay?.setAttribute(
//             "aria-hidden",
//             "true"
//         );

//         document.body.classList.remove(
//             "sidebar-open",
//             "sidebar-collapsed",
//             "menu-open",
//             "no-scroll"
//         );

//         const menuButton =
//             qs("#menuToggle") ||
//             qs(".menu-btn");

//         menuButton?.setAttribute(
//             "aria-expanded",
//             "false"
//         );
//     }


//     function toggleSidebar(event) {

//         if (event) {
//             event.preventDefault();
//             event.stopPropagation();
//         }

//         const sidebar = getSidebar();

//         if (!sidebar) {
//             return;
//         }

//         if (
//             sidebar.classList.contains("open")
//         ) {
//             closeSidebar();
//         } else {
//             openSidebar();
//         }
//     }


//     window.openSidebar = openSidebar;
//     window.closeSidebar = closeSidebar;
//     window.toggleSidebar = toggleSidebar;


//     /* ============================================================
//        PAGE TRANSITIONS
//        ============================================================ */

//     function startExit() {

//         document.documentElement.classList.remove(
//             "page-transition-in",
//             "page-transition-in-active"
//         );

//         document.documentElement.classList.add(
//             "page-transition-out"
//         );
//     }


//     function startEnter() {

//         document.documentElement.classList.remove(
//             "page-transition-out"
//         );

//         document.documentElement.classList.add(
//             "page-transition-in"
//         );

//         requestAnimationFrame(function () {

//             requestAnimationFrame(function () {

//                 document.documentElement.classList.add(
//                     "page-transition-in-active"
//                 );

//             });

//         });

//         window.setTimeout(function () {

//             document.documentElement.classList.remove(
//                 "page-transition-in",
//                 "page-transition-in-active"
//             );

//         }, TRANSITION_TIME);
//     }


//     /* ============================================================
//        INTERNAL LINK CHECK
//        ============================================================ */

//     function isInternalLink(link) {

//         if (!link) {
//             return false;
//         }

//         const href =
//             link.getAttribute("href");

//         if (!href || href === "#") {
//             return false;
//         }

//         if (
//             link.target === "_blank" ||
//             link.hasAttribute("download")
//         ) {
//             return false;
//         }

//         if (
//             href.startsWith("#") ||
//             href.startsWith("mailto:") ||
//             href.startsWith("tel:") ||
//             href.startsWith("javascript:")
//         ) {
//             return false;
//         }

//         try {

//             const url = new URL(
//                 href,
//                 window.location.href
//             );

//             return (
//                 url.origin ===
//                 window.location.origin
//             );

//         } catch (error) {

//             return false;

//         }
//     }


//     /* ============================================================
//        NAVIGATION
//        ============================================================ */

//     let navigationStarted = false;


//     function navigateTo(href) {

//         if (
//             !href ||
//             navigationStarted
//         ) {
//             return;
//         }

//         navigationStarted = true;

//         closeSidebar();

//         startExit();

//         window.setTimeout(function () {

//             window.location.href = href;

//         }, TRANSITION_TIME);
//     }


//     /* ============================================================
//        BACK BUTTON
//        ============================================================ */

//     window.goBackOneStep = function (event) {

//         if (event) {
//             event.preventDefault();
//             event.stopPropagation();
//         }

//         closeSidebar();

//         if (navigationStarted) {
//             return false;
//         }

//         navigationStarted = true;

//         startExit();

//         window.setTimeout(function () {

//             if (window.history.length > 1) {

//                 window.history.back();

//             } else {

//                 const fallback =
//                     qs(".back-dashboard")
//                         ?.getAttribute(
//                             "data-back-url"
//                         ) ||
//                     "/accounts/dashboard/";

//                 window.location.href =
//                     fallback;
//             }

//         }, TRANSITION_TIME);

//         return false;
//     };


//     /* ============================================================
//        ACTIVE SIDEBAR LINK
//        ============================================================ */

//     function setActiveNavigation() {

//         const currentPath =
//             window.location.pathname
//                 .replace(/\/+$/, "") || "/";

//         qsa(
//             "#sidebar .nav-link, .side-nav .nav-link"
//         ).forEach(function (link) {

//             link.classList.remove("active");

//             const href =
//                 link.getAttribute("href");

//             if (
//                 !href ||
//                 href === "#" ||
//                 href.startsWith("#")
//             ) {
//                 return;
//             }

//             try {

//                 const linkUrl =
//                     new URL(
//                         href,
//                         window.location.href
//                     );

//                 const linkPath =
//                     linkUrl.pathname
//                         .replace(/\/+$/, "") || "/";

//                 if (
//                     linkPath === currentPath ||
//                     (
//                         linkPath !== "/" &&
//                         currentPath.startsWith(
//                             linkPath + "/"
//                         )
//                     )
//                 ) {
//                     link.classList.add("active");
//                 }

//             } catch (error) {
//                 // Ignore invalid URLs.
//             }

//         });
//     }


//     /* ============================================================
//        PASSWORD TOGGLE
//        ============================================================ */

//     function initPasswordToggles() {

//         qsa(
//             'input[type="password"]'
//         ).forEach(function (input) {

//             if (
//                 input.dataset.passwordToggleReady === "1"
//             ) {
//                 return;
//             }

//             input.dataset.passwordToggleReady = "1";

//             let wrapper =
//                 input.closest(
//                     ".password-wrapper"
//                 );

//             if (!wrapper) {

//                 wrapper =
//                     input.parentElement;

//                 if (!wrapper) {
//                     return;
//                 }

//                 wrapper.classList.add(
//                     "password-wrapper"
//                 );
//             }

//             if (
//                 wrapper.querySelector(
//                     ".password-toggle"
//                 )
//             ) {
//                 return;
//             }

//             wrapper.style.position =
//                 "relative";

//             input.style.paddingRight =
//                 "46px";

//             const button =
//                 document.createElement("button");

//             button.type = "button";
//             button.className =
//                 "password-toggle";

//             button.setAttribute(
//                 "aria-label",
//                 "Show password"
//             );

//             button.setAttribute(
//                 "title",
//                 "Show password"
//             );

//             button.innerHTML =
//                 '<i class="bi bi-eye"></i>';

//             Object.assign(
//                 button.style,
//                 {
//                     position: "absolute",
//                     right: "8px",
//                     top: "50%",
//                     transform:
//                         "translateY(-50%)",
//                     border: "0",
//                     background:
//                         "transparent",
//                     cursor: "pointer",
//                     padding: "6px",
//                     lineHeight: "1",
//                     fontSize: "17px",
//                     opacity: "0.7",
//                     zIndex: "10"
//                 }
//             );

//             button.addEventListener(
//                 "click",
//                 function (event) {

//                     event.preventDefault();
//                     event.stopPropagation();

//                     const isVisible =
//                         input.type === "text";

//                     input.type =
//                         isVisible
//                             ? "password"
//                             : "text";

//                     button.innerHTML =
//                         isVisible
//                             ? '<i class="bi bi-eye"></i>'
//                             : '<i class="bi bi-eye-slash"></i>';

//                     button.setAttribute(
//                         "aria-label",
//                         isVisible
//                             ? "Show password"
//                             : "Hide password"
//                     );

//                     button.setAttribute(
//                         "title",
//                         isVisible
//                             ? "Show password"
//                             : "Hide password"
//                     );
//                 }
//             );

//             wrapper.appendChild(button);
//         });
//     }


//     /* ============================================================
//        TOASTS
//        ============================================================ */

//     function initToasts() {

//         window.setTimeout(function () {

//             qsa(".app-toast")
//                 .forEach(function (toast) {

//                     toast.classList.add("hide");

//                     window.setTimeout(
//                         function () {
//                             toast.remove();
//                         },
//                         400
//                     );

//                 });

//         }, 4500);
//     }


//     /* ============================================================
//        DOM READY
//        ============================================================ */

//     document.addEventListener(
//         "DOMContentLoaded",
//         function () {

//             /*
//              * Theme must initialize first.
//              */
//             initTheme();


//             /*
//              * Sidebar always starts closed.
//              */
//             closeSidebar();


//             /*
//              * Active navigation.
//              */
//             setActiveNavigation();


//             /*
//              * Password eye.
//              */
//             initPasswordToggles();


//             /*
//              * Toasts.
//              */
//             initToasts();


//             /* ====================================================
//                MENU BUTTON
//                ==================================================== */

//             const menuButton =
//                 qs("#menuToggle") ||
//                 qs(".menu-btn");

//             menuButton?.addEventListener(
//                 "click",
//                 toggleSidebar
//             );


//             /* ====================================================
//                CLOSE BUTTON
//                ==================================================== */

//             document.addEventListener(
//                 "click",
//                 function (event) {

//                     const target =
//                         event.target;


//                     /*
//                      * Sidebar close.
//                      */
//                     if (
//                         target.closest(
//                             "#sidebarClose, .side-close"
//                         )
//                     ) {
//                         closeSidebar();
//                         return;
//                     }


//                     /*
//                      * Overlay.
//                      */
//                     if (
//                         target.closest("#overlay")
//                     ) {
//                         closeSidebar();
//                         return;
//                     }


//                     /*
//                      * Back button.
//                      */
//                     const backButton =
//                         target.closest(
//                             ".back-dashboard"
//                         );

//                     if (backButton) {

//                         event.preventDefault();
//                         event.stopPropagation();

//                         window.goBackOneStep(
//                             event
//                         );

//                         return;
//                     }


//                     /*
//                      * Theme button.
//                      *
//                      * Don't let global navigation
//                      * handler touch it.
//                      */
//                     if (
//                         target.closest(
//                             "#themeToggle"
//                         )
//                     ) {
//                         return;
//                     }


//                     /*
//                      * Mobile outside click.
//                      */
//                     const sidebar =
//                         getSidebar();

//                     if (
//                         sidebar &&
//                         sidebar.classList.contains(
//                             "open"
//                         ) &&
//                         window.innerWidth <= 1000 &&
//                         !sidebar.contains(target) &&
//                         !target.closest(
//                             "#menuToggle, .menu-btn"
//                         )
//                     ) {

//                         closeSidebar();

//                         return;
//                     }


//                     /*
//                      * Internal navigation.
//                      */
//                     const link =
//                         target.closest("a");

//                     if (
//                         !isInternalLink(link)
//                     ) {
//                         return;
//                     }


//                     /*
//                      * Sidebar links should navigate.
//                      */
//                     if (
//                         link.closest(
//                             "#sidebar, .side-nav"
//                         )
//                     ) {

//                         event.preventDefault();
//                         event.stopPropagation();

//                         navigateTo(
//                             link.getAttribute(
//                                 "href"
//                             )
//                         );

//                         return;
//                     }


//                     /*
//                      * All other internal links.
//                      */
//                     const currentUrl =
//                         new URL(
//                             window.location.href
//                         );

//                     const targetUrl =
//                         new URL(
//                             link.href,
//                             window.location.href
//                         );


//                     /*
//                      * Same-page anchor.
//                      */
//                     if (
//                         currentUrl.pathname ===
//                             targetUrl.pathname &&
//                         currentUrl.search ===
//                             targetUrl.search &&
//                         currentUrl.hash !==
//                             targetUrl.hash
//                     ) {
//                         return;
//                     }


//                     /*
//                      * Same exact URL.
//                      */
//                     if (
//                         currentUrl.href ===
//                         targetUrl.href
//                     ) {
//                         return;
//                     }


//                     event.preventDefault();

//                     navigateTo(
//                         link.getAttribute(
//                             "href"
//                         )
//                     );

//                 },
//                 true
//             );


//             /* ====================================================
//                ESC
//                ==================================================== */

//             document.addEventListener(
//                 "keydown",
//                 function (event) {

//                     if (
//                         event.key === "Escape"
//                     ) {
//                         closeSidebar();
//                     }

//                 }
//             );


//             /* ====================================================
//                FORMS
//                ==================================================== */

//   /* ============================================================
//    FORM SUBMISSION
//    OTP / LOGIN FORMS MUST NOT USE PAGE EXIT TRANSITION
//    ============================================================ */

// document.addEventListener(
//     "submit",
//     function (event) {

//         const form = event.target;

//         if (!form) {
//             return;
//         }

//         /*
//          * Never animate/hide authentication forms.
//          * This prevents blank screen on:
//          * - Send OTP
//          * - Verify OTP
//          * - Login
//          * - Register
//          * - Password reset
//          */

//         const isAuthForm =
//             form.matches(
//                 "#loginForm, #otpForm, #verifyOtpForm, #registerForm, #passwordResetForm"
//             ) ||
//             form.closest(
//                 ".login-card, .auth-card, .authentication-page, .auth-container"
//             );

//         if (isAuthForm) {
//             closeSidebar();
//             return;
//         }

//         /*
//          * Explicitly disabled forms.
//          */
//         if (
//             form.hasAttribute(
//                 "data-no-transition"
//             )
//         ) {
//             return;
//         }

//         /*
//          * Normal application forms.
//          */
//         closeSidebar();

//         /*
//          * Do NOT hide the document for AJAX/fetch forms.
//          */
//         if (
//             form.dataset.ajax === "true" ||
//             form.dataset.noPageTransition === "true"
//         ) {
//             return;
//         }

//         startExit();

//     },
//     true
// );


//             /* ====================================================
//                INITIAL PAGE ENTER
//                ==================================================== */

//             startEnter();


//             /* ====================================================
//                DYNAMIC PASSWORD FIELDS
//                ==================================================== */

//             const observer =
//                 new MutationObserver(
//                     function () {
//                         initPasswordToggles();
//                     }
//                 );

//             observer.observe(
//                 document.body,
//                 {
//                     childList: true,
//                     subtree: true
//                 }
//             );

//         }
//     );


//     /* ============================================================
//        PAGE SHOW
//        ============================================================ */

//     window.addEventListener(
//         "pageshow",
//         function () {

//             navigationStarted = false;

//             closeSidebar();

//             initTheme();

//             setActiveNavigation();

//             startEnter();

//         }
//     );


//     /* ============================================================
//        PAGE HIDE
//        ============================================================ */

//     window.addEventListener(
//         "pagehide",
//         function () {

//             closeSidebar();

//         }
//     );


//     /* ============================================================
//        RESIZE
//        ============================================================ */

//     window.addEventListener(
//         "resize",
//         function () {

//             const sidebar =
//                 getSidebar();

//             if (!sidebar) {
//                 return;
//             }

//             /*
//              * Keep the sidebar state stable.
//              * Do not randomly close it during
//              * normal resize events.
//              */

//             if (
//                 window.innerWidth > 1000 &&
//                 sidebar.classList.contains(
//                     "open"
//                 )
//             ) {
//                 const overlay =
//                     getOverlay();

//                 overlay?.classList.add(
//                     "show"
//                 );
//             }

//         }
//     );

// })();








/* ============================================================
   AI FRAUDGUARD - GLOBAL UI CONTROLLER
   Sidebar, navigation, theme, transitions, toasts
   ============================================================ */

(function () {
    "use strict";

    const TRANSITION_TIME = 500;
    const THEME_KEY = "aifg-theme";

    function qs(selector) {
        return document.querySelector(selector);
    }

    function qsa(selector) {
        return document.querySelectorAll(selector);
    }


    /* ============================================================
       THEME
       ============================================================ */

    function applyTheme(theme) {
        const normalized =
            theme === "dark" ? "dark" : "light";

        document.documentElement.setAttribute(
            "data-theme",
            normalized
        );

        try {
            localStorage.setItem(
                THEME_KEY,
                normalized
            );
        } catch (error) {
            console.warn(
                "Theme storage unavailable:",
                error
            );
        }

        const buttons = qsa("#themeToggle");
        const isDark = normalized === "dark";

        buttons.forEach(function (button) {
            button.innerHTML = isDark
                ? '<i class="bi bi-sun-fill" aria-hidden="true"></i>'
                : '<i class="bi bi-moon-stars-fill" aria-hidden="true"></i>';

            button.setAttribute(
                "aria-label",
                isDark
                    ? "Switch to light mode"
                    : "Switch to dark mode"
            );

            button.setAttribute(
                "title",
                isDark
                    ? "Light Mode"
                    : "Dark Mode"
            );
        });
    }


    function initTheme() {
        let theme = "light";

        try {
            theme =
                localStorage.getItem(
                    THEME_KEY
                ) || "light";
        } catch (error) {
            theme = "light";
        }

        /*
         * Apply saved theme immediately.
         */
        applyTheme(theme);

        const buttons = qsa("#themeToggle");

        buttons.forEach(function (button) {
            button.onclick = function (event) {
                event.preventDefault();
                event.stopPropagation();

                const current =
                    document.documentElement.getAttribute(
                        "data-theme"
                    ) || "light";

                const nextTheme =
                    current === "dark"
                        ? "light"
                        : "dark";

                applyTheme(nextTheme);
            };
        });
    }


    /* ============================================================
       SIDEBAR
       ============================================================ */

    function getSidebar() {
        return qs("#sidebar");
    }


    function getOverlay() {
        return qs("#overlay");
    }


    function openSidebar(event) {

        if (event) {
            event.preventDefault();
            event.stopPropagation();
        }

        const sidebar = getSidebar();
        const overlay = getOverlay();

        if (!sidebar) {
            return;
        }

        sidebar.classList.add("open");

        if (overlay) {
            overlay.classList.add("show");

            overlay.setAttribute(
                "aria-hidden",
                "false"
            );
        }

        document.body.classList.add(
            "sidebar-open"
        );

        const menuButton =
            qs("#menuToggle") ||
            qs(".menu-btn");

        menuButton?.setAttribute(
            "aria-expanded",
            "true"
        );
    }


    function closeSidebar(event) {

        if (event) {
            event.preventDefault();
            event.stopPropagation();
        }

        const sidebar = getSidebar();
        const overlay = getOverlay();

        sidebar?.classList.remove(
            "open",
            "is-collapsed"
        );

        overlay?.classList.remove(
            "show"
        );

        overlay?.setAttribute(
            "aria-hidden",
            "true"
        );

        document.body.classList.remove(
            "sidebar-open",
            "sidebar-collapsed",
            "menu-open",
            "no-scroll"
        );

        const menuButton =
            qs("#menuToggle") ||
            qs(".menu-btn");

        menuButton?.setAttribute(
            "aria-expanded",
            "false"
        );
    }


    function toggleSidebar(event) {

        if (event) {
            event.preventDefault();
            event.stopPropagation();
        }

        const sidebar = getSidebar();

        if (!sidebar) {
            return;
        }

        if (
            sidebar.classList.contains(
                "open"
            )
        ) {
            closeSidebar();
        } else {
            openSidebar();
        }
    }


    window.openSidebar = openSidebar;
    window.closeSidebar = closeSidebar;
    window.toggleSidebar = toggleSidebar;


    /* ============================================================
       PAGE TRANSITIONS
       ============================================================ */

    function startExit() {

        document.documentElement.classList.remove(
            "page-transition-in",
            "page-transition-in-active"
        );

        document.documentElement.classList.add(
            "page-transition-out"
        );
    }


    function startEnter() {

        document.documentElement.classList.remove(
            "page-transition-out"
        );

        document.documentElement.classList.add(
            "page-transition-in"
        );

        requestAnimationFrame(function () {

            requestAnimationFrame(function () {

                document.documentElement.classList.add(
                    "page-transition-in-active"
                );

            });

        });

        window.setTimeout(function () {

            document.documentElement.classList.remove(
                "page-transition-in",
                "page-transition-in-active"
            );

        }, TRANSITION_TIME);
    }


    /* ============================================================
       INTERNAL LINK CHECK
       ============================================================ */

    function isInternalLink(link) {

        if (!link) {
            return false;
        }

        const href =
            link.getAttribute("href");

        if (!href || href === "#") {
            return false;
        }

        if (
            link.target === "_blank" ||
            link.hasAttribute("download")
        ) {
            return false;
        }

        if (
            href.startsWith("#") ||
            href.startsWith("mailto:") ||
            href.startsWith("tel:") ||
            href.startsWith("javascript:")
        ) {
            return false;
        }

        try {

            const url = new URL(
                href,
                window.location.href
            );

            return (
                url.origin ===
                window.location.origin
            );

        } catch (error) {

            return false;

        }
    }


    /* ============================================================
       NAVIGATION
       ============================================================ */

    let navigationStarted = false;


    function navigateTo(href) {

        if (
            !href ||
            navigationStarted
        ) {
            return;
        }

        navigationStarted = true;

        closeSidebar();

        startExit();

        window.setTimeout(function () {

            window.location.href =
                href;

        }, TRANSITION_TIME);
    }


    /* ============================================================
       BACK BUTTON
       ============================================================ */

    window.goBackOneStep = function (event) {

        if (event) {
            event.preventDefault();
            event.stopPropagation();
        }

        closeSidebar();

        if (navigationStarted) {
            return false;
        }

        navigationStarted = true;

        startExit();

        window.setTimeout(function () {

            if (
                window.history.length > 1
            ) {

                window.history.back();

            } else {

                const fallback =
                    qs(".back-dashboard")
                        ?.getAttribute(
                            "data-back-url"
                        ) ||
                    "/accounts/dashboard/";

                window.location.href =
                    fallback;
            }

        }, TRANSITION_TIME);

        return false;
    };


    /* ============================================================
       ACTIVE SIDEBAR LINK
       ============================================================ */

    function setActiveNavigation() {

        const currentPath =
            window.location.pathname
                .replace(/\/+$/, "") ||
            "/";

        qsa(
            "#sidebar .nav-link, .side-nav .nav-link"
        ).forEach(function (link) {

            link.classList.remove(
                "active"
            );

            const href =
                link.getAttribute("href");

            if (
                !href ||
                href === "#" ||
                href.startsWith("#")
            ) {
                return;
            }

            try {

                const linkUrl =
                    new URL(
                        href,
                        window.location.href
                    );

                const linkPath =
                    linkUrl.pathname
                        .replace(
                            /\/+$/,
                            ""
                        ) || "/";

                if (
                    linkPath ===
                    currentPath ||
                    (
                        linkPath !== "/" &&
                        currentPath.startsWith(
                            linkPath + "/"
                        )
                    )
                ) {

                    link.classList.add(
                        "active"
                    );
                }

            } catch (error) {
                // Ignore invalid URLs.
            }

        });
    }


    /* ============================================================
       PASSWORD TOGGLE
       ============================================================ */

    function initPasswordToggles() {

        qsa(
            'input[type="password"]'
        ).forEach(function (input) {

            if (
                input.dataset.passwordToggleReady ===
                "1"
            ) {
                return;
            }

            input.dataset.passwordToggleReady =
                "1";

            let wrapper =
                input.closest(
                    ".password-wrapper"
                );

            if (!wrapper) {

                wrapper =
                    input.parentElement;

                if (!wrapper) {
                    return;
                }

                wrapper.classList.add(
                    "password-wrapper"
                );
            }

            if (
                wrapper.querySelector(
                    ".password-toggle"
                )
            ) {
                return;
            }

            wrapper.style.position =
                "relative";

            input.style.paddingRight =
                "46px";

            const button =
                document.createElement(
                    "button"
                );

            button.type = "button";

            button.className =
                "password-toggle";

            button.setAttribute(
                "aria-label",
                "Show password"
            );

            button.setAttribute(
                "title",
                "Show password"
            );

            button.innerHTML =
                '<i class="bi bi-eye"></i>';

            Object.assign(
                button.style,
                {
                    position: "absolute",
                    right: "8px",
                    top: "50%",
                    transform:
                        "translateY(-50%)",
                    border: "0",
                    background:
                        "transparent",
                    cursor: "pointer",
                    padding: "6px",
                    lineHeight: "1",
                    fontSize: "17px",
                    opacity: "0.7",
                    zIndex: "10"
                }
            );

            button.addEventListener(
                "click",
                function (event) {

                    event.preventDefault();
                    event.stopPropagation();

                    const isVisible =
                        input.type ===
                        "text";

                    input.type =
                        isVisible
                            ? "password"
                            : "text";

                    button.innerHTML =
                        isVisible
                            ? '<i class="bi bi-eye"></i>'
                            : '<i class="bi bi-eye-slash"></i>';

                    button.setAttribute(
                        "aria-label",
                        isVisible
                            ? "Show password"
                            : "Hide password"
                    );

                    button.setAttribute(
                        "title",
                        isVisible
                            ? "Show password"
                            : "Hide password"
                    );
                }
            );

            wrapper.appendChild(
                button
            );

        });
    }


    /* ============================================================
       TOASTS
       ============================================================ */

    function initToasts() {

        window.setTimeout(
            function () {

                qsa(".app-toast")
                    .forEach(
                        function (toast) {

                            toast.classList.add(
                                "hide"
                            );

                            window.setTimeout(
                                function () {
                                    toast.remove();
                                },
                                400
                            );

                        }
                    );

            },
            4500
        );
    }


    /* ============================================================
       DOM READY
       ============================================================ */

    document.addEventListener(
        "DOMContentLoaded",
        function () {

            /*
             * Theme first.
             */
            initTheme();


            /*
             * Sidebar closed initially.
             */
            closeSidebar();


            /*
             * Active navigation.
             */
            setActiveNavigation();


            /*
             * Password eye.
             */
            initPasswordToggles();


            /*
             * Toasts.
             */
            initToasts();


            /* ====================================================
               MENU BUTTON
               ==================================================== */

            const menuButton =
                qs("#menuToggle") ||
                qs(".menu-btn");

            menuButton?.addEventListener(
                "click",
                toggleSidebar
            );


            /* ====================================================
               GLOBAL CLICK HANDLER
               ==================================================== */

            document.addEventListener(
                "click",
                function (event) {

                    const target =
                        event.target;


                    /*
                     * Sidebar close.
                     */
                    if (
                        target.closest(
                            "#sidebarClose, .side-close"
                        )
                    ) {

                        closeSidebar();

                        return;
                    }


                    /*
                     * Overlay.
                     */
                    if (
                        target.closest(
                            "#overlay"
                        )
                    ) {

                        closeSidebar();

                        return;
                    }


                    /*
                     * Back button.
                     */
                    const backButton =
                        target.closest(
                            ".back-dashboard"
                        );

                    if (backButton) {

                        event.preventDefault();
                        event.stopPropagation();

                        window.goBackOneStep(
                            event
                        );

                        return;
                    }


                    /*
                     * Theme button.
                     *
                     * Do NOT allow navigation
                     * handler to touch it.
                     */
                    if (
                        target.closest(
                            "#themeToggle"
                        )
                    ) {
                        return;
                    }


                    /*
                     * Mobile outside click.
                     */
                    const sidebar =
                        getSidebar();

                    if (
                        sidebar &&
                        sidebar.classList.contains(
                            "open"
                        ) &&
                        window.innerWidth <= 1000 &&
                        !sidebar.contains(
                            target
                        ) &&
                        !target.closest(
                            "#menuToggle, .menu-btn"
                        )
                    ) {

                        closeSidebar();

                        return;
                    }


                    /*
                     * Internal navigation.
                     */
                    
const link = target.closest("a");

// Download buttons must not trigger page navigation.
if (
    link &&
    (
        link.matches("a[data-file-download]") ||
        link.matches("[data-file-download] a")
    )
) {
    return;
}

if (!isInternalLink(link)) {
    return;
}



                    /*
                     * Sidebar links.
                     */
                    if (
                        link.closest(
                            "#sidebar, .side-nav"
                        )
                    ) {

                        event.preventDefault();
                        event.stopPropagation();

                        navigateTo(
                            link.getAttribute(
                                "href"
                            )
                        );

                        return;
                    }


                    const currentUrl =
                        new URL(
                            window.location.href
                        );

                    const targetUrl =
                        new URL(
                            link.href,
                            window.location.href
                        );


                    /*
                     * Same-page anchor.
                     */
                    if (
                        currentUrl.pathname ===
                            targetUrl.pathname &&
                        currentUrl.search ===
                            targetUrl.search &&
                        currentUrl.hash !==
                            targetUrl.hash
                    ) {
                        return;
                    }


                    /*
                     * Same exact URL.
                     */
                    if (
                        currentUrl.href ===
                        targetUrl.href
                    ) {
                        return;
                    }


                    event.preventDefault();

                    navigateTo(
                        link.getAttribute(
                            "href"
                        )
                    );

                },
                true
            );


            /* ====================================================
               ESC
               ==================================================== */

            document.addEventListener(
                "keydown",
                function (event) {

                    if (
                        event.key ===
                        "Escape"
                    ) {

                        closeSidebar();

                    }

                }
            );


            /* ====================================================
               FORM SUBMISSION
               OTP / LOGIN FORMS MUST NOT USE PAGE EXIT
               ==================================================== */

            document.addEventListener(
                "submit",
                function (event) {

                    const form =
                        event.target;

                    if (!form) {
                        return;
                    }


                    /*
                     * Authentication forms should
                     * NEVER trigger page-transition-out.
                     *
                     * This prevents blank page on:
                     *
                     * - Send OTP
                     * - Verify OTP
                     * - Login
                     * - Register
                     * - Password reset
                     */
                    const isAuthForm =
                        form.matches(
                            "#loginForm, #otpForm, #verifyOtpForm, #registerForm, #passwordResetForm"
                        ) ||
                        form.closest(
                            ".login-card, .auth-card, .authentication-page, .auth-container"
                        );

                    if (isAuthForm) {

                        closeSidebar();

                        return;
                    }


                    /*
                     * Explicitly disabled forms.
                     */
                    if (
                        form.hasAttribute(
                            "data-no-transition"
                        )
                    ) {
                        return;
                    }


                    /*
                     * Normal application forms.
                     */
                    closeSidebar();


                    /*
                     * AJAX / fetch forms should
                     * not hide the document.
                     */
                    if (
                        form.dataset.ajax ===
                            "true" ||
                        form.dataset.noPageTransition ===
                            "true"
                    ) {
                        return;
                    }


                    startExit();

                },
                true
            );


            /* ====================================================
               INITIAL PAGE ENTER
               ==================================================== */

            startEnter();


            /* ====================================================
               DYNAMIC PASSWORD FIELDS
               ==================================================== */

            const observer =
                new MutationObserver(
                    function () {

                        initPasswordToggles();

                    }
                );

            observer.observe(
                document.body,
                {
                    childList: true,
                    subtree: true
                }
            );

        }
    );


    /* ============================================================
       PAGE SHOW
       ============================================================ */

    window.addEventListener(
        "pageshow",
        function () {

            navigationStarted = false;

            closeSidebar();

            /*
             * Re-apply saved theme.
             */
            initTheme();

            setActiveNavigation();

            startEnter();

        }
    );


    /* ============================================================
       PAGE HIDE
       ============================================================ */

    window.addEventListener(
        "pagehide",
        function () {

            closeSidebar();

        }
    );


    /* ============================================================
       RESIZE
       ============================================================ */

    window.addEventListener(
        "resize",
        function () {

            const sidebar =
                getSidebar();

            if (!sidebar) {
                return;
            }

            /*
             * Keep sidebar state stable.
             */
            if (
                window.innerWidth > 1000 &&
                sidebar.classList.contains(
                    "open"
                )
            ) {

                const overlay =
                    getOverlay();

                overlay?.classList.add(
                    "show"
                );
            }

        }
    );

})();






(function () {
    "use strict";

    function triggerBlobDownload(blob, filename) {
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        anchor.href = url;
        anchor.download = filename || "AI_FraudGuard_Report";
        anchor.style.display = "none";
        document.body.appendChild(anchor);
        anchor.click();
        anchor.remove();
        window.setTimeout(function () {
            URL.revokeObjectURL(url);
        }, 1000);
    }

    function filenameFromDisposition(value) {
        if (!value) return "AI_FraudGuard_Report";
        const utf8 = value.match(/filename\*=UTF-8''([^;]+)/i);
        if (utf8 && utf8[1]) {
            try { return decodeURIComponent(utf8[1]); } catch (_) {}
        }
        const plain = value.match(/filename="?([^";]+)"?/i);
        return plain && plain[1] ? plain[1].trim() : "AI_FraudGuard_Report";
    }

    document.addEventListener("click", function (event) {
        const link = event.target.closest("a[data-file-download]");
        if (!link) return;

        const href = link.getAttribute("href");
        if (!href || link.dataset.downloading === "1") return;

        event.preventDefault();
        event.stopPropagation();
        link.dataset.downloading = "1";
        link.classList.add("is-downloading");

        const original = link.innerHTML;
        link.setAttribute("aria-busy", "true");
        link.innerHTML = '<i class="bi bi-arrow-repeat spin"></i> Preparing...';

        fetch(href, {
            method: "GET",
            credentials: "same-origin",
            headers: { "X-Requested-With": "XMLHttpRequest" }
        })
        .then(function (response) {
            if (!response.ok) {
                throw new Error("Download request failed");
            }
            const disposition = response.headers.get("Content-Disposition");
            return response.blob().then(function (blob) {
                return {
                    blob: blob,
                    filename: filenameFromDisposition(disposition)
                };
            });
        })
        .then(function (result) {
            triggerBlobDownload(result.blob, result.filename);
        })
        .catch(function () {
            /* Fallback: navigate only if the fetch cannot complete. */
            window.location.href = href;
        })
        .finally(function () {
            link.dataset.downloading = "0";
            link.removeAttribute("aria-busy");
            link.classList.remove("is-downloading");
            link.innerHTML = original;
        });
    });
})();
