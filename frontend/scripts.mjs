const usernameInput = document.getElementById("usernameInput");
const passwordInput = document.getElementById("passwordInput");
const registerBtn = document.getElementById("registerBtn");
const loginBtn = document.getElementById("loginBtn");
const authMessage = document.getElementById("authMessage");

const mainSection = document.querySelector(".main-section");

let currentUser = ""; // store logged-in username

registerBtn.addEventListener("click", async () => {
    const username = usernameInput.value.trim();
    const password = passwordInput.value.trim();
    if (!username || !password) return alert("Enter username & password");

    const response = await fetch("http://127.0.0.1:5000/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password })
    });
    const data = await response.json();
    authMessage.textContent = data.message;
});

loginBtn.addEventListener("click", async () => {
    const username = usernameInput.value.trim();
    const password = passwordInput.value.trim();
    if (!username || !password) return alert("Enter username & password");

    const response = await fetch("http://127.0.0.1:5000/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password })
    });
    const data = await response.json();
    authMessage.textContent = data.message;

    if (data.success) {
        currentUser = username;
        document.querySelector(".auth-section").style.display = "none";
        mainSection.style.display = "block";
    }
});


const analyzeBtn = document.getElementById("analyzeBtn");
const journalInput = document.getElementById("journalInput");
const journalResult = document.getElementById("journalResult");

const sendBtn = document.getElementById("sendBtn");
const chatInput = document.getElementById("chatInput");
const chatWindow = document.getElementById("chatWindow");

const csvFileInput = document.getElementById("csvFile");
const csvUploadBtn = document.getElementById("uploadBtn");
const csvResult = document.getElementById("csvResult");

const wearableInput = document.getElementById("wearableInput");
const wearableUploadBtn = document.getElementById("uploadWearableBtn");
const wearableResult = document.getElementById("wearableResult");

// --- Journal Section ---
analyzeBtn.addEventListener("click", async () => {
    const text = journalInput.value.trim();
    if (!text) return alert("Please write something to analyze.");

    try {
        const response = await fetch("http://127.0.0.1:5000/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ entry: text })
        });

        const data = await response.json();

        if (data.error) {
            journalResult.textContent = data.error;
        } else {
            journalResult.innerHTML = `
                Mood: ${data.mood} <br>
                Score: ${data.mood_score} <br>
                Advice: ${data.advice}
            `;
        }
    } catch (error) {
        journalResult.textContent = "Error connecting to server.";
    }
});

// --- Chatbot Section ---
sendBtn.addEventListener("click", async () => {
    const message = chatInput.value.trim();
    if (!message) return;

    const userMsgEl = document.createElement("div");
    userMsgEl.textContent = "You: " + message;
    userMsgEl.classList.add("user-message");
    chatWindow.appendChild(userMsgEl);
    chatInput.value = "";

    try {
        const response = await fetch("http://127.0.0.1:5000/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const data = await response.json();
        const aiMsgEl = document.createElement("div");
        aiMsgEl.textContent = "MindWell AI: " + data.response;
        aiMsgEl.classList.add("ai-message");
        chatWindow.appendChild(aiMsgEl);
    } catch {
        const errorEl = document.createElement("div");
        errorEl.textContent = "Error connecting to server.";
        errorEl.classList.add("error-message");
        chatWindow.appendChild(errorEl);
    }

    chatWindow.scrollTop = chatWindow.scrollHeight;
});

csvUploadBtn.addEventListener("click", async () => {
    const file = csvFileInput.files[0];
    if (!file) {
        csvResult.textContent = "Please select a CSV file first.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch("http://127.0.0.1:5000/upload_wearable_csv", {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        console.log("CSV Response:", data);  // <-- add this line to debug

        if (data.error) {
            csvResult.textContent = `Error: ${data.error}`;
        } else {
            csvResult.innerHTML = `
                <h3>📊 Health Summary</h3>
                <p><strong>Steps:</strong> ${data.steps ?? '--'}</p>
                <p><strong>Average Heart Rate:</strong> ${data.avg_heart_rate ?? '--'} bpm</p>
                <p><strong>Estimated Sleep Hours:</strong> ${data.sleep_hours ?? '--'} hrs</p>
                <p><strong>Stress Level:</strong> ${data.stress_level ?? '--'}</p>
            `;
        }
    } catch (error) {
        console.error(error);
        csvResult.textContent = "Error connecting to server.";
    }
});
