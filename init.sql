CREATE EXTENSION IF NOT EXISTS vector;

-- 1. Table for unstructured FAQ chunks (768-dim vectors)
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    embedding VECTOR(768)
);

-- 2. Table for structured appointment slots
CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    appointment_date DATE NOT NULL,
    time_slot VARCHAR(20) NOT NULL,
    stylist_name VARCHAR(50) NOT NULL,
    is_booked BOOLEAN DEFAULT FALSE
);

-- Seed sample available appointments
INSERT INTO appointments (appointment_date, time_slot, stylist_name, is_booked) VALUES
    ('2026-12-03', '10:00 AM', 'Maya', FALSE),
    ('2026-12-03', '02:00 PM', 'Chloe', FALSE),
    ('2026-12-04', '11:30 AM', 'Maya', FALSE),
    ('2026-12-04', '04:00 PM', 'Elena', TRUE),
    ('2026-12-05', '01:00 PM', 'Chloe', FALSE);