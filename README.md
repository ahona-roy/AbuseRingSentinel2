# Abuse-Ring Sentinel 🛡️
### Graph-Powered Multi-Entity Fraud Ring Detector & Auto-Responder for Razorpay

Abuse-Ring Sentinel is an enterprise-grade defense system built to detect and neutralize organized fraud syndicates and abuse rings across Indian FinTech and E-commerce platforms.

## Architecture
1. **Data Generator & Ring Injector**: Simulates realistic Indian payment flows (UPI, Cards, COD, NetBanking) with 4 real-world abuse ring typologies.
2. **Heterogeneous Graph Engine**: Maps transactions into multi-entity networks (Users, Devices, Merchants, Cards, Addresses, Bank Accounts, IPs).
3. **Community & Cycle Detection**: Extracts Louvain partitions, connected components, and topological metrics.
4. **Ring Risk Classifier**: Cost-sensitive gradient boosted ensemble with explainable feature importance.
5. **Defense Auto-Responder**: Auto-generates structured evidence summaries and precision defensive interventions (Hold Payout, Token Friction, Ring Quarantine).
6. **Honest Metric Evaluator**: Evaluates on a held-out test set incorporating False-Positive Cost and Net Financial Savings.
