import json
from typing import List
from app.models.schemas import Account, SignalItem, IntentScore, OutboundSequence
from app.services.llm_service import LLMService

class OutboundGenerator:
    @staticmethod
    def generate_sequence(account: Account, signals: List[SignalItem], score: IntentScore) -> OutboundSequence:
        """
        Layer 4: Activate - Personalized Outbound Sequence Generation
        Generates 1 LinkedIn Connection/InMail message + 1 Follow-up Email sequence.
        Grounded in exact captured signals.
        """
        # Select the highest impact signal as anchor
        anchor_signal = max(signals, key=lambda s: s.confidence_score * s.weight) if signals else None
        anchor_title = anchor_signal.title if anchor_signal else "Post-purchase logistics optimization"
        anchor_cat = anchor_signal.category if anchor_signal else "General"
        anchor_source = anchor_signal.source_name if anchor_signal else "Public benchmark"

        target_role = "Head of Customer Experience / CTO"
        if "Hiring" in anchor_cat:
            target_role = "VP of Customer Experience / Logistics Ops"
        elif "Leadership" in anchor_cat or "Trigger" in anchor_cat:
            target_role = "CTO / Founder"

        prompt = f"""
        You are a top-performing Enterprise SDR at ClickPost (the leading post-purchase & returns experience platform for D2C brands).
        Create a highly personalized 2-step outbound sequence for:
        - Target Brand: {account.brand_name}
        - Target Persona: {target_role}
        - Estimated GMV: {account.estimated_gmv}
        - Primary Captured Intent Signal: "{anchor_title}" (Source: {anchor_source}, Category: {anchor_cat})
        - Overall Intent Score: {score.overall_intent_score}/100

        Output JSON strictly with keys:
        - "linkedin_message": (Under 90 words. Natural, non-spammy, reference the captured signal naturally, zero fluff)
        - "email_subject": (Punchy 4-7 word subject line referencing their specific situation)
        - "email_body": (Structured email with Hook referencing signal, ClickPost value prop for {account.brand_name}, ROI metric, and soft 15-min chat CTA)
        - "value_prop": (1 sentence summary of value prop used)
        """

        llm_response = LLMService.generate_completion(
            prompt=prompt,
            system_instruction="You generate elite B2B sales copy. Return JSON format string."
        )

        # Parse LLM response or use signal-grounded fallback generator
        if llm_response:
            try:
                # Clean code blocks if present
                clean_json = llm_response.strip()
                if clean_json.startswith("```"):
                    clean_json = clean_json.split("\n", 1)[1].rsplit("```", 1)[0]
                parsed = json.loads(clean_json)
                return OutboundSequence(
                    account_id=account.id,
                    brand_name=account.brand_name,
                    intent_score=score.overall_intent_score,
                    target_role=target_role,
                    primary_signal_referenced=anchor_title,
                    linkedin_message=parsed.get("linkedin_message", ""),
                    follow_up_email={
                        "subject": parsed.get("email_subject", f"Quick question regarding {account.brand_name}'s returns workflow"),
                        "body": parsed.get("email_body", "")
                    },
                    value_proposition=parsed.get("value_prop", f"Automating post-purchase returns & exchange conversion for {account.brand_name}.")
                )
            except Exception:
                pass

        # Fallback Signal-Grounded Generator (only uses actual captured signals)
        if "Hiring" in anchor_cat:
            li_msg = (
                f"Hi {{First_Name}}, noticed {account.brand_name} is currently hiring for '{anchor_title}'. "
                f"As order volume scales across your {account.vertical} catalog, managing return label costs and exchange loops can quickly drain CX team bandwidth. "
                f"ClickPost automates 80%+ of return requests while turning refunds into instant exchanges. Open to a 5-min look at how we helped similar D2C brands?"
            )
            email_subj = f"Scaling {account.brand_name}'s return infrastructure alongside your hiring push"
            email_body = (
                f"Hi {{First_Name}},\n\n"
                f"I saw that {account.brand_name} is actively recruiting for your team ('{anchor_title}'). "
                f"Congratulations on the growth!\n\n"
                f"When D2C brands hit your scale ({account.estimated_gmv} GMV), return management often becomes a friction point—leading to high customer support ticket volume and lost revenue from refunds.\n\n"
                f"ClickPost solves this by giving {account.brand_name}:\n"
                f"1. Self-Service Branded Return & Exchange Portal (swaps sizing instantly without refunding cash)\n"
                f"2. Multi-Carrier Automated Label Generation & Carrier Tracking\n"
                f"3. 35% reduction in Return Processing Turnaround Time\n\n"
                f"Would you be open to a brief 10-minute preview next Tuesday to see how ClickPost fits into your current stack?\n\n"
                f"Best,\nClickPost Sales Development Team"
            )
        elif "Complaint" in anchor_cat or "Complaints" in anchor_cat:
            li_msg = (
                f"Hi {{First_Name}}, noticed public customer feedback on {anchor_source} highlighting return processing turnaround times for {account.brand_name}. "
                f"At your GMV scale, delayed return scans usually mean carrier tracking disconnects. "
                f"ClickPost gives your customers real-time return status updates while slashing support WISMO tickets by 45%. Worth a quick 5-min review?"
            )
            email_subj = f"Slashing return refund processing time for {account.brand_name}"
            email_body = (
                f"Hi {{First_Name}},\n\n"
                f"I came across recent customer reviews regarding return turnaround times for {account.brand_name}.\n\n"
                f"In most high-growth {account.vertical} brands, slow return refunds aren't a CX team issue—they are caused by fragmented carrier data between return centers and Shopify.\n\n"
                f"ClickPost unifies your carrier tracking and return portal so customers get instant exchange credits the moment a package is scanned by FedEx/UPS.\n\n"
                f"Are you open to comparing your current return cycle times against our D2C benchmarks next week?\n\n"
                f"Best regards,\nClickPost Sales Development Team"
            )
        else:
            li_msg = (
                f"Hi {{First_Name}}, saw {account.brand_name}'s recent momentum in {account.vertical}. "
                f"With high order volume, managing post-purchase returns & exchange retainment becomes critical for bottom-line margins. "
                f"ClickPost helps brands like yours convert 30%+ of returns into retained revenue. Open to connecting?"
            )
            email_subj = f"Converting {account.brand_name}'s return requests into retained revenue"
            email_body = (
                f"Hi {{First_Name}},\n\n"
                f"I've been following {account.brand_name}'s recent growth in the D2C market.\n\n"
                f"As brands scale past {account.estimated_gmv} in GMV, return logistics can either be a profit leakage or a powerful customer retention driver.\n\n"
                f"ClickPost's intelligent return management engine enables D2C leaders to:\n"
                f"• Automate return authorization & exchange rules\n"
                f"• Provide branded tracking updates across 300+ global carriers\n"
                f"• Boost exchange conversion rates by incentivizing store credit over cash refunds\n\n"
                f"Do you have 10 minutes next Thursday for a quick ideas exchange on post-purchase optimization?\n\n"
                f"Best,\nClickPost Sales Development Team"
            )

        return OutboundSequence(
            account_id=account.id,
            brand_name=account.brand_name,
            intent_score=score.overall_intent_score,
            target_role=target_role,
            primary_signal_referenced=anchor_title,
            linkedin_message=li_msg,
            follow_up_email={
                "subject": email_subj,
                "body": email_body
            },
            value_proposition=f"Automating return logistics and exchange retention for {account.brand_name}."
        )
