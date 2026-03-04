# Frontend Development Setup

This directory contains the frontend code for the Job Portal application.

## NPM Setup & Usage

### Initial Setup

The frontend uses npm for dependency management. Dependencies are already installed, but if you need to reinstall:

```bash
cd frontend
npm install
```

### Available NPM Scripts

#### 1. **Build Assets** (One-time or after dependency updates)
```bash
npm run build
```
This copies Bootstrap and Bootstrap Icons from `node_modules` to `static/vendor/` directory.

#### 2. **Development with Live Reload** (Recommended)
```bash
npm run dev
```
This command:
- Starts Django backend server on `http://localhost:8000`
- Starts Browser-Sync proxy on `http://localhost:3000`
- **Auto-reloads** browser when you edit HTML, CSS, or JS files
- No need to manually refresh!

**Access the app at:** `http://localhost:3000` (auto-reload) or `http://localhost:8000` (Django direct)

#### 3. **Watch Mode Only** (if Django is already running)
```bash
npm run watch
```
Use this if you already have Django running in another terminal.

#### 4. **Setup** (First-time setup helper)
```bash
npm run setup
```
Builds all assets and shows you're ready to start development.

### Development Workflow

**Option 1: One Command (Recommended)**
```bash
# In frontend directory
npm run dev
```
Open browser to `http://localhost:3000` - changes auto-reload!

**Option 2: Separate Terminals**

Terminal 1 (Backend):
```bash
# In project root
python manage.py runserver
```

Terminal 2 (Frontend Watch):
```bash
# In frontend directory
npm run watch
```

### Dependencies

**Production:**
- `bootstrap@5.3.0` - UI framework
- `bootstrap-icons` - Icon library

**Development:**
- `browser-sync` - Live reload server
- `concurrently` - Run multiple commands
- `copyfiles` - Copy files from node_modules

### Directory Structure

```
frontend/
├── node_modules/        # npm packages (gitignored)
├── static/
│   ├── css/            # Custom CSS
│   ├── js/             # Custom JavaScript
│   └── vendor/         # Built from npm (Bootstrap, icons)
│       ├── css/
│       ├── js/
│       └── fonts/
├── templates/          # Django HTML templates
├── package.json        # npm configuration
└── README.md          # This file
```

### Benefits of This Setup

✅ **Local Dependencies** - No CDN reliance, works offline
✅ **Version Control** - Locked dependency versions
✅ **Live Reload** - See changes instantly without refresh
✅ **Easy Updates** - `npm update` to update packages
✅ **Professional Workflow** - Industry-standard frontend tooling

### Troubleshooting

**Build failed?**
```bash
# Recreate vendor directories
mkdir static\vendor\css static\vendor\js static\vendor\fonts
npm run build
```

**Live reload not working?**
- Make sure Django is running on port 8000
- Check if Browser-Sync is on port 3000
- Try `npm run watch` separately

**Need to reset?**
```bash
# Delete node_modules and reinstall
rm -rf node_modules
npm install
npm run build
```

## Without NPM (Alternative)

If you prefer not to use npm, the application still works with CDN links. Just revert the `base.html` template to use CDN URLs.

---

**Happy Coding! 🚀**
