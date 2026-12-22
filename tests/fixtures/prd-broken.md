# PRD - Broken Fixture for Validator Tests

## 1. Overview
TBD

## 3. Core Features
- `F1-01` [...]

## 2. Requirements
- `FR-01`: Pengguna dapat membuat pesanan.

## 4. User Flow
```mermaid
flowchart TD
    A[User (Admin)] --> B["Line<br>Break"]
```

## 5. Architecture
Modular monolith.

## 6. Skema Database
```sql
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    user_id BIGINT REFERENCES users(id),
    total_price FLOAT NOT NULL,
    created_at TIMESTAMP NOT NULL
);
```
