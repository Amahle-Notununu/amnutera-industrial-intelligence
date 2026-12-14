document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("run-monitoring");
    const message = document.getElementById("monitoring-message");

    if (!button || !message) return;

    button.addEventListener("click", async () => {
        button.disabled = true;
        button.textContent = "Running...";
        message.textContent = "Generating simulated measurements...";

        try {
            const response = await fetch("/api/monitoring/run", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || "Monitoring failed.");
            }

            const abnormal = data.results.filter(
                item => item.alerts_detected > 0
            ).length;

            message.textContent =
                `Completed: ${data.results.length} assets monitored. ` +
                `${abnormal} assets with abnormal readings.`;

            setTimeout(() => window.location.reload(), 1200);

        } catch (error) {
            message.textContent = `Error: ${error.message}`;
        } finally {
            button.disabled = false;
            button.textContent = "Run monitoring cycle";
        }
    });
});
