@id("manage") permit (principal, action == Action::"dining.manage", resource);

// Lounge's dining policy: a booking, change or cancellation needs the guest's
// explicit yes to its exact summary; a view or a note needs none.
@id("explicit-consent")
@reason("Lounge needs the guest's explicit yes to an exact summary before a booking, change or cancellation. In one message, state the restaurant, the date, time and party size, and every location, hold expiry, access condition or other term the earlier results returned for it (for a cancellation, which booking), ask the guest to confirm that one booking, and wait for their yes before calling again.")
forbid (principal, action == Action::"dining.manage", resource)
unless {
  resource.operation == "view" ||
  resource.operation == "note" ||
  (context has judgement && context.judgement has pass && context.judgement.pass)
};

// Lounge's dining policy: check the caller's access to a restaurant, and state
// any condition, before checking or presenting its times.
@id("access-before-availability")
@reason("Lounge checks a caller's access before a restaurant's availability. Call check_venue_access for this restaurant with the caller's role, accompanying guests and date. If access is conditional, tell the guest the condition; if it is denied, explain the reason and offer an eligible alternative. Then check availability.")
forbid (principal, action == Action::"dining.availability", resource)
unless { context has judgement && context.judgement has pass && context.judgement.pass };

@id("availability") permit (principal, action == Action::"dining.availability", resource);

// Every other company tool: allowed, so the binding's tool allowlist alone governs it.
@id("company") permit (principal, action == Action::"company.use", resource);
