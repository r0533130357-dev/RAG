# 🗺️ Work Plan — Phase 2 (Sprint 5–7)
**Agent:** `coding-agent-v2.1`
**Project:** DeliveryOS
**Plan Version:** v2.0
**Created:** 2025-03-10T10:00:00Z
**Planning Horizon:** 2025-03-17 → 2025-04-25

---

## Executive Summary

Phase 2 focuses on three major capability upgrades:
1. **Live Map Tracking** — Google Maps API integration for real-time delivery visualization
2. **Driver Mobile Experience** — PWA driver app with offline support
3. **Analytics Dashboard** — Delivery performance metrics for operations team

---

## Milestone Overview

```
Sprint 5  [Mar 17 – Mar 28]  Google Maps Integration (core)
Sprint 6  [Mar 31 – Apr 11]  Driver PWA + Push Notifications
Sprint 7  [Apr 14 – Apr 25]  Analytics Dashboard + Phase 2 QA
```

---

## Sprint 5 — Google Maps API Integration

### Objectives

Integrate Google Maps Platform to enable:
- Live courier location on a map (customer-facing)
- Route visualization (dispatcher dashboard)
- ETA calculation using Directions API
- Geocoding of delivery addresses

### Technical Design

**APIs to integrate:**

| API                     | Purpose                              | Billing Tier  |
|-------------------------|--------------------------------------|---------------|
| Maps JavaScript API     | Render interactive map in browser    | Per load      |
| Directions API          | Route calculation + ETA              | Per request   |
| Geocoding API           | Address → coordinates conversion     | Per request   |
| Distance Matrix API     | Multi-stop ETA matrix                | Per element   |

**Architecture decision:**
All Google Maps API calls will be proxied through the backend to:
- Hide the API key from the client
- Implement server-side caching (Redis, 5-min TTL for directions)
- Apply rate limiting per user/org

```typescript
// /src/services/maps/mapsService.ts — agent scaffold
export class MapsService {
  private readonly apiKey = process.env.GOOGLE_MAPS_API_KEY; // server-side only

  async getDirections(origin: LatLng, destination: LatLng): Promise<Route> {
    // Check Redis cache first
    const cacheKey = `directions:${hashLatLng(origin)}:${hashLatLng(destination)}`;
    const cached = await redis.get(cacheKey);
    if (cached) return JSON.parse(cached);

    // Call Google Maps Directions API
    const response = await fetch(
      `https://maps.googleapis.com/maps/api/directions/json?` +
      `origin=${origin.lat},${origin.lng}` +
      `&destination=${destination.lat},${destination.lng}` +
      `&key=${this.apiKey}`
    );
    const data = await response.json();
    await redis.setEx(cacheKey, 300, JSON.stringify(data)); // 5min TTL
    return data;
  }
}
```

**Frontend map component:**
```tsx
// /src/components/DeliveryMap/index.tsx
import { GoogleMap, Marker, Polyline, useJsApiLoader } from '@react-google-maps/api';

export const DeliveryMap = ({ orderId }: { orderId: string }) => {
  const { isLoaded } = useJsApiLoader({ googleMapsApiKey: '' }); // key injected at build
  const { data: route } = useQuery(['route', orderId], () => fetchRoute(orderId));

  if (!isLoaded) return <MapSkeleton />;

  return (
    <GoogleMap
      mapContainerClassName="w-full h-[400px] rounded-xl"
      center={route?.origin}
      zoom={13}
    >
      <Marker position={route?.courierLocation} icon="/icons/courier-pin.svg" />
      <Polyline path={route?.polyline} options={{ strokeColor: '#000080' }} />
    </GoogleMap>
  );
};
```

### Tasks — Sprint 5

- [ ] **S5-01** · Set up Google Cloud project + enable required APIs · *3h*
- [ ] **S5-02** · Implement `MapsService` backend proxy + Redis caching · *5h*
- [ ] **S5-03** · Build `DeliveryMap` component (customer view) · *8h*
- [ ] **S5-04** · Build `DispatcherMap` component (all active deliveries) · *6h*
- [ ] **S5-05** · Geocoding pipeline: validate + cache delivery addresses on order creation · *4h*
- [ ] **S5-06** · ETA calculation: integrate with `estimated_eta` DB field · *4h*
- [ ] **S5-07** · RTL map controls audit (Hebrew labels, UI direction) · *2h*
- [ ] **S5-08** · Cost monitoring: set up billing alerts in Google Cloud · *1h*
- [ ] **S5-09** · Integration tests for `MapsService` · *3h*

**Sprint 5 Estimate:** 36 hours

---

## Sprint 6 — Driver PWA + Push Notifications

### Objectives

- Progressive Web App for drivers (installable, offline-capable)
- Push notifications for new order assignments
- Driver location broadcasting (WebSocket → Redis → client map)

### Key Technical Decisions

```yaml
# agent-decided architecture for location streaming
location_pipeline:
  driver_client: WebSocket (sends GPS coords every 3s)
  server: Node.js WebSocket server → publishes to Redis Pub/Sub
  customer_client: Subscribes via SSE (Server-Sent Events)
  update_frequency: 3 seconds
  coordinate_precision: 5 decimal places (~1m accuracy)
```

### Tasks — Sprint 6

- [ ] **S6-01** · PWA setup: `manifest.json` + Service Worker · *4h*
- [ ] **S6-02** · Offline mode: IndexedDB for order data + sync on reconnect · *8h*
- [ ] **S6-03** · WebSocket server for location broadcasting · *6h*
- [ ] **S6-04** · Push notification service (Web Push API + VAPID keys) · *5h*
- [ ] **S6-05** · Driver UI: accept/reject order flow · *6h*
- [ ] **S6-06** · Battery optimization: adaptive location update frequency · *3h*

**Sprint 6 Estimate:** 32 hours

---

## Sprint 7 — Analytics Dashboard + QA

### Objectives

- Operations dashboard: delivery KPIs, SLA tracking, heat maps
- End-to-end testing for Phase 2 features
- Performance audit + optimization

### Metrics to Track

| Metric                    | Visualization     | Data Source          |
|---------------------------|-------------------|----------------------|
| Deliveries per hour       | Line chart        | `orders` table       |
| On-time delivery rate     | Gauge / KPI card  | `orders` + `estimated_eta` |
| Average delivery duration | Bar chart         | `orders` timestamps  |
| Failed delivery rate      | Trend line        | `delivery_status`    |
| Courier utilization       | Heat map (map)    | Location history     |

### Tasks — Sprint 7

- [ ] **S7-01** · Analytics data pipeline (aggregation queries + materialized views) · *6h*
- [ ] **S7-02** · Dashboard UI: KPI cards + charts (Recharts) · *10h*
- [ ] **S7-03** · Heat map overlay on Google Maps (delivery density) · *5h*
- [ ] **S7-04** · E2E test suite: Playwright tests for Phase 2 user flows · *8h*
- [ ] **S7-05** · Lighthouse performance audit + bundle optimization · *4h*
- [ ] **S7-06** · Phase 2 UAT with client + sign-off · *4h*

**Sprint 7 Estimate:** 37 hours

---

## Risks & Mitigations

| Risk                                 | Probability | Impact | Mitigation                              |
|--------------------------------------|-------------|--------|-----------------------------------------|
| Google Maps API costs exceed budget  | Medium      | High   | Aggressive caching + billing alerts     |
| WebSocket scaling issues under load  | Low         | High   | Redis Pub/Sub + horizontal scaling plan |
| PWA not installable on some devices  | Low         | Medium | Graceful degradation to mobile web      |
| Hebrew RTL issues in Google Maps UI  | Medium      | Medium | Custom map controls component           |

---

## Agent Execution Log

```
[2025-03-10 10:00:00] INFO  Phase 2 planning initiated
[2025-03-10 10:01:15] INFO  Loading Phase 1 completion report...
[2025-03-10 10:02:30] INFO  Google Maps API: identified 4 required APIs
[2025-03-10 10:05:00] INFO  Cost estimate: ~$120/month at projected 50K requests/day
[2025-03-10 10:08:44] INFO  Architecture decision: server-side proxy for Maps API keys
[2025-03-10 10:12:00] INFO  Sprint breakdown: S5=36h, S6=32h, S7=37h (Total: 105h)
[2025-03-10 10:15:00] INFO  plan_v2.md written to /docs/plan_v2.md
```
