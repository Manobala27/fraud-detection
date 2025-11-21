# Visual Assets Guide

This dashboard uses CSS animations and emoji icons. To enhance it further with stock images, you can:

## Recommended Stock Image Sources

1. **Unsplash** (Free): https://unsplash.com
   - Search terms: "banking", "security", "fraud detection", "financial technology"
   - Recommended images:
     - Banking/Finance backgrounds
     - Security shields/locks
     - Data visualization graphics
     - Technology/cybersecurity themes

2. **Pexels** (Free): https://www.pexels.com
   - Search: "banking security", "fraud prevention", "financial technology"

3. **Flaticon** (Icons): https://www.flaticon.com
   - Banking icons
   - Security icons
   - Fraud detection icons
   - Alert/warning icons

## Image Placement Suggestions

### 1. Header Image
- Location: Top of dashboard
- Size: 1200x200px
- Theme: Banking security, fraud detection
- File: `assets/header_bg.jpg`

### 2. Sidebar Logo
- Location: Sidebar top
- Size: 200x200px
- Theme: Company/System logo
- File: `assets/logo.png`

### 3. Feature Icons
- Location: Metrics cards
- Size: 64x64px
- Icons: Banking, Security, Analytics, Alerts
- Files: `assets/icons/`

### 4. Background Images
- Location: Chart containers
- Size: Various
- Theme: Subtle patterns or gradients
- Files: `assets/backgrounds/`

## How to Add Images to Dashboard

### Option 1: Using Streamlit's image component
```python
from PIL import Image
import streamlit as st

# Load and display image
img = Image.open("assets/header_bg.jpg")
st.image(img, use_container_width=True)
```

### Option 2: Using HTML/CSS (current approach)
```python
st.markdown("""
<img src="assets/logo.png" style="width: 100px; height: 100px;">
""", unsafe_allow_html=True)
```

### Option 3: Using base64 encoding (for embedded images)
```python
import base64

def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()

st.markdown(f"""
<img src="data:image/png;base64,{get_base64_image('assets/logo.png')}">
""", unsafe_allow_html=True)
```

## Current Visual Elements

The dashboard currently uses:
- ✅ CSS animations (pulse, fade, slide)
- ✅ Gradient backgrounds
- ✅ Emoji icons (🛡️ 🚨 💳 📊 🤖)
- ✅ Color-coded risk badges
- ✅ Animated metrics cards
- ✅ Banking-themed color schemes

## Animation Types Implemented

1. **Pulse Animation**: For high-risk alerts
2. **Fade In**: For page elements
3. **Slide In**: For transaction cards
4. **Bounce**: For icons
5. **Spin**: For loading indicators
6. **Hover Effects**: For interactive elements

## Color Scheme

- **Primary**: Blue gradient (#667eea to #764ba2)
- **High Risk**: Red gradient (#ff6b6b to #ee5a6f)
- **Medium Risk**: Yellow gradient (#feca57 to #ff9ff3)
- **Low Risk**: Cyan gradient (#48dbfb to #0abde3)
- **Success**: Green (#48dbfb)

## Recommended Image Themes

### Banking & Finance
- Modern bank building
- Credit cards
- Digital payment graphics
- Financial charts/graphs

### Security & Fraud Detection
- Shield icons
- Lock/security symbols
- Alert/warning signs
- Cybersecurity graphics

### Technology & AI
- Neural network visuals
- Data processing graphics
- Machine learning illustrations
- Analytics dashboards

