Voice Command Shopping Assistant
This is a web-based, AI-powered shopping list manager created as a technical assessment for a Software Engineering position. The application allows users to manage their shopping list using natural voice commands and provides smart suggestions to enhance the user experience.

Core Features
This project successfully fulfills all the requirements outlined in the project brief:

AI-Powered Voice Input: Utilizes the Groq AI API for fast and accurate Natural Language Processing (NLP), allowing users to add, remove, and manage items using natural phrases.

Multilingual Support: Supports voice commands and text-to-speech feedback in multiple languages, selectable via a dropdown menu.

Smart Suggestions:

Product Recommendations: Suggests complementary items based on the current contents of the cart (e.g., suggests "Onions" if "Fortune Oil" is added).

Seasonal Recommendations: Proactively suggests items that are currently in season.

Substitute Offers: If a requested item is unavailable, the assistant intelligently suggests a relevant alternative from the catalog.

Automatic Categorization: Items are automatically grouped by category (e.g., "Pantry," "Produce," "Dairy") in the shopping list for better organization.

Price and Quantity Management: Displays the price for each item, the line-item subtotal, and the final total cost of the shopping list. The AI can also understand quantities from voice commands.

Clean & Responsive UI: Features a minimalist, mobile-first design that is intuitive and easy to use, with real-time visual feedback for all actions.

Technical Stack
Backend: Python with the Flask web framework.

Natural Language Processing: Groq AI API for high-speed intent and entity recognition.

Frontend: Standard HTML, CSS (with Tailwind CSS for styling), and JavaScript.

Voice I/O:

Speech-to-Text: Handled by the browser's native Web Speech API.

Text-to-Speech: Google Text-to-Speech (gTTS) library for generating audio feedback.

Local Setup and Installation
To run this project locally, please follow these steps:

Clone the Repository:

git clone <your-repository-url>
cd Voice_Shopping_llm

Create and Activate a Virtual Environment (Recommended):

python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`

Install Dependencies:

pip install -r requirements.txt

Set Up Environment Variables:

Create a file named .env in the root of the project directory.

Get a free API key from the Groq Console.

Add your API key to the .env file:

GROQ_API_KEY="your_actual_api_key_here"

Run the Application:

python app.py

Access the Application:

Open your web browser and navigate to http://127.0.0.1:5000.

The first time you click the microphone, your browser will ask for permission. Please click "Allow."