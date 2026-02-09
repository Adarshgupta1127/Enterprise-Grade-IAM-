# Production-Ready Identity & Access Management (IAM) System

A scalable, high-performance Identity Management microservice designed for security and speed. Developed under the guidance of **Prof. Surya Durbha** (Jul’25 – Aug’25).

## 🚀 Key Features

*   **JWT-Based Authentication:** Robust microservice architecture utilizing JSON Web Tokens.
*   **Refresh Token Rotation:** Implements security-first session management to mitigate token theft while maintaining a seamless user experience.
*   **Secure 3-Layer Framework:** A defense-in-depth architecture that reduced common vulnerabilities by **80%**.
*   **Advanced Cryptography:** Utilizes **Bcrypt Adaptive Hashing** for password protection and secure Access Token generation.
*   **High-Performance Persistence:** Optimized **PostgreSQL** schema managed via **Prisma ORM**.

## 📊 Performance Metrics

*   **Throughput:** Engineered to sustain **10k+ requests/minute**.
*   **Latency:** Achieved **sub-100ms execution** for core authentication queries through ORM-level optimization and strategic indexing.
*   **Security:** 80% reduction in vulnerability surface area compared to standard implementations.

## 🛠 Tech Stack

*   **Backend:** Node.js / Express (or your specific framework)
*   **ORM:** Prisma
*   **Database:** PostgreSQL
*   **Security:** JWT, Bcrypt, Refresh Token Rotation logic
*   **Infrastructure:** Scalable Microservice Architecture

## 🏗 System Architecture

The project follows a **3-Layer Framework** to ensure separation of concerns:
1.  **Controller Layer:** Handles request validation and routing.
2.  **Service Layer:** Executes core business logic and cryptographic operations.
3.  **Data Access Layer (Prisma):** Handles optimized database interactions with PostgreSQL.

## ⚙️ Getting Started

### Prerequisites
* Node.js (v18+)
* PostgreSQL instance
* Prisma CLI

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com
