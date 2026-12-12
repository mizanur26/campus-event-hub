const banner = document.getElementById("status-banner");

function showStatus(message, isError = false) {
  banner.textContent = message;
  banner.className = `banner ${isError ? "error" : "success"}`;
}

async function apiRequest(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

async function refreshAll() {
  const [users, events, notifications, analytics] = await Promise.all([
    apiRequest("/api/users"),
    apiRequest("/api/events"),
    apiRequest("/api/notifications"),
    apiRequest("/api/analytics/dashboard"),
  ]);

  // Populate KPIs
  document.getElementById("kpi-events").textContent = analytics.total_events;
  document.getElementById("kpi-users").textContent = analytics.total_users;
  document.getElementById("kpi-registrations").textContent = analytics.total_confirmed_registrations;
  document.getElementById("kpi-revenue").textContent = analytics.total_revenue.toFixed(2);

  // Populate Organizer & Attendee dropdowns
  const orgSelect = document.getElementById("event-organizer");
  const userSelect = document.getElementById("booking-user");
  const organizers = users.filter((u) => u.role === "organizer" || u.role === "admin");

  orgSelect.innerHTML = organizers.length
    ? organizers.map((u) => `<option value="${u.id}">${u.name} (${u.role})</option>`).join("")
    : `<option value="">-- Register an organizer first --</option>`;

  userSelect.innerHTML = users.length
    ? users.map((u) => `<option value="${u.id}">${u.name} (${u.role})</option>`).join("")
    : `<option value="">-- Register a user first --</option>`;

  // Populate Event dropdown and list
  const eventSelect = document.getElementById("booking-event");
  eventSelect.innerHTML = events.length
    ? events.map((e) => `<option value="${e.id}">${e.title} (BDT ${e.base_price})</option>`).join("")
    : `<option value="">-- Publish an event first --</option>`;

  const eventsList = document.getElementById("events-list");
  eventsList.innerHTML = events.length
    ? events
        .map(
          (e) => `
        <div class="item-box" data-event-id="${e.id}">
          <strong>${e.title}</strong> — <span>${e.category}</span>
          <div class="item-meta">Venue: ${e.venue} | Seats: ${e.booked_seats}/${e.capacity} | Base: BDT ${e.base_price} | Status: ${e.status}</div>
        </div>`
        )
        .join("")
    : "No events published yet.";

  // Populate Notifications list
  const notifList = document.getElementById("notifications-list");
  notifList.innerHTML = notifications.length
    ? notifications
        .slice(0, 8)
        .map(
          (n) => `
        <div class="item-box">
          <strong>[${n.channel.toUpperCase()}]</strong> ${n.message}
        </div>`
        )
        .join("")
    : "No notifications dispatched yet.";
}

document.getElementById("user-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const user = await apiRequest("/api/users", {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("user-name").value.trim(),
        email: document.getElementById("user-email").value.trim(),
        role: document.getElementById("user-role").value,
        student_id: document.getElementById("user-student-id").value.trim() || null,
      }),
    });
    showStatus(`User registered: ${user.name} (ID #${user.id})`);
    e.target.reset();
    await refreshAll();
  } catch (err) {
    showStatus(err.message, true);
  }
});

document.getElementById("event-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const organizerId = Number(document.getElementById("event-organizer").value);
    if (!organizerId) {
      showStatus("Please register an organizer first.", true);
      return;
    }
    const ev = await apiRequest("/api/events", {
      method: "POST",
      body: JSON.stringify({
        title: document.getElementById("event-title").value.trim(),
        description: document.getElementById("event-description").value.trim(),
        category: document.getElementById("event-category").value.trim(),
        venue: document.getElementById("event-venue").value.trim(),
        event_date: "2026-12-25T10:00:00",
        capacity: Number(document.getElementById("event-capacity").value),
        base_price: Number(document.getElementById("event-price").value),
        organizer_id: organizerId,
      }),
    });
    showStatus(`Event published: ${ev.title} (ID #${ev.id})`);
    e.target.reset();
    await refreshAll();
  } catch (err) {
    showStatus(err.message, true);
  }
});

document.getElementById("booking-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const eventId = Number(document.getElementById("booking-event").value);
    const userId = Number(document.getElementById("booking-user").value);
    if (!eventId || !userId) {
      showStatus("Please select both an event and a user.", true);
      return;
    }
    const reg = await apiRequest("/api/registrations", {
      method: "POST",
      body: JSON.stringify({
        event_id: eventId,
        user_id: userId,
        ticket_type: document.getElementById("booking-ticket-type").value,
        pricing_strategy: document.getElementById("booking-strategy").value,
        quantity: Number(document.getElementById("booking-quantity").value),
        payment_provider: document.getElementById("booking-provider").value,
      }),
    });
    showStatus(`Booking ${reg.status.toUpperCase()}: ${reg.ticket_code} — BDT ${reg.final_price.toFixed(2)}`);
    await refreshAll();
  } catch (err) {
    showStatus(err.message, true);
  }
});

refreshAll();
