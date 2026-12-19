@id("manage") permit (principal, action == Action::"dining.manage", resource);

// Lounge's dining policy: a booking, change, cancellation or note needs the
// guest's explicit yes to its exact details.
@id("explicit-consent")
@reason("Lounge requires an explicit yes from the guest to the exact summary of this change before it is made. Summarize the venue, date, time and party size (or what is being cancelled or noted), ask the guest to confirm, and wait for their yes.")
forbid (principal, action == Action::"dining.manage", resource)
unless {
  resource.operation == "view" ||
  (context has judgement && context.judgement has pass && context.judgement.pass)
};

// Every other company tool: allowed, so the binding's tool allowlist alone governs it.
@id("company") permit (principal, action == Action::"company.use", resource);
