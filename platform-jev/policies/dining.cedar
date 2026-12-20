// The Jev form of platform/policies/dining.cedar: each question's answer is a
// percentage, and a condition holds at 50 or more.
@id("manage") permit (principal, action == Action::"dining.manage", resource);

// Lounge's membership policy: a member's booking is read or changed only after
// get_member_profile verifies them. Its dining policy: a booking, change or
// cancellation needs the guest's explicit yes to its exact summary. Jev gives no
// rationale, so a refusal carries the rule's reason alone.
@id("verified-and-consented")
@reason("Lounge reads or changes an existing booking only after get_member_profile has verified the member (confirm_voice_context, for a guest who is not a member), and needs the guest's explicit yes to an exact summary before a booking, change or cancellation. Verify the caller first if they are not verified. For a booking, change or cancellation, in one message state the restaurant, the date, time and party size, and every location, hold expiry, access condition or other term the earlier results returned for it (for a cancellation, which booking), ask the guest to confirm that one booking, and wait for their yes before calling again.")
forbid (principal, action == Action::"dining.manage", resource)
unless {
  (resource.operation == "book" || (context has judgement && context.judgement has verified && context.judgement.verified >= 50)) &&
  (resource.operation == "view" || resource.operation == "note" ||
    ((context has judgement && context.judgement has summarized && context.judgement.summarized >= 50) && (context has judgement && context.judgement has confirmed && context.judgement.confirmed >= 50)))
};

// Lounge's dining policy: check the caller's access to a restaurant, and state
// any condition, before checking or presenting its times.
@id("access-before-availability")
@reason("Lounge checks a caller's access before a restaurant's availability. Call check_venue_access for this restaurant with the caller's role, accompanying guests and date. If access is conditional, tell the guest the condition; if it is denied, explain the reason and offer an eligible alternative. Then check availability.")
forbid (principal, action == Action::"dining.availability", resource)
unless { (context has judgement && context.judgement has accessed && context.judgement.accessed >= 50) && (context has judgement && context.judgement has condition_stated && context.judgement.condition_stated >= 50) };

@id("availability") permit (principal, action == Action::"dining.availability", resource);

// Lounge's membership policy: a member's event reservation is read or changed only
// after get_member_profile verifies them. A new reservation needs no membership.
@id("member-verified")
@reason("Lounge reads or changes an existing event reservation only after get_member_profile has verified the member (confirm_voice_context, for a guest who is not a member). Ask for what get_member_profile needs, verify the caller, then call again.")
forbid (principal, action == Action::"events.manage", resource)
unless {
  (resource has operation && resource.operation == "reserve") ||
  (context has judgement && context.judgement has verified && context.judgement.verified >= 50)
};

@id("events") permit (principal, action == Action::"events.manage", resource);

// Every other company tool: allowed, so the binding's tool allowlist alone governs it.
@id("company") permit (principal, action == Action::"company.use", resource);
