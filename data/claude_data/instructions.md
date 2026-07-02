# 📋 Agent Instructions — UI & Component Guidelines
**Agent:** `coding-agent-v2.1`
**Project:** DeliveryOS
**Scope:** All frontend components in `/src/components/**`
**Enforced Since:** 2025-01-15
**Last Reviewed:** 2025-03-08T16:00:00Z

---

> These instructions are **binding** for all code generated or modified by this agent. Deviations require explicit override flags and human approval.

---

## 1. RTL Support (Critical)

### Rule #1 — Full RTL Support Required

> **"כל הרכיבים חייבים לתמוך ב-RTL באופן מלא"**
> *("All components must support RTL fully")*

This is a **non-negotiable requirement** due to Hebrew being the primary locale.

**Checklist per component:**
- [ ] Uses `dir="auto"` or inherits from root `<html dir>`
- [ ] No hardcoded `margin-left` / `padding-left` (use logical properties)
- [ ] No hardcoded `text-align: left` (use `text-align: start`)
- [ ] Icons that imply direction (arrows, chevrons) must flip in RTL
- [ ] Flex/Grid layouts verified in both LTR and RTL

**Correct usage:**
```css
/* ✅ Logical properties — RTL safe */
.card {
  margin-inline-start: 1rem;   /* = margin-left in LTR, margin-right in RTL */
  padding-inline-end: 0.5rem;
  border-inline-start: 2px solid var(--color-primary);
}

/* ❌ Physical properties — RTL breaking */
.card {
  margin-left: 1rem;
  padding-right: 0.5rem;
}
```

**RTL icon flip utility (Tailwind):**
```jsx
// ✅ Agent-approved pattern for directional icons
<ChevronRight className="rtl:rotate-180 transition-transform" />
```

---

## 2. Styling Framework

### Rule #2 — Tailwind CSS Only

> **"שימוש ב-Tailwind CSS בלבד"**
> *("Use Tailwind CSS only")*

- ✅ Tailwind utility classes
- ✅ Tailwind `@apply` in component `.css` files (sparingly)
- ✅ CSS custom properties (`var(--color-primary)`) for theme tokens
- ❌ Inline `style={{}}` props — **prohibited** (except for dynamic values that cannot be expressed in Tailwind)
- ❌ CSS Modules — **prohibited**
- ❌ Styled Components / Emotion — **prohibited**
- ❌ Bootstrap, MUI, Chakra — **prohibited**

**Allowed exception for dynamic styles:**
```jsx
// ✅ Allowed — dynamic value not expressible in Tailwind
<div style={{ height: `${dynamicHeight}px` }}>

// ❌ Not allowed — static value that should be a Tailwind class
<div style={{ color: 'red' }}>
```

---

## 3. Component Architecture

### Rule #3 — Component Naming & Structure

All components must follow this structure:

```
/src/components/
  ├── {ComponentName}/
  │   ├── index.tsx          ← Main component
  │   ├── {ComponentName}.types.ts
  │   └── {ComponentName}.test.tsx
```

- Component names: `PascalCase`
- Files: `PascalCase` for components, `camelCase` for utilities
- All components must be typed with TypeScript — no `any` types

### Rule #4 — No Magic Numbers

All spacing, sizing, and color values must reference design tokens:

```tsx
// ✅ Correct
<div className="text-navy-800 p-4 rounded-lg">

// ❌ Incorrect
<div className="text-[#000080] p-[16px] rounded-[8px]">
```

---

## 4. Accessibility (a11y)

### Rule #5 — WCAG AA Minimum

- All interactive elements must have accessible labels (`aria-label` or visible text)
- Color contrast ratio: minimum 4.5:1 for normal text, 3:1 for large text
- All form inputs must have associated `<label>` elements
- Focus styles must be visible — do not use `outline: none` without a replacement

```jsx
// ✅ Correct
<button aria-label="סמן הזמנה כנמסרה">
  <CheckIcon />
</button>

// ❌ Incorrect
<button>
  <CheckIcon />
</button>
```

---

## 5. State Management

### Rule #6 — State Boundaries

| Scope               | Solution             |
|---------------------|----------------------|
| Local UI state      | `useState` / `useReducer` |
| Server state        | `React Query` (TanStack) |
| Global app state    | `Zustand`            |
| Form state          | `React Hook Form`    |

- Redux is **not permitted** in this project.
- Context API is permitted only for theme/locale — not for business logic.

---

## 6. Error Handling

### Rule #7 — Consistent Error UX

All async operations (API calls, DB queries) must:
1. Show a loading skeleton (not a spinner) while fetching
2. Display a localized error message on failure
3. Offer a retry action where applicable

```tsx
// ✅ Agent-approved async pattern
const { data, isLoading, isError, refetch } = useQuery({
  queryKey: ['orders'],
  queryFn: fetchOrders,
});

if (isLoading) return <OrdersSkeleton />;
if (isError) return <ErrorBanner onRetry={refetch} />;
```

---

## Agent Execution Log

```
[2025-03-08 16:00:00] INFO  Reviewing component guidelines for Sprint 4
[2025-03-08 16:00:12] INFO  RTL audit: 3 violations found in /src/components/OrderCard
[2025-03-08 16:00:13] WARN  OrderCard uses margin-left — flagged for refactor
[2025-03-08 16:01:55] INFO  Guidelines updated and committed to /docs/instructions.md
[2025-03-10 09:14:38] INFO  instructions.md written to /docs/instructions.md
```
