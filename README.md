# Two-way Sign Language Translator

A web based application built with Flask that enables two way communication using sign language. It can translate spoken or typed language into sign language videos, and detect hand signs via webcam and convert them to speech.

## Screenshots

<p float="left">
  <img src="assets/Homepage.png" width="600"/>
</p>

<p float="left">
  <img src="assets/Speech_to_Sign.png" width="600"/>
</p>

<p float="left">
  <img src="assets/Sign_to_Speech.png" width="600"/>
</p>

## Features

### Speech/Text → Sign
- Type or speak a sentence and the app displays the corresponding sign language videos
- Supports microphone input via the Web Speech API
- Multilingual speech input supported via `googletrans`: speak in your language and it gets translated to English before sign lookup
- NLP pipeline processes input before looking up signs:
  - Tokenization and lemmatization (e.g. "running" → "run")
  - Stop word removal to filter filler words
  - Special case handling (e.g. "I"/"me" mapped to a single sign)
  - Automatic fallback to fingerspelling letter by letter if a word isn't in the database

### Sign → Speech
- Real time hand sign detection via webcam using Google MediaPipe and a trained ML model
- Holds a sign for 3 seconds to confirm input, preventing accidental detections
- Space button to separate spelled-out letters into words
- Delete button to correct mistakes
- Speak button that reads out the full detected text using text to speech

## Tech Stack

- **Backend:** Python, Flask
- **ML/CV:** TensorFlow/Keras, MediaPipe, OpenCV
- **NLP:** NLTK (tokenization, lemmatization, stop word removal)
- **Speech:** SpeechRecognition, Google Web Speech API
- **Database:** SQLite via SQLAlchemy
- **Frontend:** HTML, CSS, JavaScript

## Project Structure

```
sign-language-translator/
  app.py                  # Main Flask application
  model.h5                # Trained hand sign classification model
  keypoint.csv            # Hand landmark training data
  video_files.db          # SQLite database of available sign videos
  templates/
    index.html
    speech_to_sign.html
    sign_to_speech.html
  scripts/
    overlay-db.py         # Preprocessing: overlays sign name on videos and registers them in DB
    half_vid.py           # Preprocessing: halves video length for faster serving
```

## Getting Started

### Prerequisites
- Python 3.8+
- Webcam (for sign detection)
- Sign language video dataset placed in `static/modified_videos_half/`

### Installation

1. Clone the repository
```bash
git clone https://github.com/tejasbnshetty/Sign-Language-Translator.git
cd Sign-Language-Translator
```

2. Install dependencies
```bash
pip install flask tensorflow mediapipe opencv-python nltk sqlalchemy speechrecognition googletrans==4.0.0rc1
```

3. Run the app
```bash
python app.py
```

4. Open your browser and go to `http://localhost:5000`

### Video Dataset
The sign language video dataset (~4GB) is hosted on Hugging Face due to its size. Download it from [here](https://huggingface.co/datasets/tejasbns/modified_videos_half/tree/main) and place the files in `static/modified_videos_half/`.

The `video_files.db` database is already included in the repo so you do not need to run `scripts/overlay-db.py` unless you are adding new videos to the dataset.

## How the NLP Pipeline Works

When you type "can I get some breakfast", the app:
1. Tokenizes the sentence into individual words
2. Lemmatizes each word to its base form
3. Removes stop words.
4. Looks up "breakfast" in the video database and plays the corresponding sign video
5. If a word isn't found, it falls back to fingerspelling each letter

## Known Limitations

- Video dataset not included due to size. Limited to signs available in your local dataset
- Sign detection is alphabet/number based. Full word gesture recognition is not yet supported
- `googletrans` library can be unstable due to unofficial API changes. Consider replacing with Google Cloud Translation API for production use

## Future Improvements

- [ ] Host video dataset publicly (e.g. Hugging Face)
- [ ] Expand sign vocabulary beyond alphabet fingerspelling
- [ ] Add support for full word/phrase gesture recognition

## Notes

The preprocessing scripts in `scripts/` were used to prepare the video dataset and are not required to run the app.