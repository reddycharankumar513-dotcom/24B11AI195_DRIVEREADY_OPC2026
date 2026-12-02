# Sweet Crumbs Home Bakery — role cards

| Field | Sales & Support | Marketing | Operations |
|---|---|---|---|
| Job | Answer customer questions and collect complete orders | Draft Instagram posts and offers from owner instructions | Record approved orders and create invoices |
| Tools | get_price, is_open, search_faq; structured order checker | Groq LLM; no publishing tools | validated_order, save_order through operation_update |
| Reads | message, done, menu and FAQs | message, done | order, approved, done |
| Writes | reply, order (only when complete), done | post, reply, done | invoice, reply, done; data/orders.csv |
| Approval | No approval to answer questions; owner must approve order | Owner reviews draft before manual publication | Explicit owner approval required before any write |
| Never | Guess prices, invent missing details, confirm or save an unapproved order | Invent discounts or publish automatically | Save rejected orders, change menu prices, process twice in the same request |

Supervisor: reads message, done, order and approved; writes next only. Code rules route an order to owner_approval before operations. The owner gate writes approved; decline writes reply. The CLI represents a trusted local owner session, not authenticated customer access.
