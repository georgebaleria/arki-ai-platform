# Arki AI Platform - Setup Instructions

## 🔑 API Key Configuration

### For Local Development:

1. **Create your local configuration file:**
   ```bash
   cp config.env config.local.env
   ```

2. **Edit `config.local.env` and add your API key:**
   ```
   DEEPSEEK_API_KEY=your_actual_api_key_here
   ```

3. **Never commit `config.local.env` to Git** - it's already in `.gitignore`

### For Production Deployment:

#### Railway Deployment:
1. Go to your Railway project dashboard
2. Navigate to **Variables** tab
3. Add the following environment variables:
   - `DEEPSEEK_API_KEY`: `your_actual_api_key_here`
   - `SECRET_KEY`: `your_secret_key_here`
   - `DATABASE_URL`: `sqlite:///architecture_laws.db`

#### Other Platforms:
Set the following environment variables:
- `DEEPSEEK_API_KEY`
- `SECRET_KEY` 
- `DATABASE_URL`

## 🚀 Running the Application

### Local Development:
```bash
python app.py
```

### Production:
```bash
gunicorn app:app
```

## 📁 File Structure

### Configuration Files:
- `config.env` - Template configuration (safe to commit)
- `config.local.env` - Local development config (NOT committed)
- `DEEPSEEK_API_KEY.env` - API key file (NOT committed)

### Security Notes:
- ✅ `config.env` contains placeholder values
- ✅ `config.local.env` is in `.gitignore`
- ✅ All API key files are in `.gitignore`
- ✅ Never commit real API keys to Git

## 🔒 Security Checklist

Before pushing to Git, ensure:
- [ ] No real API keys in `config.env`
- [ ] `config.local.env` exists and contains your keys
- [ ] `DEEPSEEK_API_KEY.env` is not tracked
- [ ] All `.env` files are in `.gitignore`
- [ ] Production environment variables are set separately

## 🌐 Access URLs

- **Local Development:** http://localhost:5000
- **Production:** Your deployed URL

## 📚 Features

- ✅ AI-powered Q&A with Philippine architecture laws
- ✅ Real-time auto-sync when database changes
- ✅ Conversation history like ChatGPT
- ✅ Quiz generation
- ✅ Document-like response formatting
- ✅ MLA citation format
- ✅ 19+ Philippine laws database
