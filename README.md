# MindWell AI: Your Personal Mental Wellness Companion

MindWell AI is a desktop application designed to provide a comprehensive and empathetic mental wellness support system. It offers a suite of tools for self-reflection and personal data analysis, all wrapped in a user-friendly, multilingual interface.

This application was built for a hackathon, showcasing a full-stack approach with a focus on AI/ML integration and a polished user experience.

## ✨ Features

* **Secure User Authentication:** A secure login and registration system using password hashing.
* **Multilingual AI Chatbot:** An empathetic chatbot that understands and responds in multiple Indian languages and English. It uses voice recognition for hands-free interaction.
* **Journaling with Emotion Analysis:** Users can write daily journal entries, and the app provides an immediate mood score and personalized advice based on sentiment analysis.
* **Wearable Data Integration:** The dashboard allows users to upload a CSV file of their fitness data (steps, heart rate, sleep) to receive an analysis of their stress levels.
* **User Profile & Data Visualization:** A personal profile page that tracks mood and wearable history, including a day-wise graph to visualize stress levels over time.
* **Counselor Directory:** A directory of mental health professionals with their bios and patient reviews.

## 🚀 Technologies Used

**Frontend**
* **HTML/CSS/JavaScript:** The core building blocks for the user interface.
* **Chart.js:** For creating the interactive stress visualization graph.
* **Web Speech API:** A browser API for voice input (speech-to-text) and voice output (text-to-speech).

**Backend**
* **Python:** The primary programming language for server-side logic.
* **Flask:** A lightweight web framework that serves the application and handles all API requests.
* **Flask-SQLAlchemy:** An extension for managing the SQLite database.
* **Pandas:** For efficient data processing and analysis of CSV files.

**AI / Machine Learning**
* **VADER (vaderSentiment):** A powerful library used for sentiment analysis of journal entries and chat messages.
* **Goslate:** An open-source library for multilingual translation, enabling the chatbot to communicate in various languages.

**Deployment & Packaging**
* **Electron:** The framework used to package this web application into a native desktop app for seamless user experience.

## 🛠️ How to Run the Project

Follow these steps to set up and run the MindWell AI application locally.

1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/SampreethSShetty/MindWell-.git](https://github.com/SampreethSShetty/MindWell-.git)
    cd MindWell-
    ```

2.  **Set up the Python Environment:**
    * Create and activate a virtual environment.
        ```bash
        python -m venv venv
        # On Windows:
        venv\Scripts\activate
        # On macOS/Linux:
        source venv/bin/activate
        ```
    * Install the required Python libraries.
        ```bash
        pip install -r requirements.txt
        ```

3.  **Set up the Electron Environment:**
    * Install the Node.js dependencies.
        ```bash
        npm install
        ```

4.  **Launch the Application:**
    * Run the following command to start both the Flask backend and the Electron desktop window.
        ```bash
        npm start
        ```

The application will open in a new desktop window, ready for use.