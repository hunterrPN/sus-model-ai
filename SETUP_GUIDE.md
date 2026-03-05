# Sustainable AI Models - Setup Guide

This guide will help you set up and run the Sustainable AI Models application.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A Google Gemini API key

---

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- `google-genai>=1.0` - Google Gemini API client
- `python-dotenv>=1.0` - Environment variable management
- `pydantic>=2.0` - Data validation

---

## Step 2: Get Your Gemini API Key

1. **Visit the Google AI Studio:**
   - Go to https://ai.google.dev/
   - Click "Get API Key" or "Create API Key"

2. **Create/Select a Project:**
   - Create a new Google Cloud project or select an existing one
   - Enable the Generative AI API

3. **Generate API Key:**
   - Create an API key (no authentication required for free tier)
   - Copy your API key to clipboard

---

## Step 3: Configure Environment Variables

1. **Edit the `.env` file** in the project root:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

2. **Replace `your_api_key_here`** with your actual API key from Step 2

3. **Save the file**

### Example `.env` file:
```
# Gemini API Configuration
GEMINI_API_KEY=AIzaSyDxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Optional: Configure model preference
GEMINI_MODEL=gemini-1.5-flash

# Optional: Configure API parameters
GEMINI_TEMPERATURE=0.4
GEMINI_TOP_P=0.95
GEMINI_MAX_TOKENS=1024
```

⚠️ **IMPORTANT:** Never commit `.env` to version control! It's already in `.gitignore`.

---

## Step 4: Run the Application

```bash
python main.py
```

### Expected Output:
```
INFO:__main__:Starting Sustainable AI Models Application...
INFO:__main__:============================================================
INFO:__main__:MODULE 1 - PRODUCT AUTO TAGGER
INFO:__main__:============================================================
INFO:module1_auto_tagger:Generating tags for product...
INFO:__main__:============================================================
INFO:__main__:MODULE 3 - IMPACT REPORT GENERATOR
INFO:__main__:============================================================

============================================================
ANALYSIS RESULTS
============================================================

📦 PRODUCT TAGGING
...
```

---

## Troubleshooting

### Error: "GEMINI_API_KEY not found"
**Solution:** Make sure:
- The `.env` file exists in the project root
- `GEMINI_API_KEY=your_actual_key` is present
- No extra spaces before/after the key
- You've replaced the placeholder with your real key

### Error: "Failed to initialize Gemini client"
**Solution:**
- Verify your API key is valid
- Check your internet connection
- Ensure the Generative AI API is enabled in your Google Cloud project

### Error: "Failed to parse JSON response"
**Solution:**
- The AI model returned invalid JSON
- Try running again (API responses can vary)
- Check that: your prompt is clear and your API quota isn't exceeded

---

## Project Structure

```
sus-ai-model/
├── main.py                      # Entry point
├── module1_auto_tagger.py       # Product categorization module
├── module3_impact_report.py     # Environmental impact calculator
├── requirements.txt             # Python dependencies
├── .env                         # API keys (gitignored)
├── SETUP_GUIDE.md              # This file
└── utils/
    ├── gemini_client.py        # Gemini API wrapper
    └── __pycache__/
```

### Module Descriptions

**`module1_auto_tagger.py`**
- Automatically categorizes eco-friendly products
- Generates SEO tags
- Identifies sustainability filters
- Uses: Product name + description

**`module3_impact_report.py`**
- Calculates environmental impact metrics
- Estimates plastic saved (kg)
- Estimates carbon avoided (kg CO₂e)
- Generates customer-friendly impact messages
- Uses: Order items list with quantities

**`utils/gemini_client.py`**
- Wrapper around Google Gemini API
- Handles authentication
- Manages API configuration
- Provides content generation function

---

## Configuration Options

You can customize API behavior by setting environment variables in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | (required) | Your Google Gemini API key |
| `GEMINI_MODEL` | gemini-1.5-flash | Model to use (flash=fast, pro=powerful) |
| `GEMINI_TEMPERATURE` | 0.4 | Randomness (0.0=deterministic, 2.0=creative) |
| `GEMINI_TOP_P` | 0.95 | Diversity sampling parameter |
| `GEMINI_MAX_TOKENS` | 1024 | Maximum response length |

---

## API Rate Limits (Free Tier)

- **Requests per minute:** 60
- **Requests per day:** 1,500
- **Daily text generation limit:** 1 million tokens

For production use, consider upgrading to a paid plan.

---

## Next Steps

1. ✅ Install dependencies
2. ✅ Get Gemini API key
3. ✅ Configure `.env` file
4. ✅ Run `python main.py`
5. Test with your own product data

---

## Support

- **Google AI Documentation:** https://ai.google.dev/documentation
- **Pydantic Documentation:** https://docs.pydantic.dev/
- **GitHub Issues:** Check the project repository

---

## License

This project is provided as-is for educational and commercial use.
