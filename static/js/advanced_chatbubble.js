function toggleAdvancedChatbubble() {
    const chatbubble = document.getElementById("advanced-chatbubble");
    if (chatbubble.style.display === "none" || chatbubble.style.display === "") {
        chatbubble.style.display = "block";
    } else {
        chatbubble.style.display = "none";
    }
}
