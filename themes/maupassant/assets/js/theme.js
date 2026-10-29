(() => {
    const root = document.documentElement;
    const themeKey = "maupassant-theme-mode";
    const systemPreference = window.matchMedia("(prefers-color-scheme: dark)");
    const controls = document.querySelectorAll(".theme-mode [data-theme-mode]");

    function updateHighlightTheme(theme) {
        const lightTheme = document.getElementById("highlight-light-theme");
        const darkTheme = document.getElementById("highlight-dark-theme");
        if (!lightTheme || !darkTheme) return;
        lightTheme.media = theme === "light" ? "all" : "not all";
        darkTheme.media = theme === "dark" ? "all" : "not all";
    }

    function applyMode(mode, persist) {
        const theme = mode === "system" ? (systemPreference.matches ? "dark" : "light") : mode;
        root.dataset.themeMode = mode;
        root.dataset.theme = theme;
        controls.forEach((control) => {
            control.setAttribute("aria-pressed", String(control.dataset.themeMode === mode));
        });
        updateHighlightTheme(theme);
        if (persist) {
            try {
                localStorage.setItem(themeKey, mode);
            } catch (error) {}
        }
        window.dispatchEvent(new CustomEvent("themechange", { detail: { mode, theme } }));
    }

    controls.forEach((control) => {
        control.addEventListener("click", () => applyMode(control.dataset.themeMode, true));
    });

    const handleSystemChange = () => {
        if (root.dataset.themeMode === "system") applyMode("system", false);
    };
    if (systemPreference.addEventListener) {
        systemPreference.addEventListener("change", handleSystemChange);
    } else {
        systemPreference.addListener(handleSystemChange);
    }

    applyMode(root.dataset.themeMode || "system", false);
})();