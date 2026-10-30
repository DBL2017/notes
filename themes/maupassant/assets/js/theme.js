(() => {
    const root = document.documentElement;
    const themeKey = "maupassant-theme-mode";
    const toggle = document.querySelector(".theme-mode-toggle");

    function updateHighlightTheme(theme) {
        const lightTheme = document.getElementById("highlight-light-theme");
        const darkTheme = document.getElementById("highlight-dark-theme");
        if (!lightTheme || !darkTheme) return;
        lightTheme.media = theme === "light" ? "all" : "not all";
        darkTheme.media = theme === "dark" ? "all" : "not all";
    }

    function applyMode(mode, persist) {
        const theme = mode === "dark" ? "dark" : "light";
        root.dataset.themeMode = theme;
        root.dataset.theme = theme;
        if (toggle) {
            const nextModeLabel = theme === "dark" ? "切换到浅色模式" : "切换到暗色模式";
            toggle.dataset.mode = theme;
            toggle.setAttribute("aria-label", nextModeLabel);
            toggle.title = nextModeLabel;
        }
        updateHighlightTheme(theme);
        if (persist) {
            try {
                localStorage.setItem(themeKey, theme);
            } catch (error) {}
        }
        window.dispatchEvent(new CustomEvent("themechange", { detail: { mode, theme } }));
    }

    if (toggle) {
        toggle.addEventListener("click", () => {
            applyMode(root.dataset.theme === "dark" ? "light" : "dark", true);
        });
    }

    applyMode(root.dataset.themeMode || "light", false);
})();