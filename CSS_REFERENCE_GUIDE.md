# 🎯 Quick CSS Reference - Dark → Light Theme Migration

## Color Mapping Table

Use this table as a quick reference for all color changes:

### Background & Surface Colors

| Usage | Old Value | New Value | Tailwind |
|-------|-----------|-----------|----------|
| **Body Background** | `#0a0a14` | `#f9fafb` | `bg-gray-50` |
| **Card/Container** | `#141428` | `#ffffff` | `bg-white` |
| **Section Background** | `#1a1a2e` | `#f3f4f6` | `bg-gray-100` |
| **Surface Default** | `#0f0f1a` | `#ffffff` | `surface-DEFAULT` |
| **Border** | `#2d2d50` | `#e5e7eb` | `border-gray-200` |

### Text Colors

| Usage | Old Value | New Value | Tailwind |
|-------|-----------|-----------|----------|
| **Heading** | `#e2e8f0` | `#1f2937` | `text-gray-900` |
| **Body Text** | `#e2e8f0` | `#1f2937` | `text-gray-700` |
| **Secondary Text** | `#94a3b8` | `#6b7280` | `text-gray-500` |
| **Muted Text** | `#475569` | `#9ca3af` | `text-gray-400` |
| **Subtle Hint** | `#64748b` | `#d1d5db` | `text-gray-300` |

### Interactive Colors

| Element | Old | New | Purpose |
|---------|-----|-----|---------|
| **Primary Button** | `#6366f1` → `#4f46e5` | `#4f46e5` → `#6366f1` | Brand action |
| **Hover State** | `#818cf8/80%` | `#f3f4f6` | Feedback |
| **Active State** | `#a5b4fc` | `#4f46e5` | Current section |
| **Focus Ring** | `rgba(99,102,241,0.2)` | `rgba(79,70,229,0.1)` | Keyboard nav |
| **Success** | `#22c55e` | `#22c55e` | Unchanged |
| **Warning** | `#f59e0b` | `#f59e0b` | Unchanged |
| **Error** | `#ef4444` | `#ef4444` | Unchanged |
| **Info** | `#38bdf8` | `#3b82f6` | Slightly adjusted |

---

## CSS Class Changes

### Body & Global

```css
/* OLD */
body {
  background: #0a0a14;
  color: #e2e8f0;
}

/* NEW */
body {
  background: #f9fafb;
  color: #1f2937;
}
```

### Scrollbar

```css
/* OLD */
::-webkit-scrollbar-track { background: #0f0f1a; }
::-webkit-scrollbar-thumb { background: #4f46e5; }

/* NEW */
::-webkit-scrollbar-track { background: #f3f4f6; }
::-webkit-scrollbar-thumb { background: #d1d5db; }
```

### Glassmorphism

```css
/* OLD */
.glass {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

/* NEW */
.glass {
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(229, 231, 235, 0.5);
}
```

### Cards

```css
/* OLD */
.card {
  background: #141428;
  border: 1px solid #2d2d50;
  box-shadow: 0 4px 24px rgba(0,0,0,0.4);
}

/* NEW */
.card {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
```

### Buttons

```css
/* OLD */
.btn-primary {
  background: linear-gradient(135deg, #6366f1, #4f46e5);
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.35);
}

/* NEW */
.btn-primary {
  background: linear-gradient(135deg, #4f46e5, #6366f1);
  box-shadow: 0 2px 8px rgba(79, 70, 229, 0.25);
}
```

### Inputs

```css
/* OLD */
.input {
  background: #0f0f1a;
  border: 1px solid #2d2d50;
  color: #e2e8f0;
}

/* NEW */
.input {
  background: #ffffff;
  border: 1.5px solid #e5e7eb;
  color: #1f2937;
}
```

### Badges

```css
/* OLD */
.badge-purple {
  background: rgba(99,102,241,0.15);
  color: #818cf8;
}

/* NEW */
.badge-purple {
  background: rgba(99,102,241,0.1);
  color: #4f46e5;
}
```

### Sidebar Navigation

```css
/* OLD */
.sidebar-item {
  color: #94a3b8;
}
.sidebar-item:hover {
  background: #6366f1/20%;
}
.sidebar-item.active {
  background: #6366f1/30%;
  color: #a5b4fc;
}

/* NEW */
.sidebar-item {
  color: #6b7280;
}
.sidebar-item:hover {
  background: #eef2ff; /* brand-50 */
}
.sidebar-item.active {
  background: #e0e7ff; /* brand-100 */
  color: #4f46e5;
}
```

---

## Tailwind Class Replacements

### Quick Find-Replace Guide

Use these patterns to update JSX files if needed:

| Old Pattern | New Pattern | Usage |
|------------|------------|-------|
| `bg-[#06060b]` | `bg-white` | Container background |
| `bg-[#141428]` | `bg-white` | Card background |
| `bg-[#070711]` | `bg-white` | Sidebar background |
| `border-[#2d2d50]` | `border-gray-200` | Borders |
| `text-slate-200` | `text-gray-900` | Body text |
| `text-slate-300` | `text-gray-700` | Secondary text |
| `text-slate-400` | `text-gray-600` | Muted text |
| `text-slate-500` | `text-gray-500` | Hints |
| `bg-brand-600/20` | `bg-brand-50` | Hover background |
| `bg-brand-600/30` | `bg-brand-100` | Active background |

---

## Shadow Reference

### Old Dark Theme Shadows
```css
.glow { box-shadow: 0 0 30px rgba(99, 102, 241, 0.3); }
.card { box-shadow: 0 4px 24px rgba(0,0,0,0.4); }
.btn-primary { box-shadow: 0 4px 15px rgba(99, 102, 241, 0.35); }
```

### New Light Theme Shadows
```css
.card { box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.06); }
.card:hover { box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); }
.btn-primary { box-shadow: 0 2px 8px rgba(79, 70, 229, 0.25); }
.input:focus { box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1); }
```

---

## Gradient Updates

### Text Gradients
```css
/* OLD */
background: linear-gradient(135deg, #818cf8 0%, #6366f1 50%, #a78bfa 100%);

/* NEW */
background: linear-gradient(135deg, #4f46e5 0%, #6366f1 50%, #7c3aed 100%);
```

### Button Gradients
```css
/* OLD */
background: linear-gradient(135deg, #6366f1, #4f46e5);

/* NEW */
background: linear-gradient(135deg, #4f46e5, #6366f1);
```

### Avatar Gradients (kept same)
```css
/* BOTH */
background: linear-gradient(135deg, #4f46e5, #7c3aed);
```

---

## Component-by-Component Changes

### Layout.tsx Changes
```tsx
// Main container
- <div className="flex ... bg-[#06060b]">
+ <div className="flex ... bg-white">

// Header
- border-[#2d2d50] bg-[rgba(255,255,255,0.02)] glass
+ border-gray-200 bg-white

// Header button
- w-9 h-9 rounded-xl glass glass-hover flex items-center justify-center
+ w-9 h-9 rounded-xl hover:bg-gray-100 flex items-center justify-center transition-colors

// Main content
- bg-[linear-gradient(180deg,#06060b,rgba(6,6,11,0.9))]
+ bg-gray-50
```

### Sidebar.tsx Changes
```tsx
// Sidebar container
- border-[#2d2d50] bg-[#070711]
+ border-gray-200 bg-white

// Logo section
- border-[#2d2d50]
+ border-gray-200
- text-white
+ text-gray-900

// Nav label
- text-slate-600
+ text-gray-400

// Nav items
- text-slate-200/300
+ text-gray-700/600
```

---

## Testing Checklist ✅

After applying changes, verify:

- [ ] **Sidebar** - White background, gray text, purple on hover/active
- [ ] **Header** - White background, dark text, clean borders
- [ ] **Cards** - White background, subtle shadows
- [ ] **Buttons** - Purple gradient, proper hover effect
- [ ] **Inputs** - White background, gray border, purple focus
- [ ] **Badges** - Light colored backgrounds with colored text
- [ ] **Text** - Dark gray on light backgrounds (readable)
- [ ] **Icons** - Gray color on light backgrounds
- [ ] **Links** - Purple color with underline option
- [ ] **Scrollbar** - Light theme scrollbar visible

---

## Common Mistakes to Avoid

❌ **Don't**:
- Mix old dark colors with new light colors
- Use `text-slate-*` with light backgrounds
- Forget to update border colors
- Leave old shadow classes

✅ **Do**:
- Use `text-gray-*` for light themes
- Use `bg-white` for main surfaces
- Update all border colors to `gray-200`
- Use subtle shadows only

---

## Additional Resources

- Tailwind Colors: https://tailwindcss.com/docs/customizing-colors
- Shadow Utilities: https://tailwindcss.com/docs/box-shadow
- Color Contrast: Check with WebAIM Contrast Checker

