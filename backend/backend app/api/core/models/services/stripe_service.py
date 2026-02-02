import stripe
from sqlalchemy.orm import Session
from app.models.database import User, SubscriptionTier, SubscriptionStatus
from datetime import datetime

class StripeService:
    """
    Yeh hai tumhara payment engine - Isse paise aayenge
    """
    
    def __init__(self, secret_key: str, webhook_secret: str, price_pro: str, price_enterprise: str):
        stripe.api_key = secret_key
        self.webhook_secret = webhook_secret
        self.prices = {
            "pro": price_pro,           # $49/month
            "enterprise": price_enterprise  # $199/month
        }
    
    def create_customer(self, email: str) -> str:
        """Har new user ka Stripe mein customer record banao"""
        customer = stripe.Customer.create(
            email=email,
            description=f"Shadow Scanner User: {email}"
        )
        return customer.id
    
    def create_checkout_session(self, customer_id: str, tier: str, user_id: int) -> str:
        """
        Payment page generate karna - User yahan se $$$ pay karega
        """
        if tier not in self.prices:
            raise ValueError("Invalid tier")
        
        session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=["card"],
            line_items=[{
                "price": self.prices[tier],
                "quantity": 1,
            }],
            mode="subscription",
            success_url=f"http://localhost:5173/dashboard?success=true&session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"http://localhost:5173/pricing?canceled=true",
            metadata={
                "user_id": str(user_id),
                "tier": tier
            },
            subscription_data={
                "trial_period_days": 7  # 7-day free trial - Conversion badhata hai
            }
        )
        return session.url
    
    def handle_webhook(self, payload: bytes, sig_header: str, db: Session):
        """
        Stripe se payment confirmation aane pe yeh chalega
        """
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, self.webhook_secret
            )
        except ValueError:
            raise Exception("Invalid payload")
        except stripe.error.SignatureVerificationError:
            raise Exception("Invalid signature")
        
        # Event types:
        if event["type"] == "checkout.session.completed":
            self._activate_subscription(event["data"]["object"], db)
        elif event["type"] == "invoice.payment_succeeded":
            self._renew_subscription(event["data"]["object"], db)
        elif event["type"] == "invoice.payment_failed":
            self._handle_payment_failure(event["data"]["object"], db)
        elif event["type"] == "customer.subscription.deleted":
            self._cancel_subscription(event["data"]["object"], db)
        
        return {"status": "success"}
    
    def _activate_subscription(self, session: dict, db: Session):
        """Payment successful hone ke baad user ko Pro/Enterprise banao"""
        user_id = int(session["metadata"]["user_id"])
        tier = session["metadata"]["tier"]
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return
        
        user.stripe_subscription_id = session.get("subscription")
        user.tier = SubscriptionTier(tier)
        user.status = SubscriptionStatus.ACTIVE
        
        # Upgrade limits based on tier
        if tier == "pro":
            user.scans_limit = 100  # 100 scans/day
            user.api_calls_limit = 1000
        elif tier == "enterprise":
            user.scans_limit = 999999  # Unlimited
            user.api_calls_limit = 100000
        
        # Set billing period
        subscription = stripe.Subscription.retrieve(session["subscription"])
        user.current_period_end = datetime.fromtimestamp(subscription.current_period_end)
        
        db.commit()
        print(f"💰 PAYMENT SUCCESS: User {user.email} upgraded to {tier}")
    
    def _renew_subscription(self, invoice: dict, db: Session):
        """Monthly renewal"""
        customer_id = invoice["customer"]
        user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
        if user:
            user.status = SubscriptionStatus.ACTIVE
            db.commit()
    
    def _handle_payment_failure(self, invoice: dict, db: Session):
        """Payment fail hua toh grace period do"""
        customer_id = invoice["customer"]
        user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
        if user:
            user.status = SubscriptionStatus.PAST_DUE
            # 3 days ka grace period
            db.commit()
    
    def _cancel_subscription(self, subscription: dict, db: Session):
        """Cancellation - Wapas Free tier pe lao"""
        customer_id = subscription["customer"]
        user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
        if user:
            user.tier = SubscriptionTier.FREE
            user.status = SubscriptionStatus.CANCELED
            user.scans_limit = 10  # Wapas 10/day
            user.api_calls_limit = 0
            user.stripe_subscription_id = None
            db.commit()
            print(f"❌ CANCELLATION: User {user.email} downgraded to free")