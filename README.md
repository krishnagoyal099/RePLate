# RePLate — Don't Trash It, Triage It.

<p align="center">
  <img src="assets/logo.png" width="120" alt="RePLate Logo">
</p>

**AI-Powered Food Waste Reduction Platform**

RePLate acts like an emergency room doctor for your refrigerator. Upload a photo of your fridge, leftovers, fruit bowl, or pantry — and the AI visually analyzes ingredients, estimates freshness, categorizes urgency, and generates a rescue recipe focused on saving food before it spoils.

*RePLate* *Python* *Streamlit* *Groq* *Llama 3*

## The Problem
- 1.3 billion tons of food are wasted globally each year
- The average household wastes $1,500 worth of food annually
- If food waste were a country, it would be the 3rd largest greenhouse gas emitter
- Most food waste happens at the household level — people forget what's in their fridge

## The Solution
RePLate uses AI vision to instantly assess what's in your fridge and tell you:

- What needs to be cooked tonight (Rescue Tonight)
- What's still safe for later (Stable)
- What should be composted (Compost)

Plus a personalized Rescue Recipe that prioritizes at-risk ingredients.

## Features

### Core Features
| Feature | Description |
|---|---|
| Camera Mode | Upload a photo of your fridge/pantry for visual AI analysis |
| Pantry Mode | Type ingredients manually for text-based analysis |
| Triage Dashboard | Color-coded urgency categorization (Rescue/Stable/Compost) |
| Rescue Recipe | AI-generated recipe prioritizing at-risk ingredients |
| Food Waste Score | 0-100 score with circular gauge and sustainability metrics |
| Dietary Restrictions | Vegan, Vegetarian, Gluten Free, Dairy Free, Nut Free |
| Safety System | Compost warnings and food safety disclaimers |
| Recipe Download | Download recipes as Markdown files |
| Dark Mode | Toggle between light and dark themes |
| Analysis History | Track all analyses within your session |

### Bonus Features
| Feature | Description |
|---|---|
| Expiry Prediction | Estimated days left for each ingredient |
| Carbon Footprint | Estimated CO2 savings from food rescue |
| Urgency Summary | AI-generated text summary of urgency levels |
| Multi-Model | Switch between Llama 3.2 90B Vision and Llama 3.2 11B Vision |
| Session Persistence | Results persist across interactions within a session |

## Tech Stack
| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python |
| AI Vision | Groq API (Llama 3.2 Vision / Llama 3.3) |
| Image Processing | Pillow |
| Environment | python-dotenv |
| Styling | Custom CSS |
| Containerization | Docker |
| CI/CD | GitHub Actions |

## Installation

### Prerequisites
- Python 3.10 or higher
- A Groq API Key

### Step 1: Clone the Repository
```bash
git clone https://github.com/krishnagoyal099/RePLate.git
cd RePLate
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables
```bash
# Copy the example env file
cp .env.example .env
# Edit .env with your API key(s)
# At least one API key is required
```
Edit `.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### Step 5: Run the Application
```bash
streamlit run app.py
```
The app will open in your browser at http://localhost:8501.

## Architecture
```text
RePLate/
├── app.py                    # Main Streamlit application
├── utils/
│   ├── __init__.py           # Package initialization & exports
│   ├── ai.py                 # AI API integration (Groq)
│   ├── prompts.py            # System prompt & prompt builders
│   └── parser.py             # JSON parsing, validation, scoring
├── .env.example              # Environment variable template
├── requirements.txt          # Python dependencies
├── Dockerfile                # Docker configuration
├── .dockerignore             # Docker ignore file
├── .github/                  # GitHub Actions CI/CD workflows
└── README.md                 # This file
```

### Data Flow
```text
User Input (Image/Text)       
       ▼
┌──────────────┐
│  utils/ai.py │──── Image Preprocessing (resize, compress)
│              │──── Prompt Construction (dietary, mode)
│              │──── API Call (Groq)
└──────┬───────┘       
       │ Raw AI Response       
       ▼
┌──────────────────┐
│ utils/parser.py  │──── JSON Extraction (4 strategies)
│                  │──── Schema Validation
│                  │──── Field Normalization
│                  │──── Score Calculation
└──────┬───────────┘       
       │ Validated Result Dict       
       ▼
┌──────────────┐
│   app.py     │──── Triage Dashboard Rendering
│              │──── Score Circle & Metrics
│              │──── Recipe Card Rendering
│              │──── Safety Banners
│              │──── Download Generation
└──────────────┘
```

### Key Design Decisions
- **Dual Model Support:** Users can switch between different Groq Llama 3 Vision models based on preference
- **Robust JSON Parsing:** 4-strategy extraction handles malformed AI responses gracefully
- **Always-Valid Output:** Parser always returns a complete result dict, never crashes on bad data
- **Image Preprocessing:** Automatic resize and compress for optimal API performance
- **Session State Persistence:** Results and history survive across Streamlit reruns

## AI Prompt Engineering
The system prompt makes the AI roleplay as:
*"An expert chef, food safety inspector, sustainability consultant, and waste reduction specialist"*

Key prompt strategies:
- **Structured Triage Methodology:** Step-by-step identification -> assessment -> categorization
- **Visual Freshness Indicators:** Explicit list of what to look for (wilting, discoloration, mold, etc.)
- **Strict JSON Schema:** Exact field names and types with example structure
- **Safety-First Rules:** Non-negotiable rules that prevent unsafe recommendations
- **Dietary Adaptation:** Dynamic prompt sections based on user's dietary restrictions
- **Temperature 0.4:** Optimized for consistent, structured output

## Deployment

### Streamlit Cloud
1. Push code to a GitHub repository
2. Go to share.streamlit.io
3. Connect your GitHub repo
4. Add your API keys in the Secrets section:
```toml
GROQ_API_KEY = "your_key_here"
```
5. Deploy!

### Docker (Optional)
```bash
docker build -t replate-app .
docker run -p 8501:8501 replate-app
```

## Future Improvements
-  Receipt Scanner — Scan grocery receipts to auto-track purchases
-  Push Notifications — Remind users when items are approaching expiry
-  Multi-Fridge Support — Manage multiple storage locations
-  Recipe Scaling — Adjust recipe servings dynamically
-  Nutritional Analysis — Calorie and macro breakdowns
-  Shopping List — Generate shopping lists based on what's missing
-  Community Recipes — Share rescue recipes with other users
-  Barcode Scanning — Scan product barcodes for exact expiry dates
-  PDF Export — Download recipe cards as beautifully formatted PDFs
-  Waste Tracking Dashboard — Long-term food waste analytics
-  Voice Input — "Hey RePLate, what's in my fridge?"
-  Offline Mode — On-device ML model for basic freshness detection

## Safety Disclaimer
AI cannot reliably determine food safety. Visual assessments are estimates only and cannot detect bacteria, toxins, or contamination. When in doubt, throw it out. This tool is for informational purposes only and does not replace proper food safety practices.

## License
MIT License — feel free to use, modify, and distribute.

## Acknowledgments
- Built with Streamlit
- Powered by Groq and Llama 3
- Inspired by the global fight against food waste

RePLate — Don't trash it. Triage it.
Made with love for a more sustainable future
