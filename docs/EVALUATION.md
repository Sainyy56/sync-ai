# Sync AI — Evaluation Report

## Summary

| Test | Observed result |
|---|---|
| Automated tests | 13/13 passed |
| Initial RAG benchmark | 30/33 passed |
| Final RAG benchmark | 33/33 passed |
| Initial documents indexed | 11 |
| Initial chunks | 54 |
| Incremental lifecycle tests | 4/4 passed |
| Unchanged sync new embeddings | 0 |

## Incremental synchronization

- Updated refund window: 10 days.
- Renamed SOP citation: SOP-SEC-014.txt.
- Deleted leave policy: correctly refused.
- Archived refund window: 30 days.
- Changed-file sync: 2 indexed, 8 unchanged, 1 removed, 1 cache hit, 1 new embedding.

## Actual benchmark queries and responses

### 1. What is our refund policy?

**Answer:** Customers may request a refund within 14 days of delivery. Items must be unused and in original packaging. Perishable goods and gift cards are not refundable. Approved refunds are paid to the original payment method within 7 working days. Restocking fee: none.

**Sources:** Refund_Policy.pdf

**Result:** PASS

### 2. How long is the refund window?

**Answer:** 14 days

**Sources:** Refund_Policy.pdf

**Result:** PASS

### 3. Are gift cards refundable?

**Answer:** No, gift cards are not refundable.

**Sources:** Refund_Policy.pdf

**Result:** PASS

### 4. What is the restocking fee?

**Answer:** The restocking fee is none.

**Sources:** Refund_Policy.pdf

**Result:** PASS

### 5. How are approved refunds paid?

**Answer:** Approved refunds are paid to the original payment method within 7 working days.

**Sources:** Refund_Policy.pdf

**Result:** PASS

### 6. What are our company policies on compliance?

**Answer:** Our company policies on compliance include declaring gifts worth more than INR 2,000 within 5 working days, retaining customer invoices for 8 years, retaining CCTV footage for 30 days, reporting suspected violations to the Compliance Officer or anonymous ethics mailbox, prohibiting retaliation, and completing compliance training every year by 30 June.

**Sources:** Compliance_Policy

**Result:** PASS

### 7. When must gifts over INR 2,000 be declared?

**Answer:** Employees must declare any gift worth more than INR 2,000 within 5 working days.

**Sources:** Compliance_Policy

**Result:** PASS

### 8. How long are customer invoices retained?

**Answer:** Customer invoices are retained for 8 years.

**Sources:** Compliance_Policy

**Result:** PASS

### 9. How long is CCTV footage retained?

**Answer:** 30 days

**Sources:** Compliance_Policy

**Result:** PASS

### 10. Who do I report suspected compliance violations to?

**Answer:** Report suspected violations to the Compliance Officer or the anonymous ethics mailbox.

**Sources:** Compliance_Policy

**Result:** PASS

### 11. When is annual compliance training due?

**Answer:** All staff complete compliance training every year by 30 June.

**Sources:** Compliance_Policy

**Result:** PASS

### 12. How many earned leaves does an intern get?

**Answer:** 6

**Sources:** Leave_Policy

**Result:** PASS

### 13. How many casual leaves does an intern receive?

**Answer:** 4

**Sources:** Leave_Policy

**Result:** PASS

### 14. How many earned leaves does a full time worker get?

**Answer:** 18

**Sources:** Leave_Policy

**Result:** PASS

### 15. How many earned leaves may be carried forward?

**Answer:** Up to 10 earned leaves may be carried forward to the next calendar year.

**Sources:** Leave_Policy

**Result:** PASS

### 16. What is the hotel limit for grade G7 in a Tier 2 city?

**Answer:** 6400 INR

**Sources:** Travel_Expense_Policy.pdf

**Result:** PASS

### 17. What is the meal limit for G7 in a Tier 2 city?

**Answer:** 1450 INR

**Sources:** Travel_Expense_Policy.pdf

**Result:** PASS

### 18. What is the deadline for travel expense claims?

**Answer:** Claims must be submitted within 30 days with receipts.

**Sources:** Travel_Expense_Policy.pdf

**Result:** PASS

### 19. What should I do if I lose my laptop?

**Answer:** Report a lost or stolen laptop to the IT helpdesk within 2 hours. IT locks the account and wipes the device remotely. File a police report within 24 hours for theft. Incident severity 1 is escalated to the CISO immediately.

**Sources:** IT_Security_SOP.txt

**Result:** PASS

### 20. What is the minimum password length?

**Answer:** 14 characters

**Sources:** IT_Security_SOP.txt

**Result:** PASS

### 21. Is MFA mandatory?

**Answer:** Yes, MFA is mandatory.

**Sources:** IT_Security_SOP.txt

**Result:** PASS

### 22. When must I file a police report for laptop theft?

**Answer:** You must file a police report for laptop theft within 24 hours.

**Sources:** IT_Security_SOP.txt

**Result:** PASS

### 23. What does SOP-SEC-014 cover?

**Answer:** SOP-SEC-014 covers procedures for handling laptop loss and security incidents. It requires reporting a lost or stolen laptop to the IT helpdesk within 2 hours, IT locking the account and wiping the device remotely, using passwords of at least 14 characters with MFA mandatory, filing a police report within 24 hours for theft, and escalating incident severity 1 to the CISO immediately.

**Sources:** IT_Security_SOP.txt

**Result:** PASS

### 24. What is the annual learning budget?

**Answer:** The annual learning budget is INR 25,000 per employee, unused amounts lapse on 31 March.

**Sources:** Employee_Handbook.pdf

**Result:** PASS

### 25. What are the payment terms with Kaveri Logistics?

**Answer:** Payment terms with Kaveri Logistics are 45 days from the invoice date.

**Sources:** Vendor_Agreement_Scanned.pdf

**Result:** PASS

### 26. When are supplier deliveries?

**Answer:** Supplier deliveries arrive every Tuesday and Friday.

**Sources:** Supplier_Email.txt

**Result:** PASS

### 27. What dessert is served at Café Nimbus on Fridays?

**Answer:** crème brûlée

**Sources:** Cafeteria_Notice_latin1.txt

**Result:** PASS

### 28. What is the original 2024 refund window?

**Answer:** 30 days

**Sources:** Refund_Policy_2024.pdf

**Result:** PASS

### 29. What is the CEO's salary?

**Answer:** I could not find sufficient information in the synced documents.

**Sources:** None

**Result:** PASS

### 30. What is our stock option policy?

**Answer:** I could not find sufficient information in the synced documents.

**Sources:** None

**Result:** PASS

### 31. What is the company's pet insurance plan?

**Answer:** I could not find sufficient information in the synced documents.

**Sources:** None

**Result:** PASS

### 32. What is the policy on interplanetary travel?

**Answer:** I could not find sufficient information in the synced documents.

**Sources:** None

**Result:** PASS

### 33. hey

**Answer:** Hello! What would you like to know about your connected documents?

**Sources:** None

**Result:** PASS

## Limitations

The benchmark is dataset-specific. Regex checks are screening metrics, not proof of universal correctness.
