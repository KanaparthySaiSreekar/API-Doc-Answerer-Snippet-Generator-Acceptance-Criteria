# Quick Start Guide

This guide will get you up and running with the API Documentation Q&A System in 5 minutes.

## Prerequisites

- Python 3.9+ installed
- Node.js 18+ installed
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## Quick Start (macOS/Linux)

### 1. Set up your OpenAI API key

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```

### 2. Start the backend (Terminal 1)

```bash
chmod +x start-backend.sh
./start-backend.sh
```

Wait for "Application startup complete" message.

### 3. Start the frontend (Terminal 2)

```bash
chmod +x start-frontend.sh
./start-frontend.sh
```

### 4. Open the application

Visit http://localhost:3000 in your browser.

## Quick Start (Windows)

### 1. Set up your OpenAI API key

```powershell
cd backend
copy .env.example .env
```

Edit `backend\.env` in Notepad and add your OpenAI API key.

### 2. Start the backend

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 3. Start the frontend (new terminal)

```powershell
cd frontend
npm install
npm run dev
```

### 4. Open the application

Visit http://localhost:3000 in your browser.

## First Steps

### 1. Upload Sample Documentation

1. Click the "Documents" button
2. Click "Choose File" and select `sample_docs/invoice_api.yaml`
3. Title: "Invoice API"
4. Type: "OpenAPI Specification"
5. Click "Upload Document"

Repeat for `sample_docs/authentication.md` (type: Markdown Documentation)

### 2. Ask Your First Question

Type in the search box:
```
How do I create an invoice?
```

Click "Ask" and wait 2-5 seconds.

### 3. Explore Results

You'll see:
- A clear answer with context
- Citations to documentation sections
- Code examples in cURL, Python, and JavaScript
- Copy buttons for easy code reuse

### 4. View History

Click "History" to see all your previous questions and answers.

## Troubleshooting

**Backend won't start?**
- Make sure you added your OpenAI API key to `backend/.env`
- Check that port 8000 is not in use

**Frontend won't start?**
- Make sure backend is running first
- Try deleting `node_modules` and running `npm install` again

**"No documents available" error?**
- Upload at least one document first using the Documents panel

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out the [API documentation](http://localhost:8000/docs)
- Run the [smoke tests](README.md#testing)
- Try asking different questions!

## Common Questions

**Q: How much does it cost?**
A: The system uses OpenAI's API. Typical queries cost $0.01-0.05 depending on document size and complexity.

**Q: Can I use my own documents?**
A: Yes! Upload any OpenAPI specification (YAML/JSON) or Markdown file.

**Q: What if the answer isn't accurate?**
A: The system only uses information from your uploaded documents. Make sure your documentation is complete and accurate.

**Q: Can I use a different LLM?**
A: Currently OpenAI only, but the architecture supports other providers with minor modifications.

## Support

Need help? Check the [README](README.md) or open an issue on GitHub.
