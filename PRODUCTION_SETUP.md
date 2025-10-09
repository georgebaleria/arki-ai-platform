# Production Setup Guide

## Security Notice
**IMPORTANT**: Never commit API keys to Git repositories. This guide shows how to securely configure production environments.

## Railway Deployment Setup

### 1. Set Environment Variables in Railway Dashboard

Go to your Railway project dashboard and add these environment variables:

```
DEEPSEEK_API_KEY=your_actual_deepseek_api_key_here
FLASK_ENV=production
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///architecture_laws.db
```

### 2. Steps to Configure:

1. **Login to Railway Dashboard**
   - Go to https://railway.app
   - Navigate to your project

2. **Add Environment Variables**
   - Click on your service
   - Go to "Variables" tab
   - Add each environment variable listed above
   - Use your actual DeepSeek API key (starts with `sk-`)

3. **Redeploy**
   - Railway will automatically redeploy when you add environment variables
   - Or manually trigger a redeploy from the dashboard

### 3. Local Development

For local development, create a `config.local.env` file (this file is ignored by Git):

```
DEEPSEEK_API_KEY=your_actual_deepseek_api_key_here
FLASK_ENV=development
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///architecture_laws.db
```

## Security Best Practices

1. **Never commit API keys** to version control
2. **Use environment variables** for all sensitive configuration
3. **Regenerate API keys** if they are accidentally exposed
4. **Use different API keys** for development and production
5. **Monitor API usage** regularly

## Troubleshooting

If the AI chat is not working in production:

1. Check that environment variables are set in Railway dashboard
2. Verify the API key is valid and has sufficient credits
3. Check Railway deployment logs for errors
4. Ensure the API key starts with `sk-`

## API Key Security

If your API key was exposed:
1. **Immediately regenerate** the API key in DeepSeek dashboard
2. **Update** the environment variable in Railway
3. **Monitor** API usage for unauthorized access
4. **Review** Git history to ensure no other secrets were exposed
