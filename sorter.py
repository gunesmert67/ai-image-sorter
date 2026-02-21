import os
import shutil
import base64
import json
import urllib.request
import time
import concurrent.futures
import operator

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "moondream"

# Detailed Categories
CATEGORIES = [
    "NSFW_Likely",
    "Animation",
    "Meme_Text",
    "Human",
    "Nature",
    "Animals",
    "Tech_Vehicles",
    "Books_Literature",
    "Food",
    "Other"
]

def setup_directories():
    if not os.path.exists(INPUT_DIR):
        os.makedirs(INPUT_DIR)
    for cat in CATEGORIES:
        path = os.path.join(OUTPUT_DIR, cat)
        if not os.path.exists(path):
            os.makedirs(path)

def categorize_image(filename):
    filepath = os.path.join(INPUT_DIR, filename)
    if not os.path.isfile(filepath):
        return

    try:
        with open(filepath, "rb") as f:
            img_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Run 3 times for verification
        total_scores = {cat: 0 for cat in CATEGORIES}
        answers = []
        
        # Weighted Rules List
        # TRUMP CARD STRATEGY V2 (MAXIMUM OVERDRIVE):
        # Animation/Meme/NSFW bumped to 30-35 points.
        # This ensures even a "girl" (6) "standing" (2) "smiling" (0) "face" (6) = 14 points
        # cannot beat a single "cartoon" (35) keyword.
        
        rules = [
            # NSFW (Highest Priority)
            ("nude", "NSFW_Likely", 35), ("naked", "NSFW_Likely", 35), ("sex", "NSFW_Likely", 35),
            ("bikini", "NSFW_Likely", 25), ("lingerie", "NSFW_Likely", 25), ("cleavage", "NSFW_Likely", 20),
            ("underwear", "NSFW_Likely", 25), ("shirtless", "NSFW_Likely", 20), ("bra", "NSFW_Likely", 25),
            ("panty", "NSFW_Likely", 25), ("nipple", "NSFW_Likely", 35), ("breast", "NSFW_Likely", 20),
            ("swimsuit", "NSFW_Likely", 20), ("erotic", "NSFW_Likely", 25), ("muscle", "NSFW_Likely", 15),
            ("abs", "NSFW_Likely", 15), ("bulge", "NSFW_Likely", 25), ("thong", "NSFW_Likely", 25),
            ("ass", "NSFW_Likely", 25), ("butt", "NSFW_Likely", 20), ("legs", "NSFW_Likely", 10),
            
            # Animation (Nuclear Priority - Must beat Human)
            ("anime", "Animation", 35), ("cartoon", "Animation", 35), ("illustration", "Animation", 30),
            ("drawing", "Animation", 30), ("painting", "Animation", 30), ("sketch", "Animation", 30),
            ("digital art", "Animation", 30), ("cgi", "Animation", 20), ("render", "Animation", 20),
            ("animated", "Animation", 30), ("comic", "Animation", 30), ("manga", "Animation", 35),
            ("artwork", "Animation", 20), ("vector", "Animation", 20), ("fictional character", "Animation", 15),
            ("3d model", "Animation", 20),

            # Meme / Text (High Priority)
            ("text", "Meme_Text", 8), ("meme", "Meme_Text", 30), ("screenshot", "Meme_Text", 35),
            ("caption", "Meme_Text", 25), ("words", "Meme_Text", 8), ("interface", "Meme_Text", 20),
            ("menu", "Meme_Text", 15), ("message", "Meme_Text", 20), ("chat", "Meme_Text", 25),
            ("font", "Meme_Text", 8), ("sign", "Meme_Text", 10), ("logo", "Meme_Text", 10),
            ("ui", "Meme_Text", 20), ("overlay", "Meme_Text", 15), ("tweet", "Meme_Text", 30),

            # Food
            ("food", "Food", 15), ("dish", "Food", 15), ("plate", "Food", 10), ("meal", "Food", 10),
            ("fruit", "Food", 10), ("vegetable", "Food", 10), ("meat", "Food", 10), ("pizza", "Food", 15),
            ("burger", "Food", 15), ("salad", "Food", 10), ("dessert", "Food", 10),

            # Human (Base Priority)
            ("woman", "Human", 6), ("man", "Human", 6), ("person", "Human", 6), ("people", "Human", 6),
            ("girl", "Human", 6), ("boy", "Human", 6), ("face", "Human", 6), ("portrait", "Human", 8),
            ("child", "Human", 6), ("model", "Human", 6), ("crowd", "Human", 5), ("lady", "Human", 6),
            ("guy", "Human", 6), ("women", "Human", 6), ("men", "Human", 6), ("female", "Human", 4),
            ("male", "Human", 4), ("human", "Human", 5), ("selfie", "Human", 10), ("posing", "Human", 5),
            ("standing", "Human", 2), ("sitting", "Human", 2), ("wearing", "Human", 2),

            # Nature
            ("landscape", "Nature", 6), ("mountain", "Nature", 5), ("sky", "Nature", 3), 
            ("ocean", "Nature", 5), ("sea", "Nature", 4), ("beach", "Nature", 4), 
            ("forest", "Nature", 5), ("tree", "Nature", 3), ("flower", "Nature", 4), 
            ("sun", "Nature", 3), ("cloud", "Nature", 2), ("nature", "Nature", 6), 
            ("outdoor", "Nature", 3), ("river", "Nature", 5), ("sunset", "Nature", 5), 
            ("scenery", "Nature", 6), ("view", "Nature", 3),

            # Animals
            ("cat", "Animals", 8), ("dog", "Animals", 8), ("bird", "Animals", 7), 
            ("animal", "Animals", 7), ("pet", "Animals", 7), ("wildlife", "Animals", 7), 
            ("fish", "Animals", 7), ("creature", "Animals", 6), ("horse", "Animals", 7), 
            ("lion", "Animals", 7), ("tiger", "Animals", 7), ("bear", "Animals", 7), 
            ("kitten", "Animals", 8), ("puppy", "Animals", 8),

            # Tech / Vehicles
            ("car", "Tech_Vehicles", 8), ("vehicle", "Tech_Vehicles", 6), ("phone", "Tech_Vehicles", 6), 
            ("computer", "Tech_Vehicles", 6), ("screen", "Tech_Vehicles", 2), ("laptop", "Tech_Vehicles", 6), 
            ("robot", "Tech_Vehicles", 6), ("machine", "Tech_Vehicles", 4), ("tech", "Tech_Vehicles", 3), 
            ("truck", "Tech_Vehicles", 6), ("bike", "Tech_Vehicles", 6), ("airplane", "Tech_Vehicles", 6), 
            ("bus", "Tech_Vehicles", 6), ("ship", "Tech_Vehicles", 6), ("motorcycle", "Tech_Vehicles", 6),
            ("device", "Tech_Vehicles", 2),

            # Books (Boosted to prevent Tech overlap)
            ("book", "Books_Literature", 15), ("novel", "Books_Literature", 15), ("textbook", "Books_Literature", 15), 
            ("library", "Books_Literature", 15), ("reading", "Books_Literature", 10), ("paper", "Books_Literature", 6), 
            ("page", "Books_Literature", 6), ("shelf", "Books_Literature", 8), ("magazine", "Books_Literature", 10)
        ]

        for i in range(3):
            # Ask for description
            prompt = "Describe this image in detail. Mention the main subject clearly."
            data = {
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "images": [img_data],
                "options": {
                    "temperature": 0.6  # Slight randomness for variety
                }
            }
            
            req = urllib.request.Request(
                OLLAMA_URL, 
                data=json.dumps(data).encode('utf-8'), 
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                answer = result.get("response", "").lower()
                answers.append(answer)

            # Score this run
            for keyword, category, points in rules:
                if keyword in answer:
                    total_scores[category] += points
        
        # Find winner from total scores
        best_category = max(total_scores.items(), key=operator.itemgetter(1))[0]
        
        # Threshold
        if total_scores[best_category] == 0:
            best_category = "Other"
            
        # Move file with duplicate handling
        target_path = os.path.join(OUTPUT_DIR, best_category, filename)
        
        # If file exists, append number
        if os.path.exists(target_path):
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(os.path.join(OUTPUT_DIR, best_category, f"{base}_{counter}{ext}")):
                counter += 1
            target_path = os.path.join(OUTPUT_DIR, best_category, f"{base}_{counter}{ext}")

        shutil.move(filepath, target_path)
        print(f"Processed {filename}: {best_category} (Total Score: {total_scores[best_category]}/3) [Runs: {len(answers)}]")
        
    except Exception as e:
        print(f"Error processing {filename}: {e}")

def main():
    print("Starting Multi-Pass Image Categorization...")
    setup_directories()
    
    files = [f for f in os.listdir(INPUT_DIR) if os.path.isfile(os.path.join(INPUT_DIR, f))]
    print(f"Found {len(files)} files.")
    
    # Threaded execution for speed
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        executor.map(categorize_image, files)

    print("Done.")

if __name__ == "__main__":
    main()
