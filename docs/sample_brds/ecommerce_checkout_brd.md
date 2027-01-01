# Business Requirements Document: Nexora E-Commerce Checkout & Delivery

## 1. Document Overview
- **Project**: Nexora Online Retail Platform
- **Module**: Checkout, Shipping, and Payment Processing
- **Version**: 1.0.0
- **Author**: Business Operations Lead

## 2. Business Objectives
Provide customers with a transparent, friction-free checkout journey that rewards basket size with tiered delivery benefits while strictly protecting against payment fraud.

## 3. Acceptance Criteria

### AC-01: Standard Free Delivery Threshold
- **Requirement**: Orders where eligible cart subtotal is greater than INR 1,000 shall receive FREE delivery.
- **Verification Rule**: IF `cart.subtotal > 1000` THEN `order.delivery_fee == 0`.
- **Assurance Level**: L4 (Signed backend checkout outcome).

### AC-02: Sub-Threshold Standard Delivery Fee
- **Requirement**: Orders where eligible cart subtotal is less than or equal to INR 1,000 shall incur a flat delivery charge of INR 80.
- **Verification Rule**: IF `cart.subtotal <= 1000` THEN `order.delivery_fee == 80`.
- **Assurance Level**: L4 (Signed backend checkout outcome).

### AC-03: Express Next-Day Shipping Addon
- **Requirement**: If customer selects Express Delivery, an additional fee of INR 150 is applied regardless of subtotal.
- **Verification Rule**: IF `delivery.method == 'express'` THEN `order.express_fee == 150`.
- **Assurance Level**: L2 (Screenshot of receipt or delivery confirmation).

### AC-04: Promo Code Discount Application
- **Requirement**: Promo code 'WELCOME10' provides a 10% discount on cart subtotal, capped at maximum INR 300 discount.
- **Verification Rule**: IF `coupon.code == 'WELCOME10'` THEN `order.discount == min(cart.subtotal * 0.10, 300)`.
- **Assurance Level**: L3 (Consented session recording of coupon applied).
