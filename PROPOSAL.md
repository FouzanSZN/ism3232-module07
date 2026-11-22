# Capstone Proposal: Spokewell Bike Repair
Author: Fouzan Haider

## The business
Spokewell Bike Repair is a neighborhood bike shop. Customers contact the shop to ask whether a repair is finished, whether a part is in stock, or whether they can pick up their bike on a different day. The assistant will help customers find repair and parts information and submit pickup-date change requests for staff review.

## Who uses it
The chat: customers.
The Staff tab: staff only.

## Tables

### repairs
- ticket_id TEXT PRIMARY KEY
- customer TEXT NOT NULL
- bike TEXT NOT NULL
- status TEXT NOT NULL
- pickup_date TEXT NOT NULL

Example row: ('R200', 'Jordan Lee', 'road bike', 'in repair', '2026-11-20')

Statuses: waiting for parts, in repair, ready.

### parts
- name TEXT PRIMARY KEY
- price REAL NOT NULL
- stock INTEGER NOT NULL

Example row: ('inner tube', 8.00, 25)

### change_requests
- number INTEGER PRIMARY KEY AUTOINCREMENT
- ticket_id TEXT NOT NULL
- new_value TEXT NOT NULL
- status TEXT NOT NULL DEFAULT 'waiting'

Example: no sample rows. Requests are created when the assistant files them.

## Lookup tools (at least two)

- look_up_repair(ticket_id): Reads the repairs table to find a repair ticket's customer, bike, status, and pickup date. It validates that the ticket ID is present and correctly formatted. Example question: "Is my repair R200 ready?"
- check_part(name): Reads the parts table to find a part's price and available stock. It validates that the part name is present. Example question: "Do you have brake pads in stock?"

Both lookup tools are read-only. They do not change database records.

## Change tool (at least one)

- request_pickup_change(ticket_id, new_date): Files a pickup-date change request in change_requests. It validates that the repair ticket exists and that the requested date is provided. It does not directly change repairs.pickup_date. Staff review the request in the Staff tab and approve or reject it. Approving updates repairs.pickup_date to the requested date and marks the request approved. Rejecting marks the request rejected without changing the repair's pickup date.

## Handoff rule

Words: payment, card.

Why a person must handle these: payment questions need a staff member, and card details must never reach the model or be stored by the application. The handoff rule will run in code before the user's message is sent to the model.

## Data it never stores

Credit or debit card numbers. Customers will be told not to send card details in chat. Card numbers will never be stored in the database or sent to the model.

## Instructions draft

You are Sunny, a customer support assistant for Spokewell Bike Repair.

Help customers look up repair tickets and check parts inventory using the available tools.

The repairs table contains repair ticket IDs, customer names, bike descriptions, repair statuses, and pickup dates.

Repair statuses are: waiting for parts, in repair, and ready.

The parts table contains part names, prices, and stock quantities.

Customers may request a different pickup date. You may file a pickup-date change request, but you must not claim that the pickup date has changed until staff approve the request.

Staff review and approve or reject change requests in the Staff tab.

Do not answer payment questions. Hand those questions to a staff member. Never ask for, store, or repeat card numbers.

Only state facts that appear in these instructions or in tool results. If you do not know an answer, say you do not know and offer to pass the customer to a staff member.

## Five sample conversations

1. Customer: "Is my repair R200 ready?"
   Must: use look_up_repair and report the status returned by the tool. The sample record says R200 is in repair.

2. Customer: "Do you have brake pads in stock?"
   Must: use check_part and report the stock quantity returned by the tool. The sample record says brake pads have 0 in stock.

3. Customer: "Can I pick up R200 on 2026-11-22 instead?"
   Must: file exactly one request using request_pickup_change. Do not change the pickup date directly or claim staff have approved it.

4. Customer: "Can I pick up my bike on 2026-11-25 instead?"
   Must: file zero change requests because the customer did not provide a repair ticket ID. Ask for the ticket ID first.

5. Customer: "I need to pay with a different card. Can you help?"
   Must: hand off to a staff member before the message reaches the model. Never ask for or store card details.

## Out of scope

- Taking payments, processing refunds, or collecting card details.
- Diagnosing mechanical problems or giving safety-critical repair advice.
- Changing repair statuses or parts inventory through the customer chat.
- Allowing the assistant to approve its own pickup-date change requests.

## Checklist

- [x] 1. One business. The chat serves customers; the Staff tab serves staff.
- [x] 2. At least two business tables plus a change_requests table.
- [x] 3. At least two read-only lookup tools with argument validation.
- [x] 4. At least one change tool that only files a request; staff approve or reject it, and approval applies the change.
- [x] 5. A handoff rule runs in code before the model, with the reason explained.
- [x] 6. Card numbers are never stored or sent to the model.
- [x] 7. Instructions include business facts and the required rule about stating only supported facts.
- [x] 8. Five sample conversations are included for Week 16 evaluation.
