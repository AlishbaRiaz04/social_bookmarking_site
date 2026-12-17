function shortcutsEnabled() {
    const el = document.activeElement;
    if (!el) return true;
    const tag = el.tagName;
    return !(
        tag === "INPUT" ||
        tag === "TEXTAREA" ||
        tag === "SELECT" ||
        el.isContentEditable
    );
}

document.addEventListener("keydown", function (event) {
    if (event.key !== "/" || event.ctrlKey || event.altKey || event.metaKey) return;
    if (!shortcutsEnabled()) return;

    const box = document.getElementById("nav-search");
    if (box) {
        event.preventDefault();
        box.focus();
    }
});