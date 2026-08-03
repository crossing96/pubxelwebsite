---
title: Version 1.0.3 (latest)
date: 2026-07-05
---
Download the latest version of the App.
### **Installer for Windows**
<div style="display: inline-block; text-align: left; margin-top: 0;">
  <a href="https://github.com/crossing96/Pub-Xel/releases/latest/download/Pub-Xel_Installer.exe" style="margin: 0;">
    <img src="/windowsdownload.png" alt="Download Pub-Xel Installer" style="width:200px;height:auto;">
  </a>
</div>

### **Download source code**
[Download Pub-Xel source code of current version on GitHub.](https://github.com/crossing96/Pub-Xel/releases/latest)

### **Recent Patch Notes**
#### v1.0.3
Features:
- 2025 impact factor (released 2026) is supported; older impact-factor years still work
- Pub-Xel Wiki — open it from the app **About** menu, or at https://github.com/crossing96/Pub-Xel/wiki
- **Recent worksheets** menu — reopen recent worksheets directly from Pub-Xel
- Smarter clipboard handling — reads PMIDs, PDF files, and PubMed links
- Google Drive and OneDrive paths can be added as secondary libraries
- PubMed article metadata is cached locally for better performance
- More worksheet columns, with improved column customization
- Create a worksheet from the Inspect window

Changes:
- More reliable search of subfolders in the main library

#### v1.0.2
Features:
- 2024 impact factor is available. Make a new Worksheet, or add Excel column `IF2024` to an existing worksheet to import the new impact factor
- Journal quartile support. Add Excel column `Q2022`, `Q2023`, or `Q2024` to obtain the journal’s largest quartile among its categories
- Hotkey to open PubMed from copied PMIDs (default `Alt+Shift+P`; customizable in Preferences)
- Option to run Pub-Xel on startup (can be enabled when installing/updating)
- Window to help users customize their Excel worksheets
- Confirmation window after saving settings and exiting
- PMID to Excel citation style

Bug fixes:
- Inconsistencies in file export folder names
- “Export selected files” in the Inspect window not working as intended
- File names containing characters such as `(` not opening
- DOI not being imported properly
