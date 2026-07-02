# 🔐 Security Notes — DeliveryOS
**Agent:** `coding-agent-v2.1`
**Classification:** `INTERNAL — SENSITIVE`
**Last Updated:** 2025-03-09T13:45:00Z
**Reviewed By:** Security Agent + Human Lead

---

> ⚠️ This document contains sensitive architectural decisions. Do not expose contents to client-facing LLM prompts or public repositories.

---

## 1. Authentication Component — HIGH SENSITIVITY

### 🔴 Sensitivity Classification: CRITICAL

The Auth subsystem (`/src/services/auth/`) is designated as a **high-sensitivity component**. This designation means:

- Code in this module requires **dual review** (agent + human)
- No automated refactoring without explicit approval
- All changes must be logged in this document
- The agent will **never auto-merge** PRs touching this module

**Affected files:**
```
/src/services/auth/
  ├── authService.ts        🔴 CRITICAL
  ├── tokenManager.ts       🔴 CRITICAL
  ├── refreshHandler.ts     🔴 CRITICAL
  ├── middleware/authGuard.ts 🟠 HIGH
  └── utils/jwtHelper.ts    🟠 HIGH
```

---

## 2. JWT Token Policy

### 2.1 Technical Constraint: Short-Lived Access Tokens

> **Constraint:** JWT Access Tokens must have a maximum TTL of **15 minutes**.

This is a hard technical limit enforced at the token generation layer. Tokens with TTL > 15 minutes will be rejected by the `tokenManager` validation logic.

**Rationale:**
- Limits the exposure window if a token is intercepted
- Mitigates risk from XSS-based token theft
- Required by the client's security compliance checklist (ISO 27001 alignment)

**Token configuration:**
```typescript
// /src/services/auth/tokenManager.ts — agent-enforced
export const TOKEN_CONFIG = {
  accessToken: {
    expiresIn: '15m',      // ← HARD LIMIT — do not increase
    algorithm: 'RS256',    // Asymmetric — private key signs, public key verifies
  },
  refreshToken: {
    expiresIn: '7d',       // Stored in httpOnly cookie
    rotationEnabled: true, // Single-use refresh tokens
  },
} as const;
```

> ⛔ **Agent Constraint:** Any code change that sets `expiresIn` to a value greater than `15m` for access tokens will be **automatically reverted** by the agent on next review cycle.

### 2.2 Token Storage Rules

| Token Type    | Storage Location       | Reason                              |
|---------------|------------------------|-------------------------------------|
| Access Token  | Memory only (JS var)   | Not persisted — minimizes XSS risk  |
| Refresh Token | `httpOnly` cookie      | Inaccessible to JS                  |

- ❌ `localStorage` for any token — **strictly prohibited**
- ❌ `sessionStorage` for access tokens — **prohibited**
- ❌ Sending tokens as URL parameters — **prohibited**

### 2.3 Refresh Token Rotation

```typescript
// Rotation flow — enforced by agent
async function handleRefresh(oldRefreshToken: string) {
  // 1. Validate old refresh token
  // 2. Issue new access token (15min TTL)
  // 3. Issue new refresh token (invalidates old one — single use)
  // 4. If old refresh token is reused → revoke ALL user tokens (theft detection)
}
```

---

## 3. Known Vulnerabilities — Tracked

| ID     | Severity | Description                         | Status        | Deadline   |
|--------|----------|-------------------------------------|---------------|------------|
| SEC-01 | 🟠 HIGH  | Rate limiting missing on `/auth/login` | In Progress | 2025-03-20 |
| SEC-02 | 🟡 MED   | CORS policy too permissive in dev config | Open      | 2025-03-25 |
| SEC-03 | 🟡 MED   | No account lockout after failed attempts | Open      | 2025-03-25 |
| SEC-04 | 🟢 LOW   | Missing `Referrer-Policy` header    | Backlog       | Sprint 5   |

> **Agent Action on SEC-01:** Rate limiting middleware (`express-rate-limit`) has been scaffolded at `/src/middleware/rateLimiter.ts` — pending human review before activation.

---

## 4. Secrets Management

- All secrets stored in AWS Secrets Manager — never in `.env` files committed to repo
- `.env.local` permitted only for local development, listed in `.gitignore`
- JWT private key: rotated every 90 days (next rotation: 2025-05-01)
- DB credentials: rotated every 30 days via automated pipeline

```bash
# Agent verification check (runs daily)
$ git secrets --scan
[AGENT] No secrets detected in staged files ✅
```

---

## 5. Auth Component Change History

| Date       | Change                              | Author               | Approved By   |
|------------|-------------------------------------|----------------------|---------------|
| 2025-01-20 | Initial JWT implementation          | `coding-agent-v2.0`  | @human-lead   |
| 2025-02-05 | Added refresh token rotation        | `coding-agent-v2.1`  | @human-lead   |
| 2025-02-18 | Switched from HS256 to RS256        | `coding-agent-v2.1`  | @security-team|
| 2025-03-09 | Hardened token TTL enforcement      | `coding-agent-v2.1`  | Pending ⏳    |

---

## Agent Execution Log

```
[2025-03-09 13:30:00] INFO  Security audit initiated for Sprint 4
[2025-03-09 13:31:05] WARN  SEC-01: /auth/login has no rate limiting — flagged
[2025-03-09 13:31:06] WARN  SEC-02: CORS allows wildcard in dev — flagged
[2025-03-09 13:35:44] INFO  TOKEN_CONFIG hardened: expiresIn capped at 15m
[2025-03-09 13:40:00] INFO  Refresh token rotation: single-use enforcement added
[2025-03-09 13:45:00] INFO  security_notes.md written to /docs/security_notes.md
```
