# 🖼️ AI Image Sorter

*Created by [Mert Güneş](http://mertgunes.com/)* 🚀

An AI-powered image categorization tool that automatically sorts your images into meaningful categories using **Ollama** and the **Moondream** vision model. Simply drop your images into the `input` folder and let the AI do the rest.

## ✨ Features

- **AI-Powered Classification** — Uses Moondream vision model via Ollama for accurate image understanding
- **3-Pass Verification** — Each image is analyzed 3 times for higher accuracy
- **Weighted Keyword Scoring** — Smart scoring system with 100+ weighted keywords across categories
- **10 Categories** — NSFW_Likely, Animation, Meme_Text, Human, Nature, Animals, Tech_Vehicles, Books_Literature, Food, Other
- **Multi-threaded** — Processes 4 images in parallel for faster sorting
- **Duplicate Handling** — Automatically renames files to prevent overwrites
- **Zero Dependencies** — Uses only Python standard libraries (no pip install needed)

## 📋 Requirements

- **Python** 3.7+
- **Ollama** — [Download here](https://ollama.com)
- **Moondream model** — Lightweight vision model

## 🚀 Quick Start

### 1. Install Ollama & Pull the Model

```bash
# Install Ollama from https://ollama.com
# Then pull the Moondream model:
ollama pull moondream
```

### 2. Clone & Run

```bash
git clone https://github.com/gunesmert67/ai-image-sorter.git
cd ai-image-sorter
```

### 3. Add Your Images

Place your images (`.jpg`, `.png`, etc.) into the `input/` folder.

### 4. Run the Sorter

**Option A — Python:**

```bash
python sorter.py
```

**Option B — Windows Batch:**

```bash
run_sorter.bat
```

### 5. Check Results

Your sorted images will be in the `output/` folder, organized by category:

```text
output/
├── Animals/
├── Animation/
├── Books_Literature/
├── Food/
├── Human/
├── Meme_Text/
├── Nature/
├── NSFW_Likely/
├── Tech_Vehicles/
└── Other/
```

## 🧠 How It Works

1. **Image Encoding** — Each image is base64-encoded and sent to the Moondream model via Ollama API
2. **3-Pass Analysis** — The model describes each image 3 separate times with slight temperature variation
3. **Keyword Scoring** — Each description is scanned against 100+ weighted keywords (e.g., "cartoon" = 35 pts for Animation, "cat" = 8 pts for Animals)
4. **Category Selection** — The category with the highest cumulative score wins
5. **File Organization** — Images are moved to their respective category folders

### Priority System

Categories have different scoring weights to handle ambiguity:

| Priority   | Category             | Example Keywords       | Max Weight |
| ---------- | -------------------- | ---------------------- | ---------- |
| 🔴 Highest | NSFW_Likely          | nude, bikini, lingerie | 35         |
| 🟠 High    | Animation            | anime, cartoon, manga  | 35         |
| 🟡 Medium  | Meme_Text            | screenshot, meme, tweet| 35         |
| 🟢 Standard| Food, Animals, Books | food, cat, book        | 15         |
| 🔵 Base    | Human, Nature, Tech  | person, landscape, car | 8          |

## ⚙️ Configuration

Edit these variables at the top of `sorter.py`:

```python
OLLAMA_URL = "http://localhost:11434/api/generate"  # Ollama API endpoint
MODEL = "moondream"                                  # Vision model name
```

You can also adjust:

- **Thread count**: Change `max_workers=4` in the `main()` function
- **Categories & Keywords**: Modify the `CATEGORIES` list and `rules` in `categorize_image()`
- **Temperature**: Adjust `"temperature": 0.6` for more/less variety in descriptions

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-category`)
3. Commit your changes (`git commit -m 'Add new category'`)
4. Push to the branch (`git push origin feature/new-category`)
5. Open a Pull Request

## 👤 Author

Mert Güneş

- 🌐 Portfolio: [mertgunes.com](http://mertgunes.com/)
- 💻 GitHub: [@gunesmert67](https://github.com/gunesmert67)
