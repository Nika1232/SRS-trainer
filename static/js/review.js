(function () {
    const revealBtn = document.getElementById("reveal-btn");
    const backBlock = document.getElementById("back-block");
    if (revealBtn && backBlock) {
        revealBtn.addEventListener("click", function () {
            backBlock.hidden = false;
            revealBtn.hidden = true;
        });
    }

    const explainBtn = document.getElementById("explain-btn");
    const explanationBox = document.getElementById("explanation");
    if (!explainBtn) return;

    explainBtn.addEventListener("click", async function () {
        const csrf = document.querySelector("[name=csrfmiddlewaretoken]").value;
        explanationBox.hidden = false;
        explanationBox.textContent = "Думаю…";
        explainBtn.disabled = true;

        try {
            const resp = await fetch(explainBtn.dataset.url, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrf,
                },
                body: JSON.stringify({ user_answer: "" }),
            });
            const data = await resp.json();
            explanationBox.textContent = data.explanation || data.error || "Не получилось";
        } catch (e) {
            explanationBox.textContent = "Ошибка сети";
        } finally {
            explainBtn.disabled = false;
        }
    });
})();