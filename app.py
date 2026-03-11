import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from indicnlp.tokenize import indic_tokenize

app = Flask(__name__)
CORS(app)  # Allows the frontend to communicate with the backend

# --- CONFIGURATION ---
# Path where your .mp4 files are stored (e.g., static/videos/hello.mp4)
VIDEO_DIR = "static/videos"
LETTER_DIR = "static/letters"

# A basic Dictionary Mapping (Tamil Word -> Filename)
# In a real app, you would load this from a JSON file.
SIGN_DICTIONARY = {
    "பகுதி": "area.mp4",
    "வா": "come.mp4",
    "பெயர்": "name.mp4",
    "முன்": "front.mp4",
    "நன்றாக": "fine.mp4",
    "நடனம்": "dance.mp4",
    "செய்ய": "do.mp4",
    "போ": "go.mp4",
    "இங்கே": "here.mp4",
    "எப்படி": "how.mp4",
    "நான்": "I.mp4",
    "போன்ற": "like.mp4",
    "அன்பு": "love.mp4",
    "நாளை": "tomorrow.mp4",
    "நாங்கள்": "we.mp4",
    "என்ன": "what.mp4",
    "எப்போது": "when.mp4",
    "எது": "which.mp4",
    "நீ": "you.mp4",
    "உங்கள்": "your.mp4",
}

# --- NLP LOGIC ---
def get_root_word(word):
    """
    Tamil is agglutinative. This function attempts to find the root.
    Example: 'சாப்பிட்டேன்' -> 'சாப்பிடு'
    Note: For a production app, consider using a dedicated Lemmatizer.
    """
    # Simple suffix stripping for common Tamil endings
    suffixes = ['்', 'ேன்', 'ோம்', 'ாய்', 'ீர்கள்', 'ான்', 'ாள்', 'ார்', 'ார்கள்', 'து', 'ன']
    temp_word = word
    for suffix in suffixes:
        if temp_word.endswith(suffix):
            return temp_word[:-len(suffix)]
    return temp_word

def process_tamil_to_sign_list(text):
    tokens = indic_tokenize.trivial_tokenize(text, lang='ta')
    video_sequence = []

    for word in tokens:
        if word in SIGN_DICTIONARY:
            # IMPORTANT: The path must be relative to the 'static' folder
            # but NOT include the word 'static' if using Flask's default serving
            video_sequence.append(f"videos/{SIGN_DICTIONARY[word]}")
        # else:
        #     # Example for letters: static/letters/அ.mp4
        #     for char in list(word):
        #         video_sequence.append(f"letters/{char}.mp4")
                
    return video_sequence

# --- ROUTES ---

@app.route('/')
def index():
    """Serves the frontend HTML page."""
    return render_template('index.html')

@app.route('/translate', methods=['POST'])
def translate():
    """
    API Endpoint: Receives Tamil text and returns a list of video paths.
    Expects JSON: {"text": "வணக்கம் அம்மா"}
    """
    try:
        data = request.get_json()
        tamil_text = data.get('text', '')
        
        if not tamil_text:
            return jsonify({"error": "No text provided"}), 400

        # Generate the list of videos to play
        videos = process_tamil_to_sign_list(tamil_text)
        
        return jsonify({
            "original_text": tamil_text,
            "videos": videos
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs(os.path.join('static', 'videos'), exist_ok=True)
    os.makedirs(os.path.join('static', 'letters'), exist_ok=True)
    
    app.run(debug=True, port=5000)