# Deploying to Vercel

This repository is configured for 1-click deployment on **Vercel** using Serverless Python Functions (`@vercel/python`) and static asset routing (`@vercel/static`).

---

## Files Configured for Vercel

1. **[vercel.json](file:///e:/lead_generation_anti/projects/lead%20generation%20platform/vercel.json)**: Directs `/api/*` requests to the Python serverless function and serves `/` static assets from `frontend/`.
2. **[api/index.py](file:///e:/lead_generation_anti/projects/lead%20generation%20platform/api/index.py)**: Vercel serverless function entrypoint exposing the FastAPI `app`.
3. **[requirements.txt](file:///e:/lead_generation_anti/projects/lead%20generation%20platform/requirements.txt)**: Python package dependencies installed by Vercel.

---

## Deployment Steps

### Option A: Deploy via Vercel CLI (Recommended)

1. Install Vercel CLI globally (if not already installed):
   ```bash
   npm install -g vercel
   ```

2. Navigate to your project directory:
   ```bash
   cd "projects/lead generation platform"
   ```

3. Deploy to Vercel:
   ```bash
   vercel
   ```
   Follow the prompts in your terminal. To deploy to production, run:
   ```bash
   vercel --prod
   ```

---

### Option B: Deploy via GitHub / Vercel Dashboard

1. Push this project repository to **GitHub**, **GitLab**, or **Bitbucket**.
2. Go to [vercel.com/new](https://vercel.com/new).
3. Import your repository.
4. Set Environment Variables in Vercel Dashboard:
   - `GEMINI_API_KEY`: Your Google Gemini API Key
   - `SMTP_HOST`: `smtp.gmail.com`
   - `SMTP_PORT`: `587`
   - `SMTP_USER`: Your Email
   - `SMTP_PASSWORD`: Your App Password
5. Click **Deploy**. Vercel will build and assign a live HTTPS URL (e.g. `https://your-project.vercel.app`).
