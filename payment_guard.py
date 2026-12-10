import re
from database import get_db_pool

async def process_incoming_sms(sender: str, message: str):
    """
    Example SMS: "You have received 25,000 RWF from 0788123456 Aline. Ref: SUB-ZURI-456"
    """
    db_pool = await get_db_pool()
    
    # 1. Extract Data using Regex
    amount_match = re.search(r'([\d,]+)\s*RWF', message)
    phone_match = re.search(r'from\s*(0788\d{6})', message)
    ref_match = re.search(r'(SUB-\w+)', message)

    if not amount_match or not phone_match:
        return {"status": "error", "message": "Could not parse SMS format"}

    amount = int(amount_match.group(1).replace(',', ''))
    phone = phone_match.group(1)
    ref_code = ref_match.group(1) if ref_match else "NO-REF"

    async with db_pool.acquire() as conn:
        # 2. Check if this SMS was already processed (deduplication)
        exists = await conn.fetchrow("SELECT id FROM sms_inbox WHERE txn_id = $1", ref_code)
        if exists:
            return {"status": "ignored", "message": "Duplicate SMS"}

        # 3. Save to SMS Inbox
        await conn.execute(
            "INSERT INTO sms_inbox (txn_id, raw_body, source, parsed_amount, parsed_phone, parsed_ref_code) VALUES ($1, $2, 'mtn', $3, $4, $5)",
            ref_code, message, amount, phone, ref_code
        )

        # 4. Match to Business by Phone
        business = await conn.fetchrow("SELECT id, plan_price_rwf FROM businesses WHERE owner_phone = $1", phone)
        
        if business:
            if amount >= business['plan_price_rwf']:
                # Mark as PAID and UNPAUSE
                await conn.execute("UPDATE businesses SET status = 'active', next_due_at = NOW() + INTERVAL '30 days' WHERE id = $1", business['id'])
                return {"status": "success", "action": "Business Unpaused", "business_id": str(business['id'])}
            else:
                # Partial payment
                return {"status": "partial", "action": "Amount too low"}
        
        return {"status": "unmatched", "message": "Phone number not linked to any business"}
