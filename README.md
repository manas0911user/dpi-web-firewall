# DPI Web Firewall — Deep Packet Inspection Based Local Web Blocking System

This document explains the architecture, networking concepts, packet flow, and internal design of the **DPI Web Firewall** project.
The goal is that anyone reading this README understands how traffic moves through the system — without needing to read the code first.

---

# Table of Contents

1. What is DPI Web Firewall?
2. Networking Background
3. Architecture Overview
4. Project Structure
5. Flow of a Request (Step-by-Step)
6. HTTPS Interception Explained
7. Blocking Logic
8. Technologies Used
9. Installation Guide (For Users Forking the Repo)
10. Running the Project
11. Understanding the Output
12. Common Issues & Fixes
13. Design Decisions
14. Future Improvements

---

# 1. What is DPI Web Firewall?

DPI Web Firewall is a **local proxy-based inspection system** that intercepts browser traffic in real time and blocks selected domains.

Unlike offline packet analyzers that work on PCAP files, this project processes **live HTTPS requests**.

### Core Flow

```
Browser → Local Proxy → DPI Logic → Allow / Block → Internet
```

---

# 2. Networking Background

## The Network Stack

```
Application Layer   → HTTP / TLS
Transport Layer     → TCP
Network Layer       → IP
Data Link Layer     → Ethernet
```

Traditional firewalls inspect:

| Field          | Example     | Purpose         |
| -------------- | ----------- | --------------- |
| Source IP      | 192.168.1.2 | Identify sender |
| Destination IP | 142.250.x.x | Identify target |
| Port           | 443         | HTTPS service   |

DPI systems go deeper and inspect:

* Domain Names
* TLS Handshake Metadata
* Application Behaviour

---

## What is SNI?

Even though HTTPS is encrypted, the domain name is visible during TLS handshake.

```
Client Hello
 └── SNI: www.youtube.com
```

This project blocks traffic using this information.

---

# 3. Architecture Overview

```
┌───────────────┐
│ Brave Browser │
└───────┬───────┘
        │ HTTPS
        ▼
┌─────────────────────┐
│     mitmproxy       │
│  TLS Interception   │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│ proxy_addon.py      │
│ DPI Decision Engine │
└─────────┬───────────┘
          │
   Allow / Block
```

---

# 4. Project Structure

```
dpi-web-firewall/
│
├── proxy/
│   ├── proxy_addon.py
│   └── blocked_domains.txt
│
├── scripts/
│   ├── run_proxy.sh
│   └── build.sh
│
├── requirements.txt
└── README.md
```

---

# 5. Flow of a Request (Simple Version)

## Step 1 — Browser Sends Request

Example:

```
https://youtube.com
```

The browser sends traffic to the local proxy.

---

## Step 2 — mitmproxy Intercepts

mitmproxy decrypts HTTPS traffic using a trusted certificate.

```
Browser → mitmproxy → Internet
```

---

## Step 3 — DPI Addon Executes

Function triggered:

```
request(flow)
```

Information available:

* Hostname
* Headers
* Method
* Metadata

---

## Step 4 — Matching Against Block Rules

Example logic:

```
if "youtube.com" in host:
    block
```

---

## Step 5 — Inject Block Response

Instead of forwarding traffic:

```
flow.response = custom HTML page
```

---

# 6. HTTPS Interception Explained

HTTPS normally encrypts traffic end-to-end.

This project works by installing a local certificate.

Flow:

```
Client → Proxy TLS
Proxy → Server TLS
```

The proxy reads request metadata before forwarding.

---

# 7. Blocking Logic

Supported rule types:

| Rule Type    | Example                 | Purpose                |
| ------------ | ----------------------- | ---------------------- |
| Domain       | youtube.com             | Block specific site    |
| CDN Domain   | ytimg.com               | Block assets           |
| API Endpoint | youtubei.googleapis.com | Block backend requests |

Why multiple domains?

Modern apps use distributed infrastructure.

---

# 8. Technologies Used

| Component        | Role               |
| ---------------- | ------------------ |
| Python           | DPI logic          |
| mitmproxy        | HTTPS interception |
| Linux Networking | Traffic routing    |
| Brave Browser    | Proxy testing      |
| TLS Certificates | Decryption layer   |

---

# 9. Installation Guide (For Users Forking This Repo)

## Step 1 — Fork and Clone

```
git clone https://github.com/<your-username>/dpi-web-firewall.git
cd dpi-web-firewall
```

---

## Step 2 — Install Dependencies (Arch Linux Example)

```
sudo pacman -S mitmproxy python
pip install -r requirements.txt
```

---

## Step 3 — Install Proxy Certificate

Start proxy once:

```
bash scripts/run_proxy.sh
```

Open in browser:

```
http://mitm.it
```

Install Linux certificate.

Then run:

```
sudo cp ~/Downloads/mitmproxy-ca-cert.pem \
/etc/ca-certificates/trust-source/anchors/

sudo trust extract-compat
```

---

## Step 4 — Launch Browser Through Proxy

```
brave --proxy-server="127.0.0.1:8080"
```

---

# 10. Running the Project

## Start DPI Firewall

```
bash scripts/run_proxy.sh
```

---

## Test Blocking

Open:

```
https://youtube.com
```

Expected:

```
Blocked by DPI Firewall
```

---

# 11. Understanding the Output

mitmproxy terminal shows:

| Output          | Meaning                        |
| --------------- | ------------------------------ |
| REQUEST: domain | Incoming request               |
| BLOCKED: domain | Rule triggered                 |
| Flow Count      | Number of intercepted requests |

---

# 12. Common Issues & Fixes

## Port Already in Use

```
pkill mitmproxy
```

---

## Browser Shows Offline

Certificate not installed correctly.

---

## Site Partially Loads

Add CDN domains to block list.

---

## TLS Handshake Failed

Run:

```
sudo trust extract-compat
```

---

# 13. Design Decisions

## Why Proxy Instead of Kernel Firewall?

* Easier debugging
* No root-level packet injection
* Safer development

## Why Domain Matching?

Full packet inspection requires complex TLS parsing.

This design balances:

```
Performance + Practical Security
```

---

# 14. Future Improvements

* Integrate C++ DPI Engine
* Add Real-time Dashboard
* NFQUEUE Kernel Integration
* Multi-threaded Flow Processing

---

# Summary

This project demonstrates:

* HTTPS interception
* Application-layer Deep Packet Inspection
* Real-time domain blocking
* Proxy-based firewall architecture

It bridges the gap between:

```
Academic DPI systems
and
Practical security engineering tools
```
