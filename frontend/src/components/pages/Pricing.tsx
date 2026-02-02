import React from 'react';
import api from './services/api';

export default function Pricing() {
  const handleSubscribe = async (tier: string) => {
    try {
      const res = await api.post(`/payments/create-checkout-session?tier=${tier}`);
      window.location.href = res.data.checkout_url; // Stripe checkout
    } catch (err) {
      alert('Please login first');
      window.location.href = '/login';
    }
  };

  return (
    <div className="max-w-5xl mx-auto p-6">
      <h1 className="text-4xl font-bold text-center mb-4">Choose Your Plan</h1>
      <p className="text-center text-gray-500 mb-12">Start free, upgrade when you need more power</p>

      <div className="grid md:grid-cols-3 gap-8">
        {/* Free */}
        <div className="border rounded-lg p-6">
          <h2 className="text-2xl font-bold">Free</h2>
          <p className="text-4xl font-bold my-4">$0</p>
          <ul className="space-y-2 mb-6">
            <li>10 scans/day</li>
            <li>Basic analysis</li>
            <li>7-day history</li>
          </ul>
          <button className="w-full py-2 border rounded-lg">Current Plan</button>
        </div>

        {/* Pro - $49 */}
        <div className="border-2 border-blue-500 rounded-lg p-6 relative">
          <div className="absolute top-0 right-0 bg-blue-500 text-white px-3 py-1 text-sm rounded-bl-lg">
            POPULAR
          </div>
          <h2 className="text-2xl font-bold">Pro</h2>
          <p className="text-4xl font-bold my-4">$49<span className="text-lg">/month</span></p>
          <ul className="space-y-2 mb-6">
            <li>100 scans/day</li>
            <li>AI Analysis</li>
            <li>Diff checking</li>
            <li>PDF Reports</li>
            <li>7-day free trial</li>
          </ul>
          <button 
            onClick={() => handleSubscribe('pro')}
            className="w-full py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Start Free Trial
          </button>
        </div>

        {/* Enterprise - $199 */}
        <div className="border rounded-lg p-6">
          <h2 className="text-2xl font-bold">Enterprise</h2>
          <p className="text-4xl font-bold my-4">$199<span className="text-lg">/month</span></p>
          <ul className="space-y-2 mb-6">
            <li>Unlimited scans</li>
            <li>API Access</li>
            <li>Webhook alerts</li>
            <li>Custom integrations</li>
            <li>Priority support</li>
          </ul>
          <button 
            onClick={() => handleSubscribe('enterprise')}
            className="w-full py-2 bg-slate-800 text-white rounded-lg hover:bg-slate-900"
          >
            Contact Sales
          </button>
        </div>
      </div>
    </div>
  );
}