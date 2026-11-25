(() => {
    const dialog = document.getElementById("search-dialog");
    const input = document.getElementById("search-dialog-input");
    const closeButton = dialog?.querySelector(".search-dialog__close");
    const suggestions = document.getElementById("search-dialog-suggestions");
    const suggestionStatus = dialog?.querySelector(
        ".search-dialog__suggestion-status",
    );
    const sidebarInput = document.querySelector('#form-search input[name="q"]');
    const shortcutButton = document.querySelector(".search-shortcut-button");

    if (
        !(dialog instanceof HTMLDialogElement) ||
        !(input instanceof HTMLInputElement) ||
        !(closeButton instanceof HTMLButtonElement) ||
        !(suggestions instanceof HTMLUListElement) ||
        !(suggestionStatus instanceof HTMLElement)
    ) {
        return;
    }

    let returnFocusElement = null;
    let ignoreSidebarFocus = false;
    let articles = null;
    let articlesRequest = null;
    let relatedArticles = null;
    let relatedArticlesRequest = null;
    let suggestionUpdate = 0;
    const maxSuggestions = 6;

    function setSuggestionStatus(message) {
        suggestionStatus.textContent = message;
        suggestionStatus.hidden = !message;
    }

    async function loadArticles() {
        if (articles) return articles;
        if (!articlesRequest) {
            articlesRequest = fetch(dialog.dataset.indexUrl)
                .then((response) => {
                    if (!response.ok)
                        throw new Error(
                            `Search index request failed: ${response.status}`,
                        );
                    return response.text();
                })
                .then((xmlText) => {
                    const xml = new DOMParser().parseFromString(
                        xmlText,
                        "application/xml",
                    );
                    if (xml.querySelector("parsererror"))
                        throw new Error("Search index is not valid XML");

                    articles = Array.from(xml.querySelectorAll("item"))
                        .map((item) => {
                            const title =
                                item
                                    .querySelector("title")
                                    ?.textContent?.trim() || "";
                            const href =
                                item
                                    .querySelector("link")
                                    ?.textContent?.trim() || "";
                            const date = Date.parse(
                                item.querySelector("pubDate")?.textContent ||
                                    "",
                            );

                            try {
                                const url = new URL(href, window.location.href);
                                if (
                                    !title ||
                                    !["http:", "https:"].includes(url.protocol)
                                )
                                    return null;
                                return {
                                    title,
                                    href: url.href,
                                    date: Number.isNaN(date) ? 0 : date,
                                };
                            } catch {
                                return null;
                            }
                        })
                        .filter((article) => article !== null)
                        .sort((a, b) => b.date - a.date);

                    return articles;
                })
                .catch((error) => {
                    articlesRequest = null;
                    throw error;
                });
        }
        return articlesRequest;
    }

    async function loadRelatedArticles() {
        if (relatedArticles) return relatedArticles;
        if (!relatedArticlesRequest) {
            // 按文章绝对 URL 建立索引；构建阶段生成的关联数据只需加载一次。
            relatedArticlesRequest = fetch(dialog.dataset.relatedUrl)
                .then((response) => {
                    if (!response.ok)
                        throw new Error(
                            `Related article request failed: ${response.status}`,
                        );
                    return response.json();
                })
                .then((data) => {
                    if (!Array.isArray(data.articles))
                        throw new Error("Related article index is invalid");

                    relatedArticles = new Map();
                    data.articles.forEach((article) => {
                        if (
                            typeof article.title !== "string" ||
                            !article.title.trim() ||
                            typeof article.url !== "string" ||
                            !Array.isArray(article.related)
                        )
                            return;

                        try {
                            const url = new URL(
                                article.url,
                                window.location.href,
                            );
                            if (!["http:", "https:"].includes(url.protocol))
                                return;
                            relatedArticles.set(url.href, {
                                title: article.title,
                                related: article.related,
                            });
                        } catch {
                            return;
                        }
                    });

                    return relatedArticles;
                })
                .catch((error) => {
                    relatedArticlesRequest = null;
                    throw error;
                });
        }
        return relatedArticlesRequest;
    }

    async function updateSuggestions() {
        const updateId = ++suggestionUpdate;
        const query = input.value.trim().toLocaleLowerCase();
        suggestions.hidden = true;
        suggestions.replaceChildren();
        input.setAttribute("aria-expanded", "false");

        if (!query) {
            setSuggestionStatus("");
            return;
        }

        setSuggestionStatus("正在加载文章建议……");

        let availableArticles;
        try {
            availableArticles = await loadArticles();
        } catch (error) {
            if (updateId !== suggestionUpdate) return;
            console.error("无法加载搜索建议索引：", error);
            setSuggestionStatus("文章建议暂时无法加载，仍可直接搜索关键词。");
            input.setAttribute("aria-expanded", "false");
            return;
        }

        if (updateId !== suggestionUpdate) return;

        const titleMatches = availableArticles
            .filter((article) =>
                article.title.toLocaleLowerCase().includes(query),
            )
            .sort((a, b) => {
                const aStartsWithQuery = a.title
                    .toLocaleLowerCase()
                    .startsWith(query);
                const bStartsWithQuery = b.title
                    .toLocaleLowerCase()
                    .startsWith(query);
                return (
                    Number(bStartsWithQuery) - Number(aStartsWithQuery) ||
                    b.date - a.date
                );
            });

        let matches = titleMatches.slice(0, maxSuggestions);
        let relatedLoadFailed = false;
        if (titleMatches.length > 0) {
            try {
                const relatedIndex = await loadRelatedArticles();
                if (updateId !== suggestionUpdate) return;

                // 使用标题匹配排名第一的文章作为关联起点；没有关联项时保留标题匹配结果。
                const seedRecommendations = relatedIndex.get(
                    titleMatches[0].href,
                );
                if (seedRecommendations?.related.length) {
                    const seen = new Set([titleMatches[0].href]);
                    const recommendations = seedRecommendations.related
                        .map((url) => {
                            try {
                                return new URL(url, titleMatches[0].href).href;
                            } catch {
                                return "";
                            }
                        })
                        .filter((url) => {
                            if (!url || seen.has(url) || !relatedIndex.has(url))
                                return false;
                            seen.add(url);
                            return true;
                        })
                        .map((url) => ({
                            title: relatedIndex.get(url).title,
                            href: url,
                        }));
                    if (recommendations.length)
                        matches = [titleMatches[0], ...recommendations].slice(
                            0,
                            maxSuggestions,
                        );
                }
            } catch (error) {
                if (updateId !== suggestionUpdate) return;
                console.error("无法加载相关文章建议：", error);
                relatedLoadFailed = true;
            }
        }

        if (matches.length === 0) {
            setSuggestionStatus(
                query
                    ? "没有匹配的文章标题，可以直接搜索此关键词。"
                    : "暂无近期文章建议。",
            );
            input.setAttribute("aria-expanded", "false");
            return;
        }

        const fragment = document.createDocumentFragment();
        matches.forEach((article) => {
            const item = document.createElement("li");
            const link = document.createElement("a");
            link.href = article.href;
            link.textContent = article.title;
            item.append(link);
            fragment.append(item);
        });
        suggestions.append(fragment);
        suggestions.hidden = false;
        input.setAttribute("aria-expanded", "true");
        setSuggestionStatus(
            relatedLoadFailed
                ? "相关文章建议暂时无法加载，显示标题匹配结果。"
                : "",
        );
    }

    function openDialog(initialQuery = "") {
        if (dialog.open) return;

        returnFocusElement =
            document.activeElement instanceof HTMLElement
                ? document.activeElement
                : null;
        ignoreSidebarFocus = returnFocusElement === sidebarInput;
        input.value = initialQuery;
        dialog.showModal();
        input.focus();
        updateSuggestions();
    }

    document.addEventListener("keydown", (event) => {
        if (
            event.key.toLowerCase() !== "k" ||
            !(event.ctrlKey || event.metaKey) ||
            event.altKey
        )
            return;
        if (
            event.target instanceof HTMLElement &&
            (event.target.isContentEditable ||
                event.target.matches("input, textarea, select"))
        )
            return;

        event.preventDefault();
        openDialog();
    });

    input.addEventListener("input", updateSuggestions);
    input.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !event.isComposing) {
            event.preventDefault();
            event.stopPropagation();
            dialog.close();
            return;
        }

        if (event.key === "ArrowDown" && !suggestions.hidden) {
            const firstSuggestion = suggestions.querySelector("a");
            if (firstSuggestion) {
                event.preventDefault();
                firstSuggestion.focus();
            }
        }
    });

    suggestions.addEventListener("keydown", (event) => {
        if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;

        const links = Array.from(suggestions.querySelectorAll("a"));
        const currentIndex = links.indexOf(document.activeElement);
        const nextIndex =
            event.key === "ArrowDown" ? currentIndex + 1 : currentIndex - 1;
        event.preventDefault();

        if (nextIndex < 0) {
            input.focus();
        } else if (nextIndex < links.length) {
            links[nextIndex].focus();
        }
    });

    sidebarInput?.addEventListener("focus", () => {
        if (ignoreSidebarFocus) {
            ignoreSidebarFocus = false;
            return;
        }
        openDialog(sidebarInput.value);
    });
    sidebarInput?.addEventListener("click", () =>
        openDialog(sidebarInput.value),
    );
    shortcutButton?.addEventListener("click", () =>
        openDialog(sidebarInput?.value || ""),
    );
    closeButton.addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", () => {
        if (returnFocusElement?.isConnected) {
            const restoreSidebarFocus = returnFocusElement === sidebarInput;
            ignoreSidebarFocus = restoreSidebarFocus;
            if (document.activeElement !== returnFocusElement)
                returnFocusElement.focus();
            ignoreSidebarFocus = false;
        } else {
            ignoreSidebarFocus = false;
        }
        returnFocusElement = null;
    });
})();
