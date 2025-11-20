# gemini-commit-engine

A simple tool that generates a clean, single-line commit message from your `git diff` using Gemini.  
It includes a PowerShell function (`cmt`) that runs your Python script, extracts the generated commit command, and copies it directly to your clipboard.

---

## 🚀 Features
- Reads the current project's `git diff`
- Sends diff to Gemini via your Python script
- Extracts the final `git commit -m "..."` command
- Copies it straight to your clipboard
- Fast + lightweight workflow improvement

---

## 📁 Project Structure
```
/git-smart-commit
│
├── gemini_cmt.py        # Python script calling Gemini API
├── README.md            # This file
└── setup.ps1            # Optional PowerShell setup script (if added)
```

---

## ⚙️ Requirements
- Python 3.8+
- Git
- PowerShell
- Gemini API key
- `requests` Python package

Install dependency:
```
pip install requests
```

---

## 🛠 Setup Instructions

### 1. Save your Python file
Place your script at:
```
C:\Users\tejas.tejale\Desktop\gemini_cmt.py
```

### 2. Create your PowerShell profile
```
New-Item -Path $PROFILE -ItemType File -Force
notepad $PROFILE
```

### 3. Add the `cmt` function
Paste:
```
function cmt {
    $scriptPath = "C:\\Users\\tejas.tejale\\Desktop\\gemini_cmt.py"

    if (-not (Test-Path $scriptPath)) {
        Write-Host "Script not found at $scriptPath"
        return
    }

    $result = python $scriptPath 2>&1
    $commitLine = ($result -split "`n" | Where-Object { $_ -match "^git commit -m" })

    if (-not $commitLine) {
        Write-Host "Could not find commit line"
        return
    }

    $commitLine | Set-Clipboard
    Write-Host "Copied commit command:"
    Write-Host $commitLine
}
```

Reload:
```
. $PROFILE
```

---

## 🧪 Usage
Inside any Git project:
```
cmt
```

Then just **paste** to execute the commit:
```
git commit -m "Generated commit message"
```

---

## 🐞 Troubleshooting

### Profile won’t load:
```
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Script not found:
Check the `$scriptPath`.

### No commit line found:
Ensure your Python script prints:
```
git commit -m
```

---

## 📜 License
MIT License
