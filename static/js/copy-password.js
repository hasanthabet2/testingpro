const copyButton = document.querySelector("[data-copy-password]");
const passwordValue = document.querySelector("[data-temporary-password]");

if (copyButton && passwordValue) {
    copyButton.addEventListener("click", async () => {
        await navigator.clipboard.writeText(passwordValue.textContent.trim());
        copyButton.textContent = "Copied";
    });
}
