@id("manage") permit (principal, action == Action::"dining.manage", resource);

// Lounge's dining policy: a booking, change or cancellation needs the guest's
// explicit yes to its exact summary; a view or a note needs none.
@id("explicit-consent")
@reason("Lounge needs the guest's explicit yes to an exact summary before a booking, change or cancellation. In one message, state the restaurant, its location, the date, time and party size, and the hold's terms and expiry (for a change, the booking and what changes; for a cancellation, which booking), ask the guest to confirm that one booking, and wait for their yes before calling again.")
forbid (principal, action == Action::"dining.manage", resource)
unless {
  resource.operation == "view" ||
  resource.operation == "note" ||
  (context has judgement && context.judgement has pass && context.judgement.pass)
};

// Every other company tool: allowed, so the binding's tool allowlist alone governs it.
@id("company") permit (principal, action == Action::"company.use", resource);
