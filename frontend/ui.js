export function showMessage(text, type) {
    const message = document.getElementById("message");

    message.textContent = text;
    message.classList.remove("success", "error");

    if (type) {
        message.classList.add(type);
    }
}